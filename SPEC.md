# Bill-Watch card format: `bill-card/1`

**Status:** version 1, 2026-12-29.

For entertainment and educational purposes only. Not legal advice. Information is valid only as of the date it was last checked.

## 1. What a bill card is

A bill card is one JSON file for one bill. It has two parts.

- **Part A** is facts. Neutral. Every fact has an official source URL.
- **Part B** is `agcl_check`. Judgment lives only here. It uses controls from [RuntimeRepublic/AGCL-Control-Documents](https://github.com/RuntimeRepublic/AGCL-Control-Documents).

A second person, using a different AI, checks the card.

## 2. Which bills

- **Kansas:** every bill in the 2027-2028 biennium caught by the daily bot (`data/ks/bills.json`).
- **Federal:** AGCL bills only (FairTax lineage), listed by hand in [federal/agcl-bills.json](federal/agcl-bills.json). Add a 120th Congress number by pull request when the bill is filed.

## 3. Identity fields

| Field | Rule |
| --- | --- |
| `format` | `"bill-card/1"` |
| `level` | `"state"` or `"federal"` |
| `jurisdiction` | `"KS"` or `"US"` |
| `session` | `"2027-2028"` for Kansas; `"120th"` for federal |
| `bill` | Display number, for example `"HB 2001"`, `"SB 1"`, `"H.R. 25"` |

`level`, `jurisdiction`, and `session` must agree: Kansas cards are `state` / `KS` / `2027-2028`. Federal cards are `federal` / `US` / `120th`.

## 4. Part A — facts (neutral)

Each fact is an object with a value and a `source`. The source is an official `https` URL on `kslegislature.gov`, `congress.gov`, or `govinfo.gov` (including subdomains such as `www.congress.gov`).

| Field | Content |
| --- | --- |
| `title` | `{ "value": "...", "source": "https://..." }` |
| `sponsors` | `{ "value": ["..."], "source": "https://..." }` |
| `committee` | `{ "value": "...", "source": "https://..." }` |
| `summary` | `{ "value": "Two sentences.", "source": "https://..." }` — two sentences, no advocacy |
| `laws_changed` | `{ "value": ["K.S.A. ..." or "U.S.C. ..."], "source": "https://..." }` |
| `fiscal_note` | `{ "value": "...", "source": "https://..." }` |
| `money` | `{ "raises": true/false, "spends": true/false, "pledges": true/false, "exempts": true/false, "source": "https://..." }` |
| `new_power` | `{ "value": true/false, "source": "https://..." }` |
| `dates` | list of `{ "event", "date", "source" }` — `date` is `YYYY-MM-DD` |
| `versions` | list of `{ "name", "url", "source" }` — `url` is the official text |
| `votes` | list of `{ "chamber", "date", "yea", "nay", "url", "source" }` — empty if there is no vote yet |

Anything not checked goes in `"unverified": []` as short labels, for example `"fiscal_note"` or `"votes"`. Do not guess. If a fact is unverified, still give the best official link you have, and name the field in `unverified`.

## 5. Part B — `agcl_check`

A list of:

```json
{
  "question": "Does the bill cite a constitutional or statutory authority for the new power?",
  "control": "00H",
  "result": "PASS",
  "bill_section": "Sec. 2",
  "note": "Short reason tied to the bill text."
}
```

`result` is one of: `PASS`, `PARTIAL`, `FAIL`, `UNVERIFIED`.

`control` is a control id from AGCL-Control-Documents, for example `00A` (Authority and Expiration), `00B` (Signal and Non-Interference), `00C` (Property Rights and Pooling), `00D` (Exit and Disengagement), `00E` (Debt and Intergenerational Liability), `00F` (Uncertainty and Black-Swan Stress), `00G` (Transparency and Public Ledger), `00H` (Constitutional Compatibility), `00I` (Enforcement and Remedy), `00J` (System Amendment and Version Control). Draft controls (`000`, `00K`, `00L`, `00M`) may be named when they apply; say so in `note`.

Part A stays neutral. Do not put PASS/FAIL language in the summary.

## 6. Triage, author, review

| Field | Rule |
| --- | --- |
| `triage` | `"watch only"` or `"full check"`. Use `"full check"` if any `money` flag is true or `new_power.value` is true. |
| `by` | `"CallSign (AI: Name)"` — the person who wrote the card |
| `review` | `{ "level", "verifier", "notes" }` |

`review.level` is `1` (card submitted) or `2` (second person verified). Level 2 needs `verifier` as `"CallSign (AI: Name)"`, and that AI name must differ from the AI in `by`.

## 7. Rules

1. **Official sources only.** Every fact links to `kslegislature.gov`, `congress.gov`, or `govinfo.gov`. Anything unchecked goes in `unverified`.
2. **Call signs only.** No legal names required. No home addresses, emails, phone numbers, or other personal data.
3. **One issue per letter.** One bill card, one issue or one pull-request file.
4. **Never copy letters.** Do not paste another volunteer's card, prompt output, or letter. Read the bill yourself.
5. **Do not guess** bill numbers, vote counts, or dates.
6. **Long bills:** read in parts. Read the fiscal note and the supplemental note first.

## 8. File names and places

- Kansas: `cards/KS/2027-2028/HB-2001.json`
- Federal: `cards/US/120th/HR-25.json`
- Example (not a real bill): [examples/KS-example.json](examples/KS-example.json)

The exact machine rules are in [schema/bill-card-1.schema.json](schema/bill-card-1.schema.json). Run `python tools/check.py FILE.json`. The checker does not check the facts. A second person does that.

## 9. Verifier checklist

- [ ] The checker passes.
- [ ] Every source link opens and is an official page for this bill.
- [ ] Title, sponsors, committee, laws changed, fiscal note, dates, versions, and votes match the source.
- [ ] `unverified` lists every fact that was not confirmed.
- [ ] `triage` is `"full check"` when money or new power is true.
- [ ] Part A is neutral. Judgment is only in Part B.
- [ ] The verifier used a different AI from the author.
- [ ] Call signs only. No personal data.

## 10. Changes

The format is versioned (`bill-card/1`). Breaking changes get a new version number. Propose changes as an issue.
