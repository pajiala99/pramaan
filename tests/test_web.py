"""The web app (web/server.py): pages, samples and the streaming investigate API, offline."""
import json

import pytest
from starlette.testclient import TestClient

from web.server import app

from .fakes import patch_network


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    patch_network(monkeypatch)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


@pytest.fixture
def client():
    return TestClient(app)


def stream(client, body):
    res = client.post("/api/investigate", json=body)
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("application/x-ndjson")
    return [json.loads(line) for line in res.text.splitlines() if line.strip()]


def test_pages_and_static_files_are_served(client):
    for path in ("/", "/app", "/static/style.css"):
        assert client.get(path).status_code == 200, path
    assert "Pramaan" in client.get("/app").text


def test_health_and_samples(client):
    health = client.get("/api/health").json()
    assert health["ok"] is True and health["server_key"] is False
    samples = client.get("/api/samples").json()
    assert [s["expected"] for s in samples] == ["Likely scam", "Likely genuine", "Suspicious"]


def test_sample_1_streams_events_then_a_likely_scam_report(client):
    case = next(s for s in client.get("/api/samples").json() if s["id"] == "1_scam_amazon_wfh")["case"]
    msgs = stream(client, {**case, "mode": "offline"})
    assert msgs[0]["type"] == "event" and msgs[0]["kind"] == "run_start"
    report = msgs[-1]
    assert report["type"] == "report"
    assert report["verdict"] == "Likely scam" and report["rule"] == "R1_CORROBORATED_SCAM"
    assert report["mode"] == "playbook"
    assert [g["status"] for g in report["groups"]][-2:] == ["skipped (needs Claude API)"] * 2
    assert all(e["citations"] for e in report["evidence"])
    assert report["markdown"].startswith("# PRAMAAN verdict: Likely scam")


def test_agent_mode_without_any_key_runs_offline(client):
    msgs = stream(client, {"message": "Pay Rs 999 registration fee to UPI jobs@ybl to join.", "mode": "agent"})
    assert msgs[-1]["type"] == "report" and msgs[-1]["mode"] == "playbook"


def test_bad_requests_are_rejected_with_a_message(client):
    assert client.post("/api/investigate", json={}).json() == {"error": "Paste the job offer text first."}
    assert client.post("/api/investigate", content=b"not json", headers={"Content-Type": "application/json"}).status_code == 400
    assert client.post("/api/investigate", json=["a list"]).status_code == 400


def test_budget_is_clamped_and_long_input_is_cut(client):
    msgs = stream(client, {"message": "x" * 50_000, "budget": 999})
    assert msgs[-1]["tool_calls"]["budget"] == 12


def test_offer_without_email_or_link_reports_what_could_not_be_checked(client):
    # The app turns this into "add the recruiter email and the link" instead of a bare verdict.
    msgs = stream(client, {"message": "Congratulations! You are selected for our internship. "
                                      "Click the button below to accept your offer by tomorrow."})
    report = msgs[-1]
    assert report["verdict"] == "Not enough evidence"
    assert not report["entities"]["emails"] and not report["entities"]["domains"]
    status = {g["id"]: g["status"] for g in report["groups"]}
    assert status["sender_identity"] == status["domain_registry"] == "not checked"
