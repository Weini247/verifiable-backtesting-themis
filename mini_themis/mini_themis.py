"""Mini-THEMIS: a deliberately small, standalone illustration of the THEMIS evidence discipline.

Everything here is synthetic and uses only the Python standard library. It shows the *ideas*, not the private engine:

  1. exact bookkeeping      every amount is a Fraction; fees are explicit events
  2. hash-chained journal   each event commits to its predecessor, so silent edits are detectable
  3. independent verifier   recomputes cash, positions and equity from the journal alone
  4. one-shot seal          a holdout can be read exactly once, only for a frozen specification
  5. matched placebos       random portfolios that trade like the candidate, under the same costs
  6. frozen verdict         the decision rule is fixed before any sealed number exists

It is not a trading system and makes no claim about any market.
"""
import hashlib
import json
import os
import random
from fractions import Fraction

# ---------------------------------------------------------------------------------------------------------------
# synthetic market


def synthetic_market(seed, n_assets=24, n_days=520):
    """Daily prices in whole cents. Each asset has its own drift and volatility; nothing here is real data."""
    rng = random.Random(f'mini-themis:{seed}')
    prices = {}
    for k in range(n_assets):
        drift, vol, px = rng.uniform(-0.0004, 0.0009), rng.uniform(0.008, 0.025), rng.uniform(20, 300)
        path = []
        for _ in range(n_days):
            px = max(1.0, px * (1 + drift + rng.gauss(0, vol)))
            path.append(Fraction(round(px * 100), 100))
        prices[f'A{k:02d}'] = path
    return prices


# ---------------------------------------------------------------------------------------------------------------
# hash-chained journal


def _canon(obj):
    def enc(x):
        if isinstance(x, Fraction):
            return {'n': x.numerator, 'd': x.denominator}
        raise TypeError(type(x))
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), default=enc)


class Journal:
    def __init__(self):
        self.events, self.head = [], '0' * 64

    def add(self, kind, day, **payload):
        body = {'kind': kind, 'day': day, 'payload': payload, 'prev': self.head}
        self.head = hashlib.sha256(_canon(body).encode()).hexdigest()
        self.events.append(dict(body, hash=self.head))


def chain_ok(events):
    head = '0' * 64
    for e in events:
        body = {k: e[k] for k in ('kind', 'day', 'payload', 'prev')}
        if e['prev'] != head or hashlib.sha256(_canon(body).encode()).hexdigest() != e['hash']:
            return False
        head = e['hash']
    return True


# ---------------------------------------------------------------------------------------------------------------
# exact simulation


def fee(notional, minimum, rate):
    return max(Fraction(minimum), Fraction(rate) * notional)


def simulate(prices, picker, start, end, capital='10000', every=21, minimum='1', rate='0.001'):
    """Rebalance every `every` days into the names chosen by picker(day, held); equal weight, whole shares."""
    j = Journal()
    cash, pos = Fraction(capital), {}
    j.add('START', start, capital=cash)
    for day in range(start, end):
        if (day - start) % every == 0:
            target = picker(day, {a for a, q in pos.items() if q > 0})
            nav = cash + sum(q * prices[a][day] for a, q in pos.items())
            for a in sorted(pos):
                if pos[a] > 0 and a not in target:
                    notional = pos[a] * prices[a][day]
                    f = fee(notional, minimum, rate)
                    cash += notional - f
                    j.add('FILL', day, asset=a, qty=-pos[a], price=prices[a][day], fee=f)
                    pos[a] = 0
            slot = nav * Fraction(98, 100) / max(1, len(target))
            for a in sorted(target):
                want = int(slot / prices[a][day]) - pos.get(a, 0)
                if want > 0:
                    notional = want * prices[a][day]
                    f = fee(notional, minimum, rate)
                    if notional + f <= cash:
                        cash -= notional + f
                        pos[a] = pos.get(a, 0) + want
                        j.add('FILL', day, asset=a, qty=want, price=prices[a][day], fee=f)
        equity = cash + sum(q * prices[a][day] for a, q in pos.items())
        j.add('MARK', day, equity=equity, cash=cash)
    return j


