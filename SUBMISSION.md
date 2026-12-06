# Submitting PRAMAAN to Homingo Hack Days

**Deadline: Sunday 6 Dec 2026, 11:59 PM IST.** You can edit a submission until then, so submit a
first version early and update it later. In a team, the captain submits: for team Lightfos
(code `HK-P2BFRB`) that is **Daksh Sharma**, signed in with the email he registered with.

Dashboard: <https://hackathon.homingo.co.in/me> → **Submit project**

## Form text (copy and paste)

**Project name**

```
PRAMAAN: recruitment-scam investigation agent
```

**Short summary**

```
PRAMAAN checks whether a job offer is a recruitment scam. Paste the message or email; a Claude
agent (Claude Opus 5.5, tool use + web search) decides which of five checks to run: red flags in
the text, the recruiter's email and website domain (lookalikes, free mail, RDAP age, HTTPS),
whether the job is on the company's official careers page, and public scam reports for the exact
phone, email or UPI ID. Every finding becomes an evidence item with a citation, and a fixed
rulebook, not the LLM, gives the verdict: Likely genuine, Suspicious, Likely scam or Not enough
evidence. "Likely scam" needs evidence from two independent sources. It works offline without an
API key using a fixed playbook, resists prompt injection in the offer, and has 68 offline tests.
```

**Repository link**

```
https://github.com/pajiala99/pramaan
```

**Demo video link**: the YouTube (unlisted), Loom or Google Drive link, once recorded.

**Live link**

```
https://pramaan-bqv3.onrender.com
```

It's on Render's free plan. The free plan sleeps when idle, so open it a minute before judges might.

## Checklist

- [x] Repository is public: <https://github.com/pajiala99/pramaan>
- [x] README covers what it does, how to install and run it, and the AI tools, models and libraries used
- [x] Tests pass (68) and CI is green
- [ ] Repo opens in a **private / incognito window** without signing in
- [ ] Demo video recorded from a clean start (script below)
- [ ] Video plays in a **private window** (YouTube: *Unlisted*, not *Private*; Drive: *Anyone with the link*)
- [ ] Video link added to the README table at the top, and pushed
- [ ] Form saved on the dashboard
- [ ] Each link in the saved form opened once more and checked

## Demo video script (about 2 to 3 minutes)

Record from a clean start so the run is the same every time: a fresh terminal, `uvicorn web.server:app --port 8000`
(or the Render link, opened once beforehand to wake it), a new browser tab, and **Offline** mode (no API key, so no network surprises). Close
other tabs and notifications. Use 1080p and zoom the browser to about 125%.

| Time | Show | Say (roughly) |
|---|---|---|
| 0:00 | Landing page (`/`), the headline and example verdict | "Job scams in India ask freshers for a 'registration fee'. PRAMAAN is an agent that investigates an offer and shows its evidence." |
| 0:20 | **Try a scam sample** (or the app's sidebar → *Amazon 'work from home'*), the trace streaming in | "Claude plans the checks. Here it runs offline, so a fixed playbook calls the same five tools." |
| 0:40 | Verdict **Likely scam**, rule `R1_CORROBORATED_SCAM`, risk 3 / 5 | "The verdict comes from a fixed rulebook, not the LLM. 'Likely scam' needs two independent sources: the ₹499 UPI fee in the message, plus a lookalike domain and a Gmail recruiter." |
| 1:00 | The five-source strip, then the evidence cards: quotes under E1, E9 | "Every item cites the exact line or lookup it came from. Low-severity items are shown but never move the verdict." |
| 1:20 | Scroll to the **Tool-call trace** card | "Every tool call, with its budget. A failed check is marked 'not checked', never counted as evidence." |
| 1:35 | Sidebar → *Early-stage startup internship* → *Suspicious* | "Risky but not proven: no money asked, so it is *Suspicious*, not *Scam*." |
| 1:55 | Sidebar → *Infosys campus offer* → *Likely genuine* | "Official domain, registered for decades, no asks. Two trust sources give *Likely genuine*." |
| 2:10 | (If you have a key) switch to **Agent** mode, run sample 1, show the Claude lines and web-search citations in the trace | "With a key, Claude Opus 5.5 plans the calls and searches the web for the careers page and complaints. Only URLs the search really returned are accepted." |
| 2:35 | **Export** card, then `pytest -q` in the terminal: 68 passed | "Reports export as Markdown or JSON. 68 tests run without a key or internet, including a prompt-injection attempt." |

Tips: record with OBS, the Windows Game Bar (Win+Alt+R) or Loom. Rehearse once. If a take goes
wrong, restart from the clean start rather than editing.

## After submitting

Edits are allowed until the deadline. If you change the README or the code, push to `main`.
The form links stay the same.
