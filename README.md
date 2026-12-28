# Bittensor Observer

A read-only developer diagnostic tool for comparing finalized Bittensor chain snapshots. It reports node health, finalized height and hash, runtime version and request latency. Comparisons reveal stalled finality or runtime changes. A single endpoint's response cannot establish network-wide health.

## Run

Use Python 3.11 or newer. Install dependencies with `python -m pip install -r requirements.txt` in a virtual environment.

```text
python -m unittest -v
python observer.py --output first.json
python observer.py --compare first.json --output second.json
python report.py first.json second.json --output report.html
```

The default endpoint is the public Finney endpoint. Use `--endpoint` to select another trusted WebSocket node. Output files are created exclusively and never overwritten. The tool has no wallet, signing or transaction functionality.

## Replay the included evidence offline

No RPC connection is required to reproduce the saved report. From the repository root:

```text
python report.py snapshot-20261217-a.json snapshot-20261217-b.json snapshot-20261217-c.json --output replay.html
```

Open `replay.html` in a browser. It contains three rows, latest finalized height 9,740,621, and four observed blocks of progress. Choose a new output filename if `replay.html` already exists. The snapshots are historical observations from December 17, 2026, not a live network status. `elapsed_ms` measures the entire snapshot collection (connection plus five RPC requests), not an individual request or a block time.

## Validation

On 2026-12-17 the unit tests passed. Three live RPC snapshots returned Bittensor, runtime spec 508 and a non-syncing node with 129 peers. The first two snapshots shared finalized height 9740617. The third, taken about 45 seconds later, returned 9740621, a delta of four blocks. The JSON files preserve the observed responses. Chrome rendered the generated report with all three rows.

[Watch or download the 12-second recorded demo](https://github.com/luxedigitalnest/bittensor-observer/blob/main/observer-demo.mp4). It is a page-only Chrome recording of the saved reports, demonstrates the report stages, and contains no live wallet activity. The recording script is not included in this repository; the offline replay above reproduces the underlying report.

## Hackathon entry

Developer Tools & Infrastructure track. HackQuest project: https://www.hackquest.io/projects/Bittensor-Observer The official page displays conflicting January 12 and January 19 dates. Use January 12 15:59 UTC as the conservative submission deadline until clarified.

https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon

