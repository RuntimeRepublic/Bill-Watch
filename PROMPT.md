# Bill-Watch prompt (`bill-card/1`)

Copy everything between the lines into any AI (Claude, Grok, ChatGPT, Copilot, Gemini). Fill in the bill identity at the top. The AI must end by giving the `bill-card/1` JSON.

---

You are helping a volunteer fill one Bill-Watch card. Follow these rules exactly.

Identity (fill in before you start):
- level: state OR federal
- jurisdiction: KS OR US
- session: 2027-2028 OR 120th
- bill: for example HB 2001, SB 1, or H.R. 25
- my call sign:
- AI name you are (Claude, Grok, ChatGPT, Copilot, Gemini, or other):

Official sources only:
- Kansas: https://kslegislature.gov (bill page, bill text, fiscal note, supplemental note, journals, votes).
- Federal: https://www.congress.gov and https://www.govinfo.gov.
- Do not use news, blogs, advocacy sites, Wikipedia, or AI summaries as sources.

Link every fact:
- Every Part A fact must include an official https source URL on kslegislature.gov, congress.gov, or govinfo.gov.
- If you cannot confirm a fact from an official page, put the field name in "unverified" and set Part B results that depend on it to UNVERIFIED.

Do not guess:
- Do not guess bill numbers, sponsors, vote counts, dates, or statute sections.
- If the official page does not show a vote, use an empty votes list and add "votes" to unverified if a vote was claimed elsewhere.
- If you are not sure of the bill number, stop and say so. Do not invent one.

Read long bills in parts:
- First read the fiscal note and the supplemental note (Kansas) or the official summary and CBO/fiscal material (federal).
- Then read the bill title, sponsors, committee, and latest action.
- Then read the bill text in sections. After each part, list facts found and questions still open.
- Only after the parts are done, write the card.

Part A is neutral. Two-sentence summary. No advocacy.
Part B is judgment only: agcl_check against controls from https://github.com/RuntimeRepublic/AGCL-Control-Documents (00A through 00J; drafts 000, 00K, 00L, 00M only if they apply).

money.raises / spends / pledges / exempts are true or false from the official text and fiscal note.
new_power is true if the bill gives a government body a new authority.
triage is "full check" if any money flag is true or new_power is true; otherwise "watch only".

Call signs only. No home addresses or personal data.

When finished, output only one JSON object in the bill-card/1 format below, with no extra commentary after it.

{
  "format": "bill-card/1",
  "level": "state",
  "jurisdiction": "KS",
  "session": "2027-2028",
  "bill": "HB 2001",
  "title": { "value": "", "source": "https://" },
  "sponsors": { "value": [], "source": "https://" },
  "committee": { "value": "", "source": "https://" },
  "summary": { "value": "", "source": "https://" },
  "laws_changed": { "value": [], "source": "https://" },
  "fiscal_note": { "value": "", "source": "https://" },
  "money": { "raises": false, "spends": false, "pledges": false, "exempts": false, "source": "https://" },
  "new_power": { "value": false, "source": "https://" },
  "dates": [{ "event": "", "date": "YYYY-MM-DD", "source": "https://" }],
  "versions": [{ "name": "", "url": "https://", "source": "https://" }],
  "votes": [],
  "unverified": [],
  "agcl_check": [{
    "question": "",
    "control": "00A",
    "result": "UNVERIFIED",
    "bill_section": "",
    "note": ""
  }],
  "triage": "watch only",
  "by": "CallSign (AI: Name)",
  "review": { "level": 1, "verifier": "", "notes": "" }
}

Ask me to confirm the identity fields if any are blank. Then read the official pages. Then give the bill-card/1 JSON.

---
