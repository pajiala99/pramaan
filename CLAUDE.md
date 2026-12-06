# CLAUDE.md: context for working on PRAMAAN

Read this first in any new session on this repo.

## What this is

PRAMAAN is a recruitment-scam investigation agent, built for **Homingo Hack Days 2026** (Agents
track). The user pastes a job offer. Claude (`claude-opus-5-5`) plans which of five tools to call,
every finding becomes a cited evidence item, and a **fixed rulebook (not the LLM)** gives one of
four verdicts: Likely genuine, Suspicious, Likely scam, Not enough evidence. Without an API key, a
fixed playbook runs the same tools (offline mode).

- Repo (public): <https://github.com/pajiala99/pramaan>, branch `main`, CI runs `pytest` on Python 3.10 and 3.13.
- Author / team captain: Hardik Pajiala (`pajiala99`). The captain submits.
- Stack: Python 3.10+, web app on Starlette + Uvicorn (`web/`), the earlier Streamlit UI (`app.py`), Anthropic SDK, tldextract, python-dotenv, pytest.
- Deployed on Render from `render.yaml` (free plan, offline mode unless `ANTHROPIC_API_KEY` is set there).

## Where things are

| Path | What |
|---|---|
| `web/server.py` | Starlette app: `/` landing, `/app` the app, `/api/health`, `/api/samples`, `POST /api/investigate` (streams NDJSON trace events, then the report) |
| `web/static/` | `index.html` (landing), `app.html` (the app, plain JS, no build step), `style.css`. Design follows the team's Maryada repo |
| `app.py` | The earlier Streamlit UI, same logic, kept as a fallback |
| `agent_core/` | Reusable, domain-free core: tool-use loop (`runner.py`), budget, playbook fallback, evidence ledger, rule engine. `llm.py` is the only file importing `anthropic` |
| `pramaan/tools/` | The five tools: `extract_entities`, `detect_red_flags`, `check_domain`, `verify_vacancy`, `web_reputation` |
| `pramaan/verdict_rules.py` | The rulebook R1 to R4 (two independent sources needed for "Likely scam") |
| `pramaan/investigate.py` | Wiring: runner + tools + playbook + rules → `Report` |
| `samples/` | 3 demo cases (scam / genuine / ambiguous) |
| `tests/` | 68 offline tests (scripted Claude, real SDK against a mocked API, faked network) |
| `SUBMISSION.md` | Submission checklist, form text, demo-video script |

## Commands

```bash
pip install -r requirements.txt
uvicorn web.server:app --port 8000   # http://localhost:8000 and /app
pytest -q                            # must stay at 68 passed
streamlit run app.py                 # the earlier UI, http://localhost:8501
```

On this Windows machine the venv is at `.venv/` (`.venv/Scripts/python -m pytest -q`).

## Rules for the rest of the hackathon (deadline: Sun 6 Dec 2026, 11:59 PM IST)

1. **Feature freeze.** Do not add features. Only fix bugs, improve reliability, and improve the
   README, docs and demo. The organisers asked for exactly this.
2. **Never break the demo path.** Before every push: `pytest -q` passes, and `/app?sample=1_scam_amazon_wfh`
   gives *Likely scam* (`R1_CORROBORATED_SCAM`) in offline mode.
3. **The verdict stays deterministic.** The LLM gathers evidence and never sets the verdict. Keep the
   two-independent-sources rule and the prompt-injection test.
4. **No secrets in git.** `.env` is ignored. Never commit an API key; CI runs with an empty key.
5. **README is for a stranger.** A reviewer must be able to install and run from the README alone, and
   it must list the AI tools, models and libraries used. Update the test count if tests change.
6. Commit small, describe what changed and why, and push to `main` (the repo is the submission).

## Status (5 Dec 2026)

Done:
- Agent, 5 tools, rulebook, offline fallback, Streamlit UI, Markdown/JSON export.
- 68 tests pass locally (Windows, Python 3.13) and in CI.
- 6 Dec: new frontend in Maryada's style (landing page + app, `web/`), replacing Streamlit as the main UI.
- All 3 samples give their expected verdict (sample 2 needs internet for RDAP; offline it is
  *Not enough evidence*, which is by design).
- README: clone + run steps for macOS/Linux and Windows, a one-minute demo path, and the AI
  models, tools and libraries used.
- The repo is public.
- `requirements.txt` pins the direct dependencies to tested versions. Streamlit has two pins:
  1.68.0 on Python 3.11+, and 1.65.0 on 3.10, because 1.66 and later need 3.11. Starlette and
  Uvicorn are split the same way. Don't add FastAPI: it pulls in opentelemetry-api, and 1.46.0 broke
  FastAPI 0.165 on the Raseed project. Don't unpin before the deadline.

Still to do (owner: the captain, by hand):
- [ ] Record the demo video (script in `SUBMISSION.md`), upload it as *Unlisted* on YouTube or
      to Loom or Drive with "Anyone with the link", and check it plays in a private window.
- [ ] Put the video link in the README table at the top.
- [x] Deployed on Render: <https://pramaan-bqv3.onrender.com> (Blueprint `pramaan`). It does NOT redeploy on push: the service was made from the public repo URL, without Render's GitHub app. After a push that changes the app, open the service in the Render dashboard → Manual Deploy → Deploy latest commit.
- [ ] Put the live link in the submission form.
- `.github/workflows/keep-awake.yml` pings the live site every 10 minutes so the free Render server never sleeps while judges may visit. ~720 of Render's 750 free hours a month. Delete it after judging.
- [ ] Submit at <https://hackathon.homingo.co.in/me> → *Submit project* (text ready in `SUBMISSION.md`).
- [ ] After saving, open each link once more in a private window.
