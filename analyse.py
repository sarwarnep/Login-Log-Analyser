"""Report peak failed login counts per source IP in a rolling window."""
import argparse
import csv
import json
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address


def analyse(stream, minutes=5, threshold=3):
    if minutes < 1 or threshold < 1:
        raise ValueError("Minutes and threshold must be positive")
    rows = csv.DictReader(stream, strict=True)
    if not {"timestamp", "ip", "result"} <= set(rows.fieldnames or []):
        raise ValueError("CSV needs timestamp, ip and result columns")
    failures = defaultdict(list)
    invalid = successes = 0
    for row in rows:
        try:
            stamp, source, result = (row[k].strip() for k in ("timestamp", "ip", "result"))
            when = datetime.fromisoformat(stamp)
            source = str(ip_address(source))
            if when.tzinfo is None or result.lower() not in ("failure", "success"):
                raise ValueError
            when = when.astimezone(timezone.utc)
        except (ValueError, AttributeError, OverflowError):
            invalid += 1
            continue
        if result.lower() == "failure":
            failures[source].append(when)
        else:
            successes += 1

    span = timedelta(minutes=minutes)
    findings = []
    for source, times in sorted(failures.items()):
        window = deque()
        peak = 0
        for end in sorted(times):
            window.append(end)
            while end - window[0] > span:
                window.popleft()
            if len(window) > peak:
                peak = len(window)
                first, last = window[0], end
        if peak >= threshold:
            findings.append(dict(ip=source, peak=peak, first=first.isoformat(),
                                 last=last.isoformat()))
    return dict(minutes=minutes, threshold=threshold, invalid_rows=invalid,
                successes=successes, failures=sum(map(len, failures.values())),
                findings=sorted(findings, key=lambda item: -item["peak"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--minutes", type=int, default=5)
    parser.add_argument("--threshold", type=int, default=3)
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            print(json.dumps(analyse(stream, args.minutes, args.threshold), indent=2))
    except (ValueError, OSError, OverflowError, csv.Error) as error:
        parser.error(str(error))
