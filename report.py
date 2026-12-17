"""Render saved observer snapshots as a self-contained HTML report."""
import argparse
import html
import json
from pathlib import Path


def render(snapshots):
    if not snapshots:
        raise ValueError('At least one snapshot is required')
    chain = snapshots[0]['chain']
    if any(s['chain'] != chain for s in snapshots):
        raise ValueError('Snapshots must refer to the same chain')
    snapshots = sorted(snapshots, key=lambda s: s['timestamp'])
    low = min(s['finalized_height'] for s in snapshots)
    high = max(s['finalized_height'] for s in snapshots)
    rows = []
    for s in snapshots:
        progress = (s['finalized_height']-low) / max(1, high-low) * 100
        rows.append('<tr><td>'+html.escape(s['timestamp'])+'</td><td>'+str(s['finalized_height'])+
                    '<div class="track"><i style="width:'+str(progress)+'%"></i></div></td><td>'+
                    str(s['runtime_spec'])+'</td><td>'+str(s['health']['peers'])+'</td><td>'+
                    ('Syncing' if s['health']['isSyncing'] else 'Ready')+'</td><td>'+str(s['elapsed_ms'])+' ms</td></tr>')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Bittensor Observer</title><style>
*{box-sizing:border-box}body{margin:0;background:#111b29;color:#e3edf8;font:16px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:50px auto;padding:24px}h1{font-size:44px;margin:0}small{color:#72dbcc;letter-spacing:.14em}
p{color:#aabed2}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin:28px 0}
section,table{background:#1b2b40;border:1px solid #354c65;border-radius:12px}section{padding:18px}strong{display:block;font-size:30px;color:#72dbcc}
table{width:100%;border-spacing:0;overflow:hidden}th,td{text-align:left;padding:12px;border-bottom:1px solid #354c65}th{color:#aabed2}
.track{height:5px;background:#354c65;border-radius:5px;margin-top:5px}.track i{display:block;background:#72dbcc;height:100%;border-radius:5px}
</style><main><small>READ-ONLY NETWORK DIAGNOSTICS</small><h1>Bittensor Observer</h1><p>Saved RPC observations · '''+html.escape(chain)+'''</p>
<div class="cards"><section>Latest finalized height<strong>'''+str(snapshots[-1]['finalized_height'])+'''</strong></section>
<section>Observed block change<strong>'''+str(snapshots[-1]['finalized_height']-snapshots[0]['finalized_height'])+'''</strong></section>
<section>Snapshots<strong>'''+str(len(snapshots))+'''</strong></section></div>
<table><thead><tr><th>UTC time</th><th>Finalized height</th><th>Runtime</th><th>Peers</th><th>Node state</th><th>Latency</th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table>
<p>Observations describe one endpoint. Compare multiple trusted nodes before drawing network-wide conclusions.</p></main></html>'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('snapshots', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    data = [json.loads(p.read_text(encoding='utf-8')) for p in args.snapshots]
    with args.output.open('x', encoding='utf-8') as f:
        f.write(render(data))


if __name__ == '__main__':
    main()
