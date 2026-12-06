"""PRAMAAN web app: a landing page, the investigation app and a small JSON API.

    uvicorn web.server:app --port 8000        # then open http://localhost:8000

  GET  /                  landing page
  GET  /app               the investigation app (one HTML file, no build step)
  GET  /api/health        {"ok": true, ...}
  GET  /api/samples       the demo cases in samples/
  POST /api/investigate   runs one investigation; streams NDJSON:
                          {"type": "event", ...} per trace event, then {"type": "report", ...}

The page only displays. All logic lives in pramaan/ and agent_core/, exactly as
for the Streamlit UI (app.py). An API key sent with a request is used for that
request only and is never stored or logged.
"""
from __future__ import annotations

import json
import os
import queue
import threading
from dataclasses import replace
from pathlib import Path

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from agent_core import ClaudeLLM, OfflineLLM
from agent_core.trace import TraceEvent
from pramaan.case import JobOfferCase
from pramaan.config import Settings
from pramaan.investigate import investigate
from pramaan.report import DISCLAIMER
from pramaan.signals import ALL_GROUPS, GROUP_LABELS

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
FIELDS = ("message", "company", "website", "recruiter_email", "recruiter_phone")
MAX_MESSAGE_CHARS = 20_000
MAX_FIELD_CHARS = 300


def load_samples() -> list[dict]:
    out = []
    for p in sorted((ROOT / "samples").glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        out.append({"id": p.stem, "name": s["name"], "kind": s["kind"], "expected": s["expected_verdict"],
                    "why": s["why"], "case": s["case"]})
    return out


SAMPLES = load_samples()


def event_json(ev: TraceEvent) -> dict:
    return {"type": "event", "kind": ev.kind, "t": ev.elapsed_s, "message": ev.message,
            "data": json.loads(json.dumps(ev.data, default=str))}


def report_json(report) -> dict:
    d = report.to_dict()
    groups = []
    by_group = report.evidence_by_group()
    for g in ALL_GROUPS:
        title, _, question = GROUP_LABELS[g].partition(" - ")
        groups.append({"id": g, "title": title, "question": question, "status": report.group_status(g),
                       "evidence": [e.id for e in by_group.get(g, [])]})
    d.update(type="report", groups=groups, markdown=report.to_markdown(), disclaimer=DISCLAIMER,
             all_groups=len(ALL_GROUPS))
    return json.loads(json.dumps(d, default=str))


async def page_landing(request: Request) -> FileResponse:
    return FileResponse(STATIC / "index.html")


async def page_app(request: Request) -> FileResponse:
    return FileResponse(STATIC / "app.html")


async def health(request: Request) -> JSONResponse:
    s = Settings()
    return JSONResponse({"ok": True, "model": s.model, "server_key": bool(os.getenv("ANTHROPIC_API_KEY")),
                         "max_tool_calls": s.max_tool_calls})


async def samples(request: Request) -> JSONResponse:
    return JSONResponse(SAMPLES)


async def run_investigation(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Send a JSON body."}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse({"error": "Send a JSON object."}, status_code=400)

    values = {f: str(body.get(f) or "").strip() for f in FIELDS}
    if not values["message"]:
        return JSONResponse({"error": "Paste the job offer text first."}, status_code=400)
    values["message"] = values["message"][:MAX_MESSAGE_CHARS]
    for f in FIELDS[1:]:
        values[f] = values[f][:MAX_FIELD_CHARS]

    settings = Settings()
    try:
        budget = int(body.get("budget") or settings.max_tool_calls)
    except (TypeError, ValueError):
        budget = settings.max_tool_calls
    settings = replace(settings, max_tool_calls=max(3, min(12, budget)))

    api_key = str(body.get("api_key") or "").strip() or None
    agent_mode = body.get("mode") == "agent" and bool(api_key or os.getenv("ANTHROPIC_API_KEY"))
    llm = ClaudeLLM(model=settings.model, effort=settings.effort, api_key=api_key) if agent_mode else OfflineLLM()
    case = JobOfferCase(**values)

    q: queue.Queue = queue.Queue()
    done = object()

    def work() -> None:
        try:
            report = investigate(case, llm=llm, settings=settings, on_event=lambda ev: q.put(event_json(ev)))
            q.put(report_json(report))
        except Exception as e:  # never leak a traceback to the page
            q.put({"type": "error", "message": f"The investigation failed: {type(e).__name__}."})
        finally:
            q.put(done)

    threading.Thread(target=work, daemon=True).start()

    def stream():
        while True:
            item = q.get()
            if item is done:
                return
            yield json.dumps(item, ensure_ascii=False) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


app = Starlette(routes=[
    Route("/", page_landing),
    Route("/app", page_app),
    Route("/app/", page_app),
    Route("/api/health", health),
    Route("/api/samples", samples),
    Route("/api/investigate", run_investigation, methods=["POST"]),
    Mount("/static", StaticFiles(directory=STATIC), name="static"),
])
