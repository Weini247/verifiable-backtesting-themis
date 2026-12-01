import copy
import os
import sys
import tempfile
import unittest
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mini_themis as mt  # noqa: E402


class MiniThemis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prices = mt.synthetic_market(seed=5, n_assets=12, n_days=260)
        cls.cand = staticmethod(mt.trailing_winners(cls.prices, 4))
        cls.journal = mt.simulate(cls.prices, mt.trailing_winners(cls.prices, 4), 130, 260)

    def test_verifier_passes_and_is_exact(self):
        r = mt.verify(self.journal.events, self.prices, '10000')
        self.assertEqual(r['status'], 'PASS')
        self.assertIsInstance(r['final_equity'], Fraction)
        self.assertEqual(r['final_equity'], self.journal.events[-1]['payload']['equity'])

    def test_replay_is_identical(self):
        again = mt.simulate(self.prices, mt.trailing_winners(self.prices, 4), 130, 260)
        self.assertEqual(again.head, self.journal.head)

    def test_tampering_is_detected(self):
        forged = copy.deepcopy(self.journal.events)
        next(e for e in forged if e['kind'] == 'FILL')['payload']['fee'] = Fraction(0)
        self.assertEqual(mt.verify(forged, self.prices, '10000')['reason'], 'HASH_CHAIN')

    def test_rehashed_forgery_fails_recomputation(self):
        forged = copy.deepcopy(self.journal.events)
        next(e for e in forged if e['kind'] == 'FILL')['payload']['fee'] = Fraction(0)
        head = '0' * 64
        for e in forged:  # an attacker recomputes the whole chain
            e['prev'] = head
            body = {k: e[k] for k in ('kind', 'day', 'payload', 'prev')}
            e['hash'] = head = mt.hashlib.sha256(mt._canon(body).encode()).hexdigest()
        self.assertEqual(mt.verify(forged, self.prices, '10000')['reason'], 'EQUITY_MISMATCH')

    def test_seal_is_one_shot_and_spec_bound(self):
        spec = {'k': 4}
        with tempfile.TemporaryDirectory() as d:
            seal = mt.SealedHoldout(d, mt.spec_hash(spec))
            with self.assertRaises(PermissionError):
                seal.window(0, 1)
            with self.assertRaises(PermissionError):
                seal.consume({'k': 5})
            seal.consume(spec)
            self.assertEqual(seal.window(0, 1), (0, 1))
            with self.assertRaises(PermissionError):
                mt.SealedHoldout(d, mt.spec_hash(spec)).consume(spec)

    def test_matched_placebo_keeps_breadth(self):
        placebo = mt.matched_placebo(self.cand, self.prices, 4, seed=1)
        j = mt.simulate(self.prices, placebo, 130, 260)
        self.assertEqual(mt.verify(j.events, self.prices, '10000')['status'], 'PASS')

    def test_frozen_verdict(self):
        self.assertEqual(mt.verdict(Fraction(1), [Fraction(0)] * 39, Fraction(0))[0], 'SUPPORTED')
        self.assertEqual(mt.verdict(Fraction(1), [Fraction(2)] * 2 + [Fraction(0)] * 37, Fraction(0))[0],
                         'NOT_CONFIRMED')
        self.assertEqual(mt.verdict(Fraction(1), [Fraction(0)] * 39, Fraction(2))[0], 'NOT_CONFIRMED')


if __name__ == '__main__':
    unittest.main()
