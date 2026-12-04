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
- Stack: Python 3.10+, Streamlit UI (`app.py`), Anthropic SDK, tldextract, python-dotenv, pytest.

## Where things are

| Path | What |
|---|---|
| `app.py` | Streamlit UI only: sidebar, form, live trace, verdict, evidence tabs, export |
| `agent_core/` | Reusable, domain-free core: tool-use loop (`runner.py`), budget, playbook fallback, evidence ledger, rule engine. `llm.py` is the only file importing `anthropic` |
| `pramaan/tools/` | The five tools: `extract_entities`, `detect_red_flags`, `check_domain`, `verify_vacancy`, `web_reputation` |
| `pramaan/verdict_rules.py` | The rulebook R1 to R4 (two independent sources needed for "Likely scam") |
| `pramaan/investigate.py` | Wiring: runner + tools + playbook + rules → `Report` |
| `samples/` | 3 demo cases (scam / genuine / ambiguous) |
| `tests/` | 61 offline tests (scripted Claude, real SDK against a mocked API, faked network) |
| `SUBMISSION.md` | Submission checklist, form text, demo-video script |

## Commands

```bash
pip install -r requirements.txt
streamlit run app.py          # http://localhost:8501
pytest -q                     # must stay at 61 passed
```

On this Windows machine the venv is at `.venv/` (`.venv/Scripts/python -m pytest -q`).

## Rules for the rest of the hackathon (deadline: Sun 6 Dec 2026, 11:59 PM IST)

1. **Feature freeze.** Do not add features. Only fix bugs, improve reliability, and improve the
   README, docs and demo. The organisers asked for exactly this.
2. **Never break the demo path.** Before every push: `pytest -q` passes, and sample 1 in the app gives
   *Likely scam* (`R1_CORROBORATED_SCAM`) in offline mode.
3. **The verdict stays deterministic.** The LLM gathers evidence and never sets the verdict. Keep the
   two-independent-sources rule and the prompt-injection test.
4. **No secrets in git.** `.env` is ignored. Never commit an API key; CI runs with an empty key.
5. **README is for a stranger.** A reviewer must be able to install and run from the README alone, and
   it must list the AI tools, models and libraries used. Update the test count if tests change.
6. Commit small, describe what changed and why, and push to `main` (the repo is the submission).

## Status (5 Dec 2026)

Done:
- Agent, 5 tools, rulebook, offline fallback, Streamlit UI, Markdown/JSON export.
- 61 tests pass locally (Windows, Python 3.13) and in CI.
- All 3 samples give their expected verdict (sample 2 needs internet for RDAP; offline it is
  *Not enough evidence*, which is by design).
- README: clone + run steps for macOS/Linux and Windows, a one-minute demo path, and the AI
  models, tools and libraries used.
- The repo is public.
- `requirements.txt` pins the direct dependencies to tested versions. Streamlit has two pins:
  1.68.0 on Python 3.11+, and 1.65.0 on 3.10, because 1.66 and later need 3.11. Don't unpin it
  before the deadline.

Still to do (owner: the captain, by hand):
- [ ] Record the demo video (script in `SUBMISSION.md`), upload it as *Unlisted* on YouTube or
      to Loom or Drive with "Anyone with the link", and check it plays in a private window.
- [ ] Put the video link in the README table at the top.
- [ ] Optional: deploy to Streamlit Community Cloud and put the live link in the README.
- [ ] Submit at <https://hackathon.homingo.co.in/me> → *Submit project* (text ready in `SUBMISSION.md`).
- [ ] After saving, open each link once more in a private window.
