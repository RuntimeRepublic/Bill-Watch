#!/usr/bin/env python3
"""Bill-Watch checker. Usage: python tools/check.py [FILE.json ...]

With no files, checks every JSON card under cards/. Standard library only.
Exit 1 on any error. Does not check the facts: a second person does that.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

FORMAT = "bill-card/1"
LEVELS = {"state", "federal"}
JURISDICTIONS = {"KS", "US"}
SESSIONS = {"2027-2028", "120th"}
TRIAGE = {"watch only", "full check"}
RESULTS = {"PASS", "PARTIAL", "FAIL", "UNVERIFIED"}
ALLOWED_HOSTS = ("kslegislature.gov", "congress.gov", "govinfo.gov")
TOP = [
    "format",
    "level",
    "jurisdiction",
    "session",
    "bill",
    "title",
    "sponsors",
    "committee",
    "summary",
    "laws_changed",
    "fiscal_note",
    "money",
    "new_power",
    "dates",
    "versions",
    "votes",
    "unverified",
    "agcl_check",
    "triage",
    "by",
    "review",
]
BY_RE = re.compile(r"^.+ \(AI: .+\)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KS_BILL_RE = re.compile(r"^(HB|SB|HCR|SCR|HR|SR) \d+$")
US_BILL_RE = re.compile(
    r"^(H\.R\.|S\.|H\.J\.Res\.|S\.J\.Res\.|H\.Con\.Res\.|S\.Con\.Res\.|H\.Res\.|S\.Res\.) \d+$"
)
PERSONAL = [
    (
        re.compile(
            r"\b\d{2,6}\s+[NSEW]?\.?\s*[A-Za-z]+\s+(st|street|ave|avenue|rd|road|dr|drive|ct|court|ln|lane|blvd|way)\b",
            re.I,
        ),
        "a street address",
    ),
    (re.compile(r"[^@\s/]+@[^@\s]+\.[a-z]{2,}", re.I), "an email address"),
    (re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"), "a phone number"),
]


def official_url(url: object) -> bool:
    if not isinstance(url, str) or not url.startswith("https://"):
        return False
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in ALLOWED_HOSTS)


def sourced_string(obj: object, where: str, err: list[str]) -> str | None:
    if not isinstance(obj, dict):
        err.append(f"{where} must be an object with value and source")
        return None
    for k in obj:
        if k not in ("value", "source"):
            err.append(f"{where}: unknown field {k}")
    if "value" not in obj:
        err.append(f"{where}: missing value")
    if "source" not in obj:
        err.append(f"{where}: missing source")
    elif not official_url(obj.get("source")):
        err.append(f"{where}: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")
    val = obj.get("value")
    if not isinstance(val, str):
        err.append(f"{where}: value must be a string")
        return None
    return val


def sourced_list(obj: object, where: str, err: list[str]) -> None:
    if not isinstance(obj, dict):
        err.append(f"{where} must be an object with value and source")
        return
    for k in obj:
        if k not in ("value", "source"):
            err.append(f"{where}: unknown field {k}")
    if "source" not in obj or not official_url(obj.get("source")):
        err.append(f"{where}: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")
    val = obj.get("value")
    if not isinstance(val, list) or any(not isinstance(x, str) for x in val):
        err.append(f"{where}: value must be a list of strings")


def sourced_bool(obj: object, where: str, err: list[str]) -> bool | None:
    if not isinstance(obj, dict):
        err.append(f"{where} must be an object with value and source")
        return None
    for k in obj:
        if k not in ("value", "source"):
            err.append(f"{where}: unknown field {k}")
    if "source" not in obj or not official_url(obj.get("source")):
        err.append(f"{where}: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")
    val = obj.get("value")
    if not isinstance(val, bool):
        err.append(f"{where}: value must be true or false")
        return None
    return val


def ai_name(label: str) -> str:
    m = re.search(r"\(AI: (.+)\)$", label.strip())
    return m.group(1).strip().lower() if m else ""


def check(d: object) -> list[str]:
    err: list[str] = []
    if not isinstance(d, dict):
        return ["the file is not a JSON object"]
    for k in TOP:
        if k not in d:
            err.append(f"missing field: {k}")
    for k in d:
        if k not in TOP:
            err.append(f"unknown field: {k}")
    if d.get("format") != FORMAT:
        err.append('format must be "bill-card/1"')
    level, juris, session = d.get("level"), d.get("jurisdiction"), d.get("session")
    if level not in LEVELS:
        err.append('level must be "state" or "federal"')
    if juris not in JURISDICTIONS:
        err.append('jurisdiction must be "KS" or "US"')
    if session not in SESSIONS:
        err.append('session must be "2027-2028" or "120th"')
    if level == "state" and (juris != "KS" or session != "2027-2028"):
        err.append("a state card must use jurisdiction KS and session 2027-2028")
    if level == "federal" and (juris != "US" or session != "120th"):
        err.append("a federal card must use jurisdiction US and session 120th")
    bill = d.get("bill")
    if not isinstance(bill, str) or not bill.strip():
        err.append("bill is empty")
    elif juris == "KS" and not KS_BILL_RE.fullmatch(bill):
        err.append('Kansas bill must look like "HB 2001" or "SB 1"')
    elif juris == "US" and not US_BILL_RE.fullmatch(bill):
        err.append('federal bill must look like "H.R. 25"')

    title = sourced_string(d.get("title"), "title", err)
    sourced_list(d.get("sponsors"), "sponsors", err)
    sourced_string(d.get("committee"), "committee", err)
    summary = sourced_string(d.get("summary"), "summary", err)
    sourced_list(d.get("laws_changed"), "laws_changed", err)
    sourced_string(d.get("fiscal_note"), "fiscal_note", err)

    money = d.get("money")
    money_true = False
    if not isinstance(money, dict):
        err.append("money must be an object")
    else:
        for k in money:
            if k not in ("raises", "spends", "pledges", "exempts", "source"):
                err.append(f"money: unknown field {k}")
        for flag in ("raises", "spends", "pledges", "exempts"):
            if flag not in money:
                err.append(f"money: missing {flag}")
            elif not isinstance(money.get(flag), bool):
                err.append(f"money.{flag} must be true or false")
            elif money.get(flag) is True:
                money_true = True
        if "source" not in money or not official_url(money.get("source")):
            err.append("money: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")

    new_power = sourced_bool(d.get("new_power"), "new_power", err)

    dates = d.get("dates")
    if not isinstance(dates, list):
        err.append("dates must be a list")
    else:
        for i, row in enumerate(dates):
            where = f"dates[{i}]"
            if not isinstance(row, dict):
                err.append(f"{where} is not an object")
                continue
            for k in row:
                if k not in ("event", "date", "source"):
                    err.append(f"{where}: unknown field {k}")
            if not str(row.get("event", "")).strip():
                err.append(f"{where}: event is empty")
            if not DATE_RE.fullmatch(str(row.get("date", ""))):
                err.append(f"{where}: date must be YYYY-MM-DD")
            if not official_url(row.get("source")):
                err.append(f"{where}: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")

    versions = d.get("versions")
    if not isinstance(versions, list):
        err.append("versions must be a list")
    else:
        for i, row in enumerate(versions):
            where = f"versions[{i}]"
            if not isinstance(row, dict):
                err.append(f"{where} is not an object")
                continue
            for k in row:
                if k not in ("name", "url", "source"):
                    err.append(f"{where}: unknown field {k}")
            if not str(row.get("name", "")).strip():
                err.append(f"{where}: name is empty")
            if not official_url(row.get("url")):
                err.append(f"{where}: url must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")
            if not official_url(row.get("source")):
                err.append(f"{where}: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")

    votes = d.get("votes")
    if not isinstance(votes, list):
        err.append("votes must be a list")
    else:
        for i, row in enumerate(votes):
            where = f"votes[{i}]"
            if not isinstance(row, dict):
                err.append(f"{where} is not an object")
                continue
            for k in row:
                if k not in ("chamber", "date", "yea", "nay", "url", "source"):
                    err.append(f"{where}: unknown field {k}")
            if not str(row.get("chamber", "")).strip():
                err.append(f"{where}: chamber is empty")
            if not DATE_RE.fullmatch(str(row.get("date", ""))):
                err.append(f"{where}: date must be YYYY-MM-DD")
            for n in ("yea", "nay"):
                v = row.get(n)
                if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                    err.append(f"{where}: {n} must be a whole number 0 or more")
            if not official_url(row.get("url")):
                err.append(f"{where}: url must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")
            if not official_url(row.get("source")):
                err.append(f"{where}: source must be an https official URL (kslegislature.gov, congress.gov, govinfo.gov)")

    unverified = d.get("unverified")
    if not isinstance(unverified, list) or any(not isinstance(x, str) or not x.strip() for x in unverified):
        err.append("unverified must be a list of short labels")

    agcl = d.get("agcl_check")
    if not isinstance(agcl, list):
        err.append("agcl_check must be a list")
    else:
        for i, row in enumerate(agcl):
            where = f"agcl_check[{i}]"
            if not isinstance(row, dict):
                err.append(f"{where} is not an object")
                continue
            for k in row:
                if k not in ("question", "control", "result", "bill_section", "note"):
                    err.append(f"{where}: unknown field {k}")
            for k in ("question", "control", "result", "bill_section", "note"):
                if k not in row:
                    err.append(f"{where}: missing {k}")
            if not str(row.get("question", "")).strip():
                err.append(f"{where}: question is empty")
            if not str(row.get("control", "")).strip():
                err.append(f"{where}: control is empty")
            if row.get("result") not in RESULTS:
                err.append(f"{where}: result must be PASS, PARTIAL, FAIL, or UNVERIFIED")

    triage = d.get("triage")
    if triage not in TRIAGE:
        err.append('triage must be "watch only" or "full check"')
    needs_full = money_true or new_power is True
    if needs_full and triage != "full check":
        err.append('triage must be "full check" when money or new_power is true')
    if not needs_full and triage == "full check" and isinstance(money, dict) and new_power is False:
        # full check is allowed even when flags are false; watch only is the default, not a hard error
        pass

    by = d.get("by")
    if not isinstance(by, str) or not BY_RE.fullmatch(by.strip()):
        err.append('by must look like "CallSign (AI: Name)"')

    review = d.get("review")
    if not isinstance(review, dict):
        err.append("review must be an object")
    else:
        for k in review:
            if k not in ("level", "verifier", "notes"):
                err.append(f"review: unknown field {k}")
        for k in ("level", "verifier", "notes"):
            if k not in review:
                err.append(f"review: missing {k}")
        if review.get("level") not in (1, 2):
            err.append("review.level must be 1 or 2")
        if not isinstance(review.get("verifier"), str):
            err.append("review.verifier must be a string")
        if not isinstance(review.get("notes"), str):
            err.append("review.notes must be a string")
        if review.get("level") == 2:
            verifier = str(review.get("verifier", "")).strip()
            if not BY_RE.fullmatch(verifier):
                err.append('review.level 2 needs verifier as "CallSign (AI: Name)"')
            elif isinstance(by, str) and ai_name(by) and ai_name(verifier) == ai_name(by):
                err.append("the verifier must use a different AI from the author")

    if isinstance(summary, str):
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", summary.strip()) if s]
        if len(sentences) != 2:
            err.append("summary must be two sentences")

    if isinstance(title, str) and "EXAMPLE, not a real bill" in title:
        pass

    text = json.dumps({k: v for k, v in d.items() if k not in ("title",)})
    text = re.sub(r'"source": "[^"]*"', "", text)
    text = re.sub(r'"url": "[^"]*"', "", text)
    for pat, what in PERSONAL:
        if pat.search(text):
            err.append(f"looks like it contains {what}: remove personal data")
    return err


def card_paths(args: list[str]) -> list[Path]:
    if args:
        return [Path(a) for a in args]
    root = Path("cards")
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*.json") if p.is_file())


def main(argv: list[str]) -> int:
    paths = card_paths(argv)
    if not paths:
        print("ok: no cards yet")
        return 0
    bad = 0
    for p in paths:
        try:
            with p.open(encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {p}: not valid JSON ({e})")
            bad += 1
            continue
        err = check(data)
        if err:
            bad += 1
            print(f"FAIL {p}")
            for e in err:
                print(f" - {e}")
        else:
            print(f"ok {p}: {data.get('bill')} ({data.get('jurisdiction')} {data.get('session')})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
