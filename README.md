# PRAMAAN — recruitment-scam investigation agent

[![ci](https://github.com/pajiala99/pramaan/actions/workflows/ci.yml/badge.svg)](https://github.com/pajiala99/pramaan/actions/workflows/ci.yml)

*Pramaan (प्रमाण) = evidence / proof.* Homingo Hack Days 2026, Agents track.

| | |
|---|---|
| **Demo video** | _link added before the deadline_ |
| **Pitch deck** | [docs/PRAMAAN-pitch.pdf](docs/PRAMAAN-pitch.pdf) (4 slides: the problem, the solution, how it works, how it's built) |
| **Live app** | <https://pramaan-bqv3.onrender.com> (free server: the first visit may take about a minute to wake it). It runs in **offline mode**: 3 of 5 checks, no Claude calls. |
| **Code** | <https://github.com/pajiala99/pramaan> |

Paste a job offer (message or email, plus optional company, website, recruiter email and phone).
A Claude agent decides which checks to run and calls five tools. Every finding becomes a
cited **evidence item**, and a **fixed rulebook, not the LLM**, turns that evidence into one of
four verdicts: **Likely genuine · Suspicious · Likely scam · Not enough evidence**.

```
  offer ─▶ Claude (planner) ──tool calls──▶ 5 tools ──▶ Evidence ledger ──▶ rulebook ──▶ verdict + report
             ▲   budget, timeouts, retries      │          (cited facts)      (no LLM)
             └──────────── tool results ◀───────┘
             (if Claude is unavailable: a fixed playbook calls the same tools)
```

![The Pramaan app on sample 1: the verdict Likely scam with the rule that fired, risk from 3 of 5 independent sources, the five evidence sources with their status, and each finding quoting the line of the offer it came from](docs/app-verdict.png)

*Sample 1 (a fake Amazon work-from-home offer) in offline playbook mode: no API key and no Claude calls. The rulebook names the rule that fired (`R1_CORROBORATED_SCAM`), and every evidence item quotes the line of the offer it came from.*

![The landing page: the headline "Check a job offer before you pay a rupee." beside an example verdict card and the five evidence sources](docs/landing.png)

## Quick start

Needs Python 3.10 or newer. No API key is needed to try it.

**macOS / Linux**

```bash
git clone https://github.com/pajiala99/pramaan.git
cd pramaan
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # optional: add ANTHROPIC_API_KEY for agent mode
uvicorn web.server:app --port 8000
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/pajiala99/pramaan.git
cd pramaan
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env        # optional: add ANTHROPIC_API_KEY for agent mode
uvicorn web.server:app --port 8000
```

Open <http://localhost:8000> for the landing page, or <http://localhost:8000/app> for the app.
Without an API key it runs in **offline playbook mode**. The message, domain and WHOIS checks
still work; the two web-search checks are reported as "Needs API key". In Agent mode you can
paste a key into the sidebar; it is sent with that one investigation and never stored.

```bash
pytest -q                     # 68 tests, no API key or internet needed
streamlit run app.py          # the earlier Streamlit UI still works, on http://localhost:8501
```

### Try it in one minute

1. On the landing page, click **Try a scam sample**, or in the app's sidebar under **Sample offers**
   click *Amazon 'work from home' task job*. It runs at once. The result is **Likely scam** (rule
   `R1_CORROBORATED_SCAM`), and each evidence item quotes the line of the offer it came from.
2. Click *Early-stage startup internship via gmail*. The result is **Suspicious**: there is risk,
   but nothing that proves fraud.
3. Click *Infosys campus offer*. The result is **Likely genuine** with internet access, or
   **Not enough evidence** offline, which is the cautious answer.
4. Click a source in the strip under the verdict to jump to its evidence. Scroll down for the
   **Tool-call trace**, and use **Export** for a Markdown or JSON report.
5. With an API key, switch **Mode** to *Agent*. Claude then plans the checks, and the two
   web-search tools run too.

## The five tools

| Tool | What it does | How | Evidence group |
|---|---|---|---|
| `extract_entities` | Company, role, emails, phones, UPI IDs, URLs/domains, amounts, payment sentences | Regex + Public Suffix List (deterministic) | (feeds the others) |
| `detect_red_flags` | Fees/deposits, UPI/crypto payment, OTP/PIN asks, task scams, unrealistic pay, WhatsApp-only, no interview, urgency | Fixed regex rules with severities; every hit is cited with a quote; negations ("we never charge a fee") are skipped | message content |
| `check_domain` | Free-mail recruiter, lookalike domains (`amaz0n-careers.in`), off-brand domains, email-vs-website mismatch, domain age, HTTPS | Offline brand list + homoglyph/typo matching; **RDAP** (modern WHOIS) and a TLS handshake | sender identity, domain registry |
| `verify_vacancy` | Is the role on the company's official careers page? Is the offer's domain the official one? | Claude sub-call with the **`web_search` server tool**; answer verified in code | official listing, sender identity |
| `web_reputation` | Scam complaints about the exact phone/email/UPI/domain | Claude sub-call with **`web_search`**; answer verified in code | public reports |

## How the verdict is decided (`pramaan/verdict_rules.py`)

Each evidence item has a **polarity** (risk / trust / info), a **severity** (low / medium / high)
and an **independence group**, meaning the source of truth it came from:

| Group | Question | Source |
|---|---|---|
| message content | What does the offer ask for? | the submitted text |
| sender identity | Is the sender who they claim to be? | email/domain vs. the company |
| domain registry | Is the website infrastructure real? | RDAP registry, TLS |
| official listing | Does the company itself advertise this job? | company careers page |
| public reports | Have other people reported it? | complaints on the web |

The rules are ordered and the first match wins:

| Rule | Verdict | Condition |
|---|---|---|
| R1 | **Likely scam** | ≥1 **high** risk (a direct fraud indicator such as a payment ask, a lookalike domain, or a verified complaint naming the exact number) **and** medium+ risk in **≥2 independent groups** |
| R2 | **Suspicious** | any other medium+ risk, including a direct fraud indicator seen in only one group |
| R3 | **Likely genuine** | no medium+ risk, medium+ trust in **≥2 independent groups**, and the message was scanned |
| R4 | **Not enough evidence** | everything else |

"Asks for a fee" and "asks via UPI" both come from reading the message, so they count as **one**
source. To reach *Likely scam* you need corroboration from a different source. Low-severity
items (urgency, a young domain) are shown to the user but never move the verdict.

## Safety

- **Two-independent-sources rule.** R1 can't fire on a single source (tested in `tests/test_rules.py`).
- **Tool-call budget.** At most `max_tool_calls` (default 8) executions and 10 model turns. Extra
  calls are refused, and the model is then forced to answer in text (`tool_choice: none`).
- **Graceful failure.** Every tool runs through `execute_safely`: input validation, a timeout,
  and exceptions caught. A check that breaks is recorded as *check failed* and one that can't
  run in this mode as *skipped*. Neither ever counts as evidence.
- **Real SDK path tested without a key.** `tests/test_sdk_integration.py` runs the actual
  Anthropic SDK against a mocked Messages API. It checks request shape, thinking blocks echoed
  back unchanged, `pause_turn` resumption, a rejected key falling back to the playbook, and the
  retry when the fallback beta is unavailable.
- **Fallback.** If Claude is unavailable (no key, network, refusal), a fixed playbook runs the
  same tools. Anthropic's server-side refusal fallback (`fallbacks: "default"`) is also enabled.
- **Safety net.** The deterministic tools (`extract_entities`, `detect_red_flags`, `check_domain`)
  always run, even if the model skipped them.
- **No hallucinated citations.** A URL from the web tools only counts if the `web_search` tool
  really returned it in that request. A complaint is graded *high* only if the identifier
  literally appears in the cited snippet or title.
- **Prompt-injection resistant.** The offer is fenced as untrusted `<offer>` data, the tools read
  the offer directly (not from LLM arguments), and the LLM can't set the verdict.
  `tests/test_samples.py` includes an injection attempt that still ends as *Likely scam*.
- **Brand fairness.** "Scammers impersonate Amazon" warnings are context, not evidence, and a
  well-known company is never itself labelled fake.

## Reusable agent core

`agent_core/` knows nothing about job offers:

| File | Responsibility |
|---|---|
| `evidence.py` | `Evidence`, `Citation`, `EvidenceLedger` (dedup, coverage per group) |
| `tools.py` | `Tool` contract, registry, `execute_safely` (validation, timeout, error capture) |
| `runner.py` | The Claude tool-use loop: budget, caching, playbook fallback, safety net |
| `rules.py` | First-match rule engine → `Decision` |
| `llm.py` | The only file that imports the Anthropic SDK; maps failures to `LLMUnavailable` |
| `trace.py` | Live trace events for the UI |

To reuse it for another problem (e.g. fake-invoice or phishing-link checks), write new tools,
evidence groups, a rulebook, a system prompt and a playbook, then call `AgentRunner.run()`, as
`pramaan/investigate.py` does. `tests/test_runner.py` exercises the core with toy tools only.

## Sample cases (`samples/`)

| Sample | Expected | Why |
|---|---|---|
| `1_scam_amazon_wfh` | Likely scam | ₹499 "refundable registration fee" to a UPI ID (message, high) + gmail recruiter and Amazon-lookalike domain (identity, high) |
| `2_genuine_infosys_campus` | Likely genuine | No asks; the recruiter and portal are on `infosys.com`, which is official (identity) and registered for decades (registry). Offline without internet → *Not enough evidence* |
| `3_ambiguous_startup_intern` | Suspicious | No money asked and a real interview offered, but a gmail recruiter and an unverifiable website: risk without a direct fraud indicator |

All names, numbers and domains in the samples are illustrative, written for this demo.

## Project layout

```
pramaan/
├── web/
│   ├── server.py           Starlette app: landing page, the app, JSON API (streams the live trace)
│   └── static/             index.html (landing), app.html (the app), style.css
├── app.py                  the earlier Streamlit UI (same logic, still works)
├── agent_core/             reusable agent core (see above)
├── pramaan/
│   ├── tools/              the five tools
│   ├── websearch.py        web_search sub-calls + URL verification
│   ├── domains.py          offline domain knowledge (PSL, free-mail, brands, lookalikes)
│   ├── signals.py          the five evidence groups
│   ├── verdict_rules.py    the rulebook
│   ├── prompts.py          system prompt
│   ├── investigate.py      wiring: runner + tools + playbook + rules
│   └── report.py           Markdown / JSON report
├── samples/                3 cases
└── tests/                  68 offline tests (scripted Claude, real SDK on a mocked API, faked network)
```

## AI tools, models and libraries

**In the product**

- **Claude Opus 5.5 via the Anthropic API** (`claude-opus-5-5`) is the planning agent (client
  tool use) and the reader in the two web-search sub-calls (the server-side `web_search_20260209`
  tool). It uses adaptive thinking with `effort: medium`, plus server-side refusal fallback.
  The model, effort and budget can be changed in `.env` (see `.env.example`).

**Used to build it**

- **Claude Code** (Anthropic's coding agent, also Claude Opus 5.5) helped write the code, tests and
  this README. It worked from a prompt drafted with Claude on claude.ai; every design decision
  and every file was reviewed by the author.

**Libraries** (`requirements.txt`)

| Library | Used for |
|---|---|
| [`anthropic`](https://pypi.org/project/anthropic/) | Anthropic Python SDK: the Messages API, tool use, `web_search` |
| [`starlette`](https://www.starlette.io) + [`uvicorn`](https://www.uvicorn.org) | The web server: pages, JSON API, the live trace streamed as NDJSON |
| [`streamlit`](https://streamlit.io) | The earlier UI in `app.py` |
| [`tldextract`](https://pypi.org/project/tldextract/) | Splitting domains with the Public Suffix List (`amaz0n-careers.co.in` → `amaz0n-careers`) |
| [`python-dotenv`](https://pypi.org/project/python-dotenv/) | Reading settings from `.env` |
| [`pytest`](https://pytest.org) | The 68 offline tests |

**Public services** (no key needed): [RDAP](https://about.rdap.org) through `rdap.org` for domain
registration dates, and a TLS handshake to check HTTPS.

## Deploy

`render.yaml` deploys the web app on [Render](https://render.com)'s free plan. In the Render
dashboard choose **New → Blueprint**, connect `pajiala99/pramaan` and click **Apply**. Render runs
`pip install -r requirements.txt`, starts `uvicorn web.server:app`, and checks `/api/health`.
Without a key it runs in offline mode. To enable Agent mode for every visitor, set
`ANTHROPIC_API_KEY` in the service's **Environment** tab, but every visitor's run then spends
that key's credits. A free service sleeps after 15 minutes idle and takes about a minute to wake.

The UI's design (colours, type, components) follows the team's earlier project
[Maryada](https://github.com/pajiala99/maryada). Fonts: Newsreader, Inter, IBM Plex Mono and
Noto Sans Devanagari, from Google Fonts.

## Limitations

- **The live demo runs offline.** No API key is set on the server, so it runs 3 of the 5 checks with the fixed playbook and makes no Claude calls. Agent mode (Claude planning the checks, plus the two web-search checks) needs an Anthropic API key, pasted in the app's sidebar or set as `ANTHROPIC_API_KEY` on the server.
- The known-brand list in `domains.py` is small and curated. Lookalike detection only covers those brands.
- RDAP coverage varies by TLD. When the registry can't answer, that group is marked *not checked*.
- Pattern rules are tuned for English/Hinglish Indian job scams.
- A *Likely genuine* verdict is not a guarantee. Genuine employers never ask candidates to pay.

---

Built by **Team Lightfos** for Homingo Hack Days 2026: Daksh Sharma (captain), Hardik Pajiala,
Ehsen Fazili and Aahuti Chawla.

**Hardik Pajiala** · [LinkedIn](https://linkedin.com/in/hardik-pajiala) · [Portfolio](https://pajiala99.github.io) · [GitHub](https://github.com/pajiala99)
