"""Retrospective Medicare IPPS payment experiments. See README.md for the estimand."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STATE = "Rndrng_Prvdr_Geo_Cd"
COLS = [STATE, "DRG_Cd", "Tot_Dschrgs", "Avg_Mdcr_Pymt_Amt"]
STATES = "AK AL AR AZ CA CO CT DC DE FL GA HI IA ID IL IN KS KY LA MA MD ME MI MN MO MS MT NC ND NE NH NJ NM NV NY OH OK OR PA RI SC SD TN TX UT VA VT WA WI WV WY".split()
SOURCES = json.loads((HERE / "sources.json").read_text(encoding="utf8"))


FIPS = dict(zip([1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56],
                'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()))


def read_year(src, cache):
    year = src["year"]
    path = cache / f"{year}.csv"
    if not path.is_file():
        with urlopen(src["url"], timeout=120) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != src["sha256"]:
            raise ValueError(f"{year}: CMS file changed. Verify the new vintage first.")
        path.write_bytes(content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != src["sha256"]:
        raise ValueError(f"Unexpected data in {path}")
    df = pd.read_csv(path, usecols=COLS, encoding="latin1")
    df = df[df[STATE].isin(FIPS)].copy()
    df[STATE] = df[STATE].map(FIPS)
    assert not df.duplicated(["DRG_Cd", STATE]).any()
    assert sorted(df[STATE].unique()) == STATES and not df.isna().any().any()
    assert (df.Tot_Dschrgs > 0).all()
    df["amount"] = df.Tot_Dschrgs * df.Avg_Mdcr_Pymt_Amt
    table = df.groupby(["DRG_Cd", STATE])[["Tot_Dschrgs", "amount"]].sum()
    return table, len(df)


def panel(tables):
    """Rows are billing groups, columns are states, last axis is the four training years."""
    groups = sorted(set().union(*(set(t.index.get_level_values(0)) for t in tables)))
    grid = pd.MultiIndex.from_product([groups, STATES])
    a = np.stack([t.reindex(grid, fill_value=0).values for t in tables], axis=1)
    a = a.reshape(len(groups), len(STATES), len(tables), 2)
    return grid, a[:, :, :, 0], a[:, :, :, 1]


def fit(n, y, separate=False):
    """Exact least squares by residualizing both variables on state intercepts and time.
    No ridge penalty, feature selection, shrinkage, test-year data or fitted count model.
    """
    assert n.shape == y.shape and n.shape[-1] == 4
    t = np.arange(4) - 1.5

    def partial(v):
        m = v.mean(axis=2, keepdims=True)
        slope = ((v - m) * t).sum(axis=2, keepdims=True) / (t @ t)
        if not separate:
            slope = slope.mean(axis=1, keepdims=True)
        projected = (m + slope * 2.5)[:, :, 0]
        return projected, v - m - slope * t

    next_n, nr = partial(n)
    next_y, yr = partial(y)
    cross = (nr * yr).sum(axis=(1, 2))
    ss = (nr * nr).sum(axis=(1, 2))
    beta = np.divide(cross, ss, out=np.zeros_like(cross), where=ss > 1e-9)
    return next_y - beta[:, None] * next_n, beta[:, None]


def predict(fitted, counts):
    offset, beta = fitted
    return np.where(counts > 0, offset + beta * counts, 0.0)


def run_year(data, target):
    grid, n, y = panel([data[i] for i in range(target - 4, target)])
    model = fit(n, y)
    current = data[target]
    actual = current.groupby(level=1).amount.sum().reindex(STATES).values
    recorded = current.Tot_Dschrgs.reindex(grid, fill_value=0).values.reshape(n.shape[:2])

    def error(counts):
        residual = predict(model, counts).sum(0) - actual
        assert residual.shape == (51,) and np.isfinite(residual).all()
        return round(float(abs(residual).mean() / 1e6), 6)

    curve = [error((n[:, :, :3].mean(2)*(100-w) + n[:, :, 3]*w)/100)
             for w in range(25, 101)]
    assert curve[0] == error(n.mean(2)) and curve[-1] == error(n[:, :, -1])
    row = dict(year=target, mae=curve, recorded=error(recorded))
    if target == 2022:
        state = STATES.index('NC')
        groups = list(grid.get_level_values(0)[::len(STATES)])
        payments = predict(model, n.mean(2))[:, state] / 1e6
        row['nc'] = {str(g): [n[groups.index(g), state].tolist(), float(payments[groups.index(g)])]
                     for g in (470, 193)}
        row['total'] = float(payments.sum())
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('cache', type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    data = {s['year']: read_year(s, args.cache)[0] for s in SOURCES}
    rows = [run_year(data, t) for t in range(2018, 2025)]
    means = np.mean([r['mae'] for r in rows], axis=0)
    result = dict(rows=rows, average=means.tolist(),
                  diagnostic=float(np.mean([r['recorded'] for r in rows])))
    (HERE / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
