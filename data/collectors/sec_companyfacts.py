"""Download SEC company-facts JSON for one CIK with an explicit User-Agent.

Use for structured fact retrieval, not bulk text pretraining. Review filing and
reuse rights before storing or redistributing underlying filing text.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen


def normalize_cik(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if not digits or len(digits) > 10:
        raise ValueError("CIK must contain 1 to 10 digits")
    return digits.zfill(10)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cik", required=True, help="SEC Central Index Key")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    user_agent = os.getenv("SEC_USER_AGENT", "").strip()
    if not user_agent or "@" not in user_agent:
        parser.error("Set SEC_USER_AGENT to an application name and monitored contact email")

    cik = normalize_cik(args.cik)
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    request = Request(url, headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
    with urlopen(request, timeout=45) as response:
        payload = json.load(response)

    output = Path(args.output or f"data/raw/sec_companyfacts_{cik}.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print(f"Saved SEC company facts to {output}")


if __name__ == "__main__":
    main()
