"""Generate aggregate plots in PNG and vector PDF."""
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter
import numpy as np
from analysis_tables import WIDTH, OUT

COLORS = ['#156f72','#bd531e','#3455a3','#87396e','#867213']
LABELS = ['M1 · AEF','M2 · S2 10 m','M3 · S2 full','M4 · Fusion','M5 · Seasonal']
INK = '#17334b'


def panel(title, subtitle, count=1, height=5.1):
    f = Figure(figsize=(10,height),layout='constrained')
    f.suptitle(title,fontsize=17,fontweight='bold',color=INK)
    axes = f.subplots(1,count,squeeze=False)[0]
    for ax in axes:
        ax.spines[['right','top','left']].set_visible(False)
        ax.tick_params(length=0,pad=7,labelcolor=INK)
        ax.set_axisbelow(True)
        ax.grid(axis='y',color='#dfe6ea',linewidth=.75)
    f.supxlabel(subtitle,fontsize=10,color=INK)
    return f,axes


def percent(ax, axis='y'):
    getattr(ax,axis+'axis').set_major_formatter(PercentFormatter(1,decimals=0))


def draw(d,t):
    dest = OUT/'figures'
    dest.mkdir(exist_ok=True,parents=True)
    titles = {}

    def emit(key, f):
        titles[key] = f._suptitle.get_text()
        f.savefig(dest/(key+'.png'),dpi=180)
        f.savefig(dest/(key+'.pdf'),metadata={'CreationDate':None,'ModDate':None})

    f,(a,) = panel('Sample retention by partition','Fig. 1 alternative  •  Location data withheld. Counts refer to sample records.')
    flow = d['flow'].set_index('partition')
    for i,(k,label) in enumerate(zip(['before_guard','retained','common'],['Before guard','Retained','Common E1/E3'])):
        bars = a.bar(np.arange(3)+.26*(i-1),flow[k],.245,color=COLORS[i],label=label)
        a.bar_label(bars,fmt=lambda v:f'{v:,.0f}',padding=3,fontsize=9)
    a.set_xticks(range(3),flow.index)
    a.set_ylim(0,27500)
    a.legend(frameon=False)
    emit('Fig01_counts',f)

    f,axes = panel('Which pixels contribute to the embedding?',
                   'Fig. 2 schematic  •  Synthetic rectangle on a 10 m grid. All pixels are valid.',3,4.6)
    # A rectangle with one fully covered cell. Coordinates in units of 10 m.
    for i,a in enumerate(axes):
        x,y,w,h = .35,.45,2.4,2.25
        buffer = 1/np.sqrt(2)
        for u in range(3):
            for v in range(3):
                frac = (min(u+1,x+w)-max(u,x))*(min(v+1,y+h)-max(v,y))
                inside = x+buffer<u+.5<x+w-buffer and y+buffer<v+.5<y+h-buffer
                weight = [frac,float(inside),float(frac==1)][i]
                a.add_patch(Rectangle((u,v),1,1,fc=COLORS[i],alpha=weight*.82))
                a.add_patch(Rectangle((u,v),1,1,fill=False,ec='#aab9bf'))
                if i==1:
                    a.plot(u+.5,v+.5,'o',color=INK,ms=5)
                if i==0:
                    a.text([.67,1.5,2.38][u],[.72,1.5,2.35][v],f'{frac:.0%}',ha='center',va='center',
                           color='white' if frac>.65 else INK)
        if i==1:
            a.add_patch(Rectangle((x+buffer,y+buffer),w-2*buffer,h-2*buffer,
                                  ec=INK,ls='--',fill=False,lw=2))
        a.add_patch(Rectangle((x,y),w,h,ec=INK,lw=2.3,fill=False))
        a.set(xlim=(-.05,3.05),ylim=(-.05,3.05),aspect='equal')
        a.axis('off')
        a.set_title(['E1   Overlap weights','E2   Interior centres','E3   Largest overlap'][i],color=INK)
    emit('Fig02_schematic',f)

    ci = d['test_intervals']
    f,(a,) = panel('Test accuracy by effective width','Fig. 3  •  Effective width (m) and sample size. Bars show nominal 95% block bootstrap intervals.')
    for i,v in enumerate(sorted(ci.variant.unique())):
        g = ci[(ci.variant==v)&(ci.width_group!='all')].set_index('width_group').loc[WIDTH]
        a.errorbar(np.arange(5)+.12*(i-2),g.estimate,
                   yerr=[g.estimate-g.CI_low,g.CI_high-g.estimate],fmt='osD^v'[i],
                   color=COLORS[i],label=LABELS[i],capsize=3)
    a.set_xticks(range(5),[f'{k}\nn = {n:,}' for k,n in zip(['<10','10–<20','20–<30','30–<50','≥50'],g.n)])
    a.set_ylim(.1,1)
    a.legend(ncol=5,fontsize=9,frameon=False,loc='upper center')
    percent(a)
    emit('Fig03_width',f)

    f = Figure(figsize=(10,7.3),layout='constrained')
    f.suptitle('Extraction coverage and the E2 / E1 fallback',color=INK,fontsize=17,fontweight='bold')
    axs = f.subplot_mosaic('AB;CC')
    for a in axs.values():
        a.spines[['top','right']].set_visible(False)
        a.set_axisbelow(True)
        a.grid(axis='y',color='#dfe6ea')
    for a,col,label in zip([axs['A'],axs['B']],['availability','correct_fraction'],
                            ['A   Prediction available','B   Correct among all retained']):
        for i,(method,g) in enumerate(t['pooled_extraction'].groupby('method')):
            g = g.set_index('width_group').loc[['<20','>=20']]
            bars = a.bar(np.arange(2)+.25*(i-1),g[col],.23,label=method,color=COLORS[i])
            a.bar_label(bars,fmt=lambda v:f'{v:.1%}',fontsize=9,padding=3)
        a.set_xticks([0,1],['<20 m','≥20 m'])
        a.set_ylim(0,1.24)
        a.set_yticks(np.arange(0,1.01,.2))
        a.set_title(label)
        a.legend(ncol=3,loc='upper center',frameon=False)
        percent(a)
    a = axs['C']
    h = t['S16_fallback_pooled']
    a.axvline(0,color=INK,ls='--',lw=1)
    for i,r in h.iterrows():
        a.hlines(i,r.low_pp,r.high_pp,color=COLORS[i],lw=2)
        a.plot(r.delta_pp,i,'o',color=COLORS[i])
        a.text(r.delta_pp,i-.12,f'{r.delta_pp:+.2f} pp',ha='center',va='bottom')
    a.set_yticks(range(3),['All','<20 m','≥20 m'])
    a.set_ylim(2.5,-.6)
    a.set_title('C   Change in conditional accuracy relative to E1 (percentage points)')
    f.supxlabel('Fig. 5  •  Pooled width bands. Panel C uses paired block bootstrap intervals (95%).',fontsize=10)
    emit('Fig05_fallback',f)

    f,axes = panel('Validation and spatial test performance','Fig. S1  •  Open circles show validation. Filled circles show test estimates with nominal 95% intervals.',2)
    for a,k in zip(axes,['OA','Macro_F1']):
        for i,r in t['T2_performance'].iterrows():
            a.hlines(i,r[k+'_CI_low'],r[k+'_CI_high'],color=COLORS[i],lw=2)
            a.plot(r[k],i,'o',color=COLORS[i])
            a.plot(r['validation_'+k],i-.15,'o',mfc='white',mec=COLORS[i],mew=1.6)
        a.set_yticks(range(5),LABELS)
        a.invert_yaxis()
        a.set_title(k.replace('_','-'))
        percent(a,'x')
    emit('FigS01_validation',f)

    for matched in [False,True]:
        if matched:
            key,title,note = 'FigS05_matched','Accuracy difference within 301 matched pairs','Fig. S5  •  Wider minus narrower (percentage points), nominal 95% block bootstrap intervals.'
            groups = [(d['matched'],'delta_pp','CI_low_pp','CI_high_pp','Wider minus narrower')]
        else:
            key,title,note = 'FigS02_geometry','Geometry and odds of a correct prediction','Fig. S2  •  Odds ratio per doubling with nominal 95% intervals, adjusted for crop and region.'
            groups = [(g,'OR','CI_low','CI_high',term[4:].title()) for term,g in d['geometry'].groupby('term')]
        f,(a,) = panel(title,note)
        a.axvline(0 if matched else 1,ls='--',color='#647785')
        for i,(g,k,l,h,label) in enumerate(groups):
            g = g.sort_values('variant')
            y = np.arange(5)+(i-.5)*.24 if not matched else np.arange(5)
            a.errorbar(g[k],y,xerr=[g[k]-g[l],g[h]-g[k]],fmt='os'[i],capsize=4,
                       color=COLORS[i],label=label)
        a.set_yticks(range(5),LABELS)
        a.invert_yaxis()
        if not matched:
            a.legend(frameon=False,loc='lower right')
        emit(key,f)

    f,(a,) = panel('Validation accuracy by training size','Fig. S3  •  Training records on a log scale. Bands show ±1 SD over five fits. Full data use a single fit.')
    for i,(v,g) in enumerate(d['learning'].groupby('variant')):
        a.plot(g.n_train,g.OA_mean,'o-',color=COLORS[i],label=LABELS[i],ms=4)
        a.fill_between(g.n_train,g.OA_mean-g.OA_sd,g.OA_mean+g.OA_sd,color=COLORS[i],alpha=.14)
    a.set_xscale('log')
    a.set_xticks([200,500,1000,2000,5000,10000,21620],['200','500','1,000','2,000','5,000','10,000','21,620'])
    a.legend(frameon=False)
    percent(a)
    emit('FigS03_learning',f)

    f,(a,) = panel('Class-specific test F1','Fig. S4  •  Classes ordered by full Sentinel-2 F1. Lines connect estimates for the same class.',height=8)
    g = t['class_metrics'].pivot(index='crop',columns='variant',values='F1').sort_values('M3')
    a.hlines(range(len(g)),g.M1,g.M3,color='#849ba4',lw=2)
    for i in [0,2]:
        a.plot(g.iloc[:,i],range(len(g)),'os'[i//2],color=COLORS[i],label=LABELS[i])
    a.set_yticks(range(len(g)),g.index)
    a.legend(frameon=False,loc='lower right')
    a.set_xlim(0,1)
    percent(a,'x')
    emit('FigS04_classes',f)

    f,axes = panel('Adjusted probability of correct classification','Fig. 4  •  Effective width (m) within supported ranges. Shading shows nominal pointwise 95% intervals.',3)
    for a,(level,g) in zip(axes,d['curves'].groupby('area_quantile')):
        for v,h in g.groupby('variant'):
            color = COLORS[int(v[1])-1]
            a.plot(h.width_grid_m,h.prob,color=color,label=v)
            a.fill_between(h.width_grid_m,h.CI_low,h.CI_high,color=color,alpha=.12)
        a.set_title(f'Area Q{level*100:.0f}  ·  {g.area_grid_ha.iloc[0]:.3f} ha')
        a.set_ylim(0,1)
        percent(a)
        a.legend(frameon=False,ncol=3,fontsize=9,loc='lower center')
    emit('Fig04_curves',f)
    f,axes = panel('Where do the classification errors occur?',
                   'Fig. S6  •  Shares of all records in each stratum. Panel B pools declared cereal classes.',2,6)
    for i,(name,labels,keys,legend) in enumerate([
        ('S18_errors',WIDTH,['within','across'],['Within group','Across groups']),
        ('S17_cereals_pooled',['Winter','Spring','Oats and maize'],
         ['form','same_season','other_season','oats_maize','out_cereal'],
         ['Form only','Same form','Other form','Oats or maize','Outside cereals'])]):
        a = axes[i]
        g = t[name].set_index(['width_group' if i==0 else 'declared','model'])
        levels = [(k,v) for k in labels for v in ['M1','M3']]
        g = g.loc[levels]
        y = np.arange(len(g))+np.arange(len(g))//2*.45
        left = np.zeros(len(g))
        for j,k in enumerate(keys):
            values = (g[k]/g.n).to_numpy()
            a.barh(y,values,left=left,color=COLORS[j],height=.8,label=legend[j])
            left += values
        a.set_yticks(y,[k.replace('>=','≥')+'   '+v for k,v in levels],fontsize=9)
        a.invert_yaxis()
        a.set_xlim(0,1)
        a.set_title(['A   Effective width (m)','B   Declared cereals'][i])
        percent(a,'x')
        a.legend(loc='upper center',bbox_to_anchor=(.5,-.08),ncol=2,fontsize=9,frameon=False)
    emit('FigS06_errors',f)
    import runpy
    from pathlib import Path
    regional = dest
    runpy.run_path(str(Path(__file__).with_name("regional.py")))
    for stem, key, label in [("Fig_S9_regional_accuracy","FigS09_regional","Regional agreement"),
                             ("Fig_S10_zone_contrast","FigS10_zones","Zone contrasts")]:
        for ext in [".png",".pdf"]:
            (regional/(stem+ext)).replace(dest/(key+ext))
        titles[key] = label
    return dict(sorted(titles.items()))
