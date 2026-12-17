"""Read-only Bittensor RPC diagnostics. Never signs or sends transactions."""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from websockets.sync.client import connect

ENDPOINT = 'wss://entrypoint-finney.opentensor.ai:443'
METHODS = ('system_chain', 'system_health', 'chain_getFinalizedHead', 'chain_getHeader', 'state_getRuntimeVersion')


def rpc(ws, request_id, method, params=None):
    if method not in METHODS:
        raise ValueError('Only read-only diagnostic methods are permitted')
    ws.send(json.dumps(dict(jsonrpc='2.0', id=request_id, method=method, params=params or [])))
    response = json.loads(ws.recv(timeout=20))
    if response.get('id') != request_id or 'error' in response or 'result' not in response:
        raise RuntimeError(f'{method}: invalid RPC response {response.get("error", "") }')
    return response['result']


def collect(endpoint=ENDPOINT):
    started = time.monotonic()
    with connect(endpoint, open_timeout=15, max_size=2_000_000) as ws:
        chain = rpc(ws, 1, 'system_chain')
        health = rpc(ws, 2, 'system_health')
        finalized = rpc(ws, 3, 'chain_getFinalizedHead')
        header = rpc(ws, 4, 'chain_getHeader', [finalized])
        runtime = rpc(ws, 5, 'state_getRuntimeVersion')
    return dict(timestamp=datetime.now(timezone.utc).isoformat(), chain=chain,
                health=health, finalized_hash=finalized, finalized_height=int(header['number'], 16),
                runtime_spec=runtime['specVersion'], elapsed_ms=round((time.monotonic()-started)*1000))


def compare(previous, current):
    if previous['chain'] != current['chain']:
        raise ValueError('Cannot compare different chains')
    return dict(block_delta=current['finalized_height']-previous['finalized_height'],
                runtime_changed=current['runtime_spec'] != previous['runtime_spec'],
                syncing=current['health']['isSyncing'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--endpoint', default=ENDPOINT)
    parser.add_argument('--output', type=Path, help='Create a new JSON snapshot; existing files are preserved')
    parser.add_argument('--compare', type=Path, help='Compare against an earlier snapshot')
    args = parser.parse_args()
    result = collect(args.endpoint)
    if args.compare:
        result['comparison'] = compare(json.loads(args.compare.read_text(encoding='utf-8')), result)
    rendered = json.dumps(result, indent=2)
    if args.output:
        with args.output.open('x', encoding='utf-8') as f:
            f.write(rendered + '\n')
    print(rendered)


if __name__ == '__main__':
    main()
