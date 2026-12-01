"""Mini-THEMIS walkthrough on synthetic data: freeze, rehearse, consume the seal once, verify, decide, tamper."""
import copy
import os
import sys
import tempfile
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mini_themis as mt  # noqa: E402


def pct(x):
    return f'{float(x) * 100:+.1f}%'


def main():
    prices = mt.synthetic_market(seed=11)
    research, sealed = (130, 300), (300, 520)
    spec = {'rule': 'trailing_winners', 'k': 6, 'lookback': 120, 'skip': 20, 'placebos': 39, 'capital': '10000',
            'fees': {'minimum': '1', 'rate': '0.001'}, 'verdict': 'beat reference and p_upper <= 1/20'}
    frozen = mt.spec_hash(spec)
    print('1  specification frozen       ', frozen[:16])

    cand = mt.trailing_winners(prices, spec['k'])
    j = mt.simulate(prices, cand, *research)
    print('2  rehearsal on research data  verifier', mt.verify(j.events, prices, spec['capital'])['status'])

    with tempfile.TemporaryDirectory() as custody:
        seal = mt.SealedHoldout(custody, frozen)
        try:
            seal.window(*sealed)
        except PermissionError as e:
            print('3  holdout before consumption ', e)
        seal.consume(spec)
        start, end = seal.window(*sealed)
        print('4  seal consumed once          window', start, '->', end)

        runs = {'candidate': mt.simulate(prices, cand, start, end)}
        for s in range(spec['placebos']):
            runs[f'placebo_{s}'] = mt.simulate(prices, mt.matched_placebo(cand, prices, spec['k'], s), start, end)
        everyone = sorted(prices)
        runs['reference'] = mt.simulate(prices, lambda d, h: set(everyone), start, end, every=10 ** 9)
        checks = {k: mt.verify(r.events, prices, spec['capital']) for k, r in runs.items()}
        assert all(c['status'] == 'PASS' for c in checks.values())
        ret = {k: c['final_equity'] / Fraction(spec['capital']) - 1 for k, c in checks.items()}
        state, p = mt.verdict(ret['candidate'], [ret[f'placebo_{s}'] for s in range(spec['placebos'])],
                              ret['reference'])
        print(f'5  {len(runs)} runs, all independently verified')
        print('6  candidate', pct(ret['candidate']), ' reference', pct(ret['reference']),
              f' p_upper {p}  ->  {state}')

        try:
            seal2 = mt.SealedHoldout(custody, frozen)
            seal2.consume(spec)
        except PermissionError as e:
            print('7  second attempt              ', e)
        try:
            mt.SealedHoldout(custody, mt.spec_hash(dict(spec, k=4))).consume(spec)
        except PermissionError as e:
            print('8  changed spec                ', e)

    forged = copy.deepcopy(runs['candidate'].events)
    fill = next(e for e in forged if e['kind'] == 'FILL')
    fill['payload']['fee'] = Fraction(0)
    print('9  one fee silently set to 0   verifier', mt.verify(forged, prices, spec['capital'])['reason'])
    print('\nSynthetic data only. The verdict illustrates the mechanism, not any market or strategy.')


if __name__ == '__main__':
    main()
