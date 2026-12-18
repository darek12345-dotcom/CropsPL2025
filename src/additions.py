"""Aggregate extensions for the December manuscript. No parcel input required."""
import numpy as np
import pandas as pd


def extend(t, u):
    t['T1_features'] = t['T1_features'].copy()
    t['T1_features'].loc[0,'predictors'] = 'E1 annual embedding, January–December'
    f = u['fallback'].copy()
    f['delta_pp'] = 100*(f.gains-f.losses)/f.n
    np.testing.assert_array_equal(f.combined_correct-f.E1_correct, f.gains-f.losses)
    np.testing.assert_array_equal(f.iloc[0,1:7].values, f.iloc[1:,1:7].sum().values)
    a = f.iloc[0]
    c = u['fallback_classes']
    assert c.true_positive.sum()==a.combined_correct and c.n_predicted.sum()==c.n_reference.sum()==a.n
    macro = (2*c.true_positive/(c.n_reference+c.n_predicted)).mean()
    total = int(t['T4_extraction'].n_total.iloc[0])
    entry = dict(protocol='fallback',method='E2/E1',n_train='18702 / 21620',n=a.n,n_total=total,
                 coverage=a.n/total,OA=a.combined_correct/a.n,Macro_F1=macro,
                 correct_over_all=a.combined_correct/total)
    g = t['T4_extraction']
    t['T4_extraction'] = pd.concat([g.iloc[:3],pd.DataFrame([entry]),g.iloc[3:]],ignore_index=True)
    t['S16_fallback_pooled'] = f
    err = u['error_types'].copy()
    err.insert(1,'level',['subtotal']+['component']*4+['subtotal','subtotal']+['component']*3+['total'])
    w = u['width_errors'].copy()
    cereal = u['cereals'].copy()
    metrics = t['class_metrics']
    for v in ['M1','M3']:
        r = err[v]
        assert sum(r[1:5])==r[0] and sum(r[7:10])==r[6] and r[0]+r[5]+r[6]==r[10]
        err[v+'_pct_errors'] = 100*r/r.iloc[-1]
        s = w[w.model==v]
        assert s.across.sum()==r[6] and s.within.sum()==r[0]+r[5]
        assert r[10]==a.n-metrics[metrics.variant==v].true_positive.sum()
        q = cereal[cereal.model==v]
        np.testing.assert_array_equal(q.n, q.iloc[:,3:].sum(axis=1))
        assert q.n.sum()==2762 and q.out_cereal.sum()==r[7]
        np.testing.assert_array_equal(q.iloc[:,4:8].sum().values,r.iloc[1:5].values)
        t['S'+('13' if v=='M1' else '14')+'_margins'] = metrics[metrics.variant==v].iloc[:,:5]
    t['T5_errors'] = err
    t['S17_cereals_pooled'] = cereal
    wide = metrics[metrics.variant.isin(['M1','M3'])].pivot(index='crop',columns='variant',
            values=['precision','recall','F1'])*100
    wide.columns = [v+'_'+m+'_pct' for m,v in wide.columns]
    wide['delta_F1_pp'] = wide.M3_F1_pct-wide.M1_F1_pct
    ref = metrics[metrics.variant=='M1'].set_index('crop').n_reference
    t['S15_classes'] = u['classes'].join(ref,on='crop').join(wide,on='crop')
    w['across_pct'] = 100*w.across/w.n
    t['S18_errors'] = w
    x = u['contrasts'].copy()
    np.testing.assert_array_equal(x.net_count,x.M3_only-x.M1_only)
    np.testing.assert_allclose(x.delta_pp,100*x.net_count/a.n,rtol=0,atol=1e-7)
    t['error_contrasts'] = x
    return t
