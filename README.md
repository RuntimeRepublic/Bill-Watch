# Bill-Watch

Bill-Watch is a volunteer project for reading Kansas and federal bills. Anyone can do the work. Anyone can check it.

**One-line rule:** every answer must fit one standard card, cite official sources, and pass a second person's check.

Kansas scope is every bill in the 2027-2028 biennium that the daily bot catches. Federal scope is AGCL bills only (FairTax lineage), listed by hand in [federal/agcl-bills.json](federal/agcl-bills.json).

This project follows the same pattern as [RuntimeRepublic/County-Map-Standard](https://github.com/RuntimeRepublic/County-Map-Standard): a public spec, a copy-paste prompt, a JSON schema, a checker, and a second-person review.

| File | What it is |
| --- | --- |
| [SPEC.md](SPEC.md) | The `bill-card/1` format, fields, and rules |
| [PROMPT.md](PROMPT.md) | The prompt to paste into your own AI |
| [schema/bill-card-1.schema.json](schema/bill-card-1.schema.json) | JSON Schema for a card |
| [tools/check.py](tools/check.py) | Checker (Python, no installs) |
| [examples/KS-example.json](examples/KS-example.json) | Filled example card (EXAMPLE, not a real bill) |
| [cards/KS/2027-2028/](cards/KS/2027-2028/) | Kansas cards |
| [cards/US/120th/](cards/US/120th/) | Federal AGCL cards |

## How to volunteer

1. **Claim a seat.** Pick a Kansas bill from the daily list in `data/ks/bills.json` (once the bot has run), or a federal bill from the hand-kept list. Say which bill you are taking so two people do not start the same card by accident.
2. **Read with your AI.** Use any AI: Claude, Grok, ChatGPT, Copilot, or Gemini. Paste [PROMPT.md](PROMPT.md), fill in the bill, and have the AI read official sources only.
3. **Submit a card.** Save the JSON. Run `python tools/check.py path/to/card.json` until it says `ok`. Open a pull request that adds the file under `cards/`, or file a GitHub issue with the bill-card form.
4. **A second person verifies.** Someone else, using a **different** AI, checks the card against the official sources and the checklist in [SPEC.md](SPEC.md). Judgment belongs only in Part B of the card.

Call signs only. No home addresses or personal data. One issue per letter. Never copy letters.

For entertainment and educational purposes only. Not legal advice. Facts are valid only as of the date they were last checked.
