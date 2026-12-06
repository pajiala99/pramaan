# CLAUDE.md: context for working on PRAMAAN

Read this first in any new session on this repo.

## What this is

PRAMAAN is a recruitment-scam investigation agent, built for **Homingo Hack Days 2026** (Agents
track). The user pastes a job offer. Claude (`claude-opus-5-5`) plans which of five tools to call,
every finding becomes a cited evidence item, and a **fixed rulebook (not the LLM)** gives one of
four verdicts: Likely genuine, Suspicious, Likely scam, Not enough evidence. Without an API key, a
fixed playbook runs the same tools (offline mode).

- Repo (public): <https://github.com/pajiala99/pramaan>, branch `main`, CI runs `pytest` on Python 3.10 and 3.13.
- Repo owner: Hardik Pajiala (`pajiala99`). Team **Lightfos** (team code `HK-P2BFRB`, 4 members, Agents track).
  The Homingo dashboard lists **Daksh Sharma as Captain**, and only the captain can submit.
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

Setting up on a new machine (macOS / Linux), Python 3.10 or newer:

```bash
git clone https://github.com/pajiala99/pramaan.git && cd pramaan   # or: git pull, if already cloned
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q                                  # expect 68 passed
uvicorn web.server:app --port 8000         # open http://localhost:8000/app?sample=1_scam_amazon_wfh
```

On the Windows PC the venv is at `.venv/` (`.venv/Scripts/python -m pytest -q`).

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

## Status and handoff (6 Dec 2026, afternoon IST)

Everything below is in git. Nothing on the Windows PC is needed to carry on, except the sign-ins
listed under "Accounts".

### Done
- Agent, 5 tools, rulebook, offline fallback, Markdown/JSON export. All 3 samples give their
  expected verdict (sample 2 needs internet for RDAP; offline it is *Not enough evidence*, by design).
- **New frontend** (6 Dec) in the style of the team's Maryada repo: landing page `/` and app `/app`
  in `web/`, served by Starlette. Streamlit (`app.py`) is now only a fallback.
- When an offer has no email address or link, the verdict card says so and lists what to add
  (recruiter email, the link behind an "Accept" button, company), with an "Add the details" button.
- 68 tests pass locally and in CI (Python 3.10 and 3.13).
- README for a stranger: clone and run steps (macOS/Linux and Windows), a one-minute demo path,
  AI models/tools/libraries, Render deploy, Limitations (incl. "the live demo runs offline").
- `requirements.txt` pins the direct dependencies. Streamlit, Starlette and Uvicorn each have two
  pins (newest on Python 3.11+, the last 3.10-compatible release on 3.10). Don't add FastAPI: it
  pulls in opentelemetry-api, and 1.46.0 broke FastAPI 0.165 on the Raseed project. Don't unpin
  before the deadline. (`anthropic` itself needs opentelemetry-api; that is fine.)

### Live deployment (Render)
- URL: <https://pramaan-bqv3.onrender.com> (landing) and <https://pramaan-bqv3.onrender.com/app>.
  Health: `/api/health`. Runs in **offline mode**: no `ANTHROPIC_API_KEY` is set on Render, on purpose
  (a key there would be spent by every visitor).
- Render service `pramaan` (id `srv-dcai840jo6nc73bfsgcg`), created from the Blueprint `render.yaml`,
  free plan, Python 3.13.7, in the Render workspace "My Workspace" that was signed in on the Windows PC.
- **It does NOT redeploy on push**: it was created from the public repo URL, without Render's GitHub
  app. After pushing app changes: Render dashboard → service `pramaan` → Manual Deploy → Deploy latest
  commit. Last deployed: commit `0bdfe58` (the keep-awake commit after it changes nothing on Render).
- `.github/workflows/keep-awake.yml` calls `/api/health` every 10 minutes so the free server (sleeps
  after 15 idle minutes, ~1 min to wake) stays up whenever judges look. GitHub may run it a few
  minutes late. Pushed at 11b0010; check the repo's Actions tab that scheduled runs appear and pass.
  Uses ~720 of Render's 750 free hours a month. **Delete it after judging.**

### Accounts and permissions
- Git pushes come from the GitHub account `Dakshsharr`, a collaborator with push rights on
  `pajiala99/pramaan`, not admin. So it **cannot** edit the repo's About box (description, Website).
- Render: signed in on the Windows PC's in-app browser. On another machine, sign in to the same
  Render account to redeploy.

### Still to do, before Sun 6 Dec 11:59 PM IST
- [x] Repo About box (done 6 Dec from the owner account): Website is now
      `https://pramaan-bqv3.onrender.com`, the description no longer says Streamlit, topics `starlette` and `render` added.
- [x] Keep-awake checked 6 Dec: a manual run of `keep-awake.yml` reached `/api/health` and passed.
      Backup: Hardik's Mac also pings `/api/health` every 5 minutes while it is awake (a launchd agent
      `com.hardik.pramaan-keepawake`, outside the repo, stops after 22 Dec).
- [ ] Record the demo video (script in `SUBMISSION.md`, follows the new UI), upload as *Unlisted* on
      YouTube, or Loom/Drive with "Anyone with the link"; check it plays in a private window.
- [ ] Put the video link in the README's top table (it still says "link added before the deadline") and push.
- [ ] **Captain (Daksh Sharma) submits** at <https://hackathon.homingo.co.in/me> → *Submit project*: name, summary
      and links are ready in `SUBMISSION.md`; live link `https://pramaan-bqv3.onrender.com`.
- [ ] After saving, open each link once more in a private window.
- [ ] Keploy medals: every teammate must star Keploy from their own Homingo dashboard (1 of 4 done).

### Known gaps, deliberately left
- Agent mode has never run against the real Anthropic API (no key on the team); it is tested against
  a mocked Messages API. If someone gets a key: put it in `.env`, run the app in Agent mode on the 3
  samples, and check the trace shows Claude's calls and the two web-search groups as "checked".
- Partner credits considered and not used (new work on deadline day): Olostep (web search for the two
  skipped checks; has its own prize), Crustdata (company data; its code `HOMINGOHACK` is valid only until 6 Dec).
- The red-flag rules don't catch "acceptance last date" style urgency. It is low severity and would not
  change any verdict.