def verify(events, prices, capital):
    """Independent recomputation from the journal alone: chain, cash, positions and every marked equity."""
    if not chain_ok(events):
        return {'status': 'FAIL', 'reason': 'HASH_CHAIN'}
    cash, pos = Fraction(capital), {}
    for e in events:
        p = e['payload']
        if e['kind'] == 'FILL':
            if p['price'] != prices[p['asset']][e['day']]:
                return {'status': 'FAIL', 'reason': 'PRICE_NOT_IN_MARKET'}
            cash -= p['qty'] * p['price'] + p['fee']
            pos[p['asset']] = pos.get(p['asset'], 0) + p['qty']
            if pos[p['asset']] < 0 or cash < 0:
                return {'status': 'FAIL', 'reason': 'SHORT_OR_BORROW'}
        elif e['kind'] == 'MARK':
            equity = cash + sum(q * prices[a][e['day']] for a, q in pos.items())
            if equity != p['equity'] or cash != p['cash']:
                return {'status': 'FAIL', 'reason': 'EQUITY_MISMATCH', 'day': e['day']}
    return {'status': 'PASS', 'final_equity': cash + sum(q * prices[a][events[-1]['day']] for a, q in pos.items())}


# ---------------------------------------------------------------------------------------------------------------
# candidate and matched placebo


def trailing_winners(prices, k, lookback=120, skip=20):
    """A generic, textbook-style trend rule used only as a demonstration candidate."""
    def picker(day, held):
        score = {a: p[day - skip] / p[day - lookback] for a, p in prices.items() if day >= lookback}
        return set(sorted(score, key=lambda a: (-score[a], a))[:k])
    return picker


def matched_placebo(candidate, prices, k, seed):
    """Keeps as many incumbents as the candidate keeps at each rebalance and draws the rest at random,
    so a placebo pays the same trading intensity under the same costs."""
    rng = random.Random(f'placebo:{seed}')
    shadow = {'held': set()}

    def picker(day, held):
        cand_now = candidate(day, shadow['held'])
        kept = len(cand_now & shadow['held'])
        shadow['held'] = cand_now
        keep = set(rng.sample(sorted(held), min(kept, len(held))))
        rest = sorted(a for a in prices if a not in keep)
        return keep | set(rng.sample(rest, k - len(keep)))
    return picker


# ---------------------------------------------------------------------------------------------------------------
# one-shot seal and frozen verdict


def spec_hash(spec):
    return hashlib.sha256(_canon(spec).encode()).hexdigest()


class SealedHoldout:
    """The holdout window can be opened exactly once, and only for the specification frozen beforehand."""

    def __init__(self, marker_dir, frozen_spec_hash):
        self.marker = os.path.join(marker_dir, f'{frozen_spec_hash[:16]}.consumed')
        self.frozen = frozen_spec_hash
        self.open = False

    def consume(self, spec):
        if spec_hash(spec) != self.frozen:
            raise PermissionError('SPEC_CHANGED_AFTER_FREEZE')
        try:
            fd = os.open(self.marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise PermissionError('HOLDOUT_ALREADY_CONSUMED') from None
        os.close(fd)
        self.open = True

    def window(self, start, end):
        if not self.open:
            raise PermissionError('HOLDOUT_SEALED')
        return start, end


def verdict(candidate, placebos, reference, alpha=Fraction(1, 20)):
    """Frozen before the run: SUPPORTED only if the candidate beats the reference AND few placebos match it."""
    p_upper = Fraction(1 + sum(1 for x in placebos if x >= candidate), len(placebos) + 1)
    if candidate > reference and p_upper <= alpha:
        return 'SUPPORTED', p_upper
    return 'NOT_CONFIRMED', p_upper
