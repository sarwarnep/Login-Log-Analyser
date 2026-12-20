# Login Log Analyser

Find repeated failed logins from the same IP address in a CSV export. The Python script runs locally and prints a JSON report. It makes no network requests.

## Try it

Use Python 3.11 or later. No extra packages are required. From the project folder, run

```sh
python analyse.py sample.csv
python -m unittest -v
```

The fictional sample contains four failures and one success. Three failures from 192.0.2.10 occurred between 09:03 and 09:06 UTC. A rolling five-minute window catches all three even though they fall on opposite sides of 09:05. The fourth failure at 09:19 falls outside that window.

## Use your own export

Keep real logs and reports outside the public repository. Use a UTF-8 CSV with these columns.

| Column | Format |
| --- | --- |
| timestamp | ISO 8601 with Z or a UTC offset |
| ip | IPv4 or IPv6 address |
| result | failure or success, case insensitive |

To flag at least five failures within ten minutes and save the output, run

```sh
python analyse.py ../logins.csv --threshold 5 --minutes 10 > ../report.json
```

The script sorts failures by time for each IP and reports the earliest peak when counts tie. Both window endpoints count. Successes do not reset the count. Invalid field values increase the invalid_rows count. Missing headers or malformed CSV syntax can stop the run.

## Interpretation

A finding is a reason to review the events. Shared IP addresses, mistyped passwords and outdated saved credentials can all produce repeated failures. Check the original account and device records before taking action. Duplicate rows count as separate events. The script keeps failure timestamps in memory and is intended for small offline exports.

## Contributing

Please include a test and use fictional data when proposing changes. This initial version was generated with AI assistance.
