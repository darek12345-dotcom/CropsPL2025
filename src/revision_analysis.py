"""Checks for the v33.8 aggregate extension."""
from inputs import ROOT
import pandas as pd
import numpy as np


def enrich(tables):
    folder = ROOT / 'revision'
    grid = pd.read_csv(folder/'allocation.csv')
    assert grid.valid_records.iloc[:2].sum() == grid.valid_records.iloc[2]
    assert grid.valid_records.iloc[0] == tables['S01_flow'].iloc[-1].before_guard
    tables['S01_allocation'] = grid
    a = pd.read_csv(folder/'eligibility.csv')
    a['OA_pct'] = 100*a.hits/a.n
    tables['S16_eligibility'] = a
    original = a[a.training=='original']
    n, hits = original.n.sum(), original.hits.sum()
    base = 100*hits/n
    eligible = original.loc[original.evaluated=='E2 eligible','OA_pct'].item()
    paired = a[a.training=='common'].set_index('method')
    e2 = paired.loc['E2','OA_pct']
    f = tables['S16_fallback_pooled'].query("width_group=='all'").iloc[0]
    assert f.n==n and hits==f.E1_correct and paired.loc['E2','hits']+original.hits.iloc[1]==f.combined_correct
    diff = pd.DataFrame([
        ('E2 minus E1, own samples', e2-base),
        ('E1 restricted minus E1 full, same fit', eligible-base),
        ('E2 minus original E1, eligible records',e2-eligible),
        ('E2 minus E1, common training and test',e2-paired.loc['E1','OA_pct']),
        ('Fallback minus original E1',100*(f.combined_correct-hits)/n)
    ],columns=['contrast','difference_pp'])
    np.testing.assert_array_equal(diff.difference_pp.round(2),[3.58,3.00,.58,.54,.51])
    tables['S16_contrasts'] = diff
    a = pd.read_csv(folder/'S24_percent.csv')
    names = list(a.columns[3:])
    assert a.shape==(18,12) and len(set(names))==9
    for v in ['M1','M3']:
        b = a[a.model==v].set_index('declared').loc[names]
        assert b.n.sum()==6323
        matrix = b[names].values
        assert np.all((matrix>=0)&(matrix<=100))
        np.testing.assert_allclose(matrix.sum(axis=1),100,atol=.45)
        recall = tables['S23_group_recall'].set_index('label').loc[names,v]
        np.testing.assert_allclose(matrix.diagonal(),recall,atol=.050001)
    tables['S24_matrices_pct'] = a.sort_index(key=lambda i: (i%9)*2+i//9)
    return tables
