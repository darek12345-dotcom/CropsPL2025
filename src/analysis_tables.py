"""Recalculate scores and prepare the article tables from the v31 release."""
from pathlib import Path
from inputs import ROOT, OUT, verify
from additions import extend
from revision_analysis import enrich
import numpy as np
import pandas as pd

WIDTH = ['<10', '10-20', '20-30', '30-50', '>=50']


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load():
    verify()
    return {f.stem: pd.read_csv(f) for f in sorted((ROOT / 'v31/data').glob('*.csv'))}


def compute(d):
    c = d['class_counts'].copy()
    check(c.groupby('crop').n_reference.nunique().eq(1).all(), 'Inconsistent reference totals')
    check((c.true_positive <= c[['n_reference', 'n_predicted']].min(axis=1)).all(), 'Bad counts')
    c['precision'] = c.true_positive / c.n_predicted
    c['recall'] = c.true_positive / c.n_reference
    c['F1'] = 2*c.true_positive / (c.n_reference + c.n_predicted)
    main = c.groupby('variant').agg(n=('n_reference','sum'), correct=('true_positive','sum'),
                                    Macro_F1=('F1','mean'))
    main['OA'] = main.correct / main.n
    validation = d['validation'].query("model == 'LR'").set_index('variant')
    ci = d['test_intervals']
    for metric in ['OA', 'Macro_F1']:
        g = ci[(ci.metric == metric) & (ci.width_group == 'all')].set_index('variant').loc[main.index]
        np.testing.assert_allclose(main[metric], g.estimate, rtol=0, atol=1e-12)
        main['validation_'+metric] = validation[metric]
        for bound in ['CI_low','CI_high']:
            main[metric+'_'+bound] = g[bound]
    group = ci[ci.width_group != 'all']
    rates = group.pivot(index='width_group',columns='variant',values='estimate').loc[WIDTH]
    support = group.query("variant == 'M1'").set_index('width_group').loc[WIDTH,['n','n_blocks']]
    for v in rates:
        np.testing.assert_allclose((rates[v]*support.n).sum(),main.loc[v,'correct'],atol=1e-8,rtol=0)
    contrasts = support.join(rates.add_suffix('_OA')).join(d['paired'].set_index('width_group'))
    np.testing.assert_allclose(100*(rates.M3-rates.M1),contrasts.estimate_pp,atol=1e-10,rtol=0)
    guard = d['guard_pooled'].copy()
    guard['excluded_fraction'] = guard.excluded/guard.n
    totals = guard.groupby('split')[['n','excluded']].sum().loc[['train','validation','test']]
    np.testing.assert_array_equal(totals.values, d['flow'][['before_guard','excluded']].values)
    flow = d['flow'].copy()
    flow.loc[len(flow)] = ['Total', *flow.iloc[:,1:].sum().tolist()]
    refit = main[['OA','Macro_F1']].join(d['refit'].set_index('variant'), rsuffix='_clean')
    for m in ['OA','Macro_F1']:
        refit['delta_'+m+'_pp'] = 100*(refit[m+'_clean']-refit[m])
    geom = d['refit_geometry'].merge(d['geometry'][['variant','term','OR']],
            on=['variant','term'],suffixes=('_clean','_original'),validate='one_to_one')
    margins = c.query("variant == 'M1'")[['crop','n_reference']]
    pooled = d['extraction_pooled'].copy()
    pooled['availability'] = pooled.n/pooled.n_total
    pooled['correct_fraction'] = pooled.n_correct/pooled.n_total
    tables = {
        'T1_features':d['features'], 'T2_performance':main.reset_index(),
        'T3_geometry':d['geometry'], 'T4_extraction':d['extraction'],
        'S01_flow':flow, 'S02_strategies':d['strategies'], 'S03_indices':d['indices'],
        'S04_width':contrasts.reset_index(), 'S05_validation':d['validation'],
        'S06_guard_pooled':guard, 'S07_distances':d['distances'],
        'S08a_crop_margin':margins, 'S08b_width_margin':support.reset_index(),
        'S09_scales':d['scales'], 'S10_descriptors':d['descriptors'],
        'S11_refit':refit.reset_index(),'S12_geometry_refit':geom,
        'class_metrics':c,'pooled_extraction':pooled}

    scores = pd.read_csv(ROOT / "grouped/OA.csv")
    cls = pd.read_csv(ROOT / "grouped/class_metrics.csv")
    for row in scores.itertuples():
        g = cls[(cls.groups == row.groups) & (cls.model == row.model)]
        check(len(g) == row.groups and g.reference.sum() == g.predicted.sum() == 6323, "Class totals")
        check(g.hits.sum() == row.hits, "Grouped hits")
        values = [100*g.hits.sum()/6323, (200*g.hits/(g.reference+g.predicted)).mean(), (100*g.hits/g.reference).mean()]
        np.testing.assert_allclose(values, [row.OA,row.Macro_F1,row.balanced_accuracy], atol=1e-6, rtol=0)
    tables["S20_cells"] = pd.read_csv(ROOT / "regional/cells.csv")
    tables["S21_zones"] = pd.read_csv(ROOT / "regional/comparison.csv")
    tables["S22_group_scores"] = scores
    tables["S23_group_recall"] = cls[cls.groups==9].pivot(index="label",columns="model",values="recall").reset_index()
    return enrich(extend(tables, {f.stem: pd.read_csv(f) for f in (ROOT/'updates').glob('*.csv')}))


def export(tables):
    dest = OUT / 'tables'
    dest.mkdir(exist_ok=True,parents=True)
    for name, table in tables.items():
        check(not table.isna().any().any(),name)
        table.to_csv(dest / (name+'.csv'),index=False,float_format='%.14g')
