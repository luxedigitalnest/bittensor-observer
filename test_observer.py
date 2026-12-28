import json
from pathlib import Path
import unittest
from observer import compare, rpc
from report import render


class FakeSocket:
    def __init__(self, response):
        self.response = response
        self.sent = None

    def send(self, value):
        self.sent = value

    def recv(self, timeout):
        return self.response


class ObserverTests(unittest.TestCase):
    def test_rpc_response(self):
        self.assertEqual(rpc(FakeSocket('{"id":1,"result":"Bittensor"}'), 1, 'system_chain'), 'Bittensor')

    def test_reject_write(self):
        ws = FakeSocket('{}')
        with self.assertRaises(ValueError):
            rpc(ws, 1, 'author_submitExtrinsic')
        self.assertIsNone(ws.sent)

    def test_reject_bad_response(self):
        for response in ('{"id":2,"result":1}', '{"id":1,"error":{"code":1}}'):
            with self.assertRaises(RuntimeError):
                rpc(FakeSocket(response), 1, 'system_chain')

    def test_compare(self):
        old = dict(chain='Bittensor', finalized_height=20, runtime_spec=1)
        new = dict(chain='Bittensor', finalized_height=24, runtime_spec=2, health={'isSyncing': False})
        self.assertEqual(compare(old, new), dict(block_delta=4, runtime_changed=True, syncing=False))
        with self.assertRaises(ValueError):
            compare(old, dict(new, chain='Other'))

    def test_report_escapes_chain_and_orders_samples(self):
        base = dict(chain='<chain>', runtime_spec=1, health={'peers': 2, 'isSyncing': False}, elapsed_ms=3)
        page = render([dict(base, timestamp='2026-02', finalized_height=12),
                       dict(base, timestamp='2026-01', finalized_height=10)])
        self.assertIn('&lt;chain&gt;', page)
        self.assertLess(page.index('2026-01'), page.index('2026-02'))
        with self.assertRaises(ValueError):
            render([])

    def test_included_snapshot_replay(self):
        root = Path(__file__).parent
        snapshots = [json.loads((root / f'snapshot-20261217-{suffix}.json').read_text(encoding='utf-8'))
                     for suffix in ('a', 'b', 'c')]
        self.assertEqual(compare(snapshots[0], snapshots[-1])['block_delta'], 4)
        page = render(list(reversed(snapshots)))
        self.assertIn('Latest finalized height<strong>9740621</strong>', page)
        self.assertIn('Observed block change<strong>4</strong>', page)
        self.assertIn('Snapshots<strong>3</strong>', page)
        self.assertEqual(page.count('<tr>') - 1, 3)


if __name__ == '__main__':
    unittest.main()
