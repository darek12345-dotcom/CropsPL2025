"""Entry point for the research summaries."""
from base64 import b64encode
from analysis_tables import OUT, load, compute, export
from figures import draw


def report(tables, titles):
    page = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Parcel width and crop classification | Poland 2025</title>
<style>
body{max-width:980px;margin:auto;padding:3vw;font:16px/1.5 system-ui;color:#17334b}
h1{line-height:1.13;font-size:clamp(30px,5vw,50px);margin:.35em 0}
b,summary{color:#106966}img{width:100%;margin:16px 0}
details{border-top:1px solid #d5e0e5;padding:12px 0;overflow:auto}
summary{cursor:pointer;font-weight:bold}table{border-collapse:collapse;font-size:14px;width:100%}
th,td{text-align:right;white-space:nowrap;padding:7px}th{background:#e5f2f0}
tr:nth-child(even){background:#f4f7fa}p{max-width:78ch}a{color:#166779}
@media print{img{break-inside:avoid}}
</style><body><b>POLAND &nbsp; / &nbsp; 2025 &nbsp; / &nbsp; RESEARCH DATA v33.11</b>
<h1>Effective parcel width and crop classification accuracy in Poland with AlphaEarth embeddings and Sentinel-2 time series</h1>
<p>Dariusz Gozdowski · Warsaw University of Life Sciences – SGGW</p>
<p>The same 6,323 held-out records support all five comparisons. Accuracy and
Macro-F1 below were recalculated from class counts. Confidence intervals and
model estimates come from the archived analyses.</p>''']
    main = tables['T2_performance'].set_index('variant')
    summary = main[['correct','OA','Macro_F1']].copy()
    for k in ['OA','Macro_F1']:
        summary[k] = summary[k].map(lambda v: f'{v:.2%}')
    page.append(summary.to_html(border=0))
    gap = (main.loc['M3','OA']-main.loc['M1','OA'])*100
    page.append(f'<p>Full Sentinel-2 (M3) exceeded AlphaEarth (M1) by <b>{gap:.2f} percentage points</b> in test accuracy. The sample was stratified by class.</p>')
    page.append('<p><a href="#tables">Jump to tables</a> · M2 uses 10 m bands, M4 combines M1 and M3, and M5 uses April–September.</p>')
    page.append('<p>The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind. Contains modified Copernicus Sentinel data 2025. Observation filtering used Google Cloud Score+. Crop declarations came from ARiMR, Poland (2025 campaign, acquired around 15 March 2026). See the dataset SOURCES.md for details.</p><p>Figure 1 shows partition counts in place of locations. Figure 2 illustrates a synthetic rectangle. Figure 4 shows fitted curves. Figure 5 and Tables S6 and S16 pool widths. Figure S6 and Table S17 pool cereals. Tables S8, S13 and S14 show margins. Parcel examples (S19, Figs. S7–S8) remain outside this release.</p>')
    r = tables['S16_fallback_pooled'].iloc[0]
    page.append(f'<p>Using E2 where available and E1 elsewhere produced {int(r.gains)} gains and {int(r.losses)} losses versus E1 alone. The conditional accuracy difference was {r.delta_pp:+.2f} pp (95% interval {r.low_pp:.2f} to {r.high_pp:.2f}). The interval includes zero.</p>')
    page.append('<p>Table 5 uses all errors as its denominator. Component rows are nested within subtotals. Figure S6 uses all records in each stratum. Columns ending in _pct or _pct_errors are percentages.</p>')
    page.append('<h2>Which records were evaluated?</h2><p>The joint spatial allocation used 839 blocks from 2025 and 2026. All model evaluation concerns 2025. Restricting the original E1 model to the 5,536 E2-eligible records increased accuracy from 49.94% to 52.94% without refitting.</p>')
    page.append(tables['S16_contrasts'].to_html(index=False,border=0,float_format=lambda x:f'{x:+.2f}'))
    page.append('<h2>Supplementary Table 24 · Nine crop groups</h2><p>Rows are declared groups, columns are predictions. Values are percentages within each declared group, rounded to one decimal. Oats are grouped with spring cereals. Each model covers the same 6,323 records.</p>')
    for v,label in [('M1','AlphaEarth'),('M3','Full Sentinel-2')]:
        table = tables['S24_matrices_pct']
        page.append(f'<h3>{v} · {label}</h3><div style="overflow:auto">'+table[table.model==v].drop(columns='model').to_html(index=False,border=0,float_format=lambda x:f'{x:.1f}')+'</div>')
    for key,title in titles.items():
        encoded = b64encode((OUT/'figures'/(key+'.png')).read_bytes()).decode()
        page.append(f'<img alt="{title}" src="data:image/png;base64,{encoded}">')
    page.append('<h2 id="tables">Tables</h2><p>Select a heading to expand. Rates are fractions, differences labelled pp are percentage points. Values are rounded for display.</p>')
    for name,table in sorted(tables.items(),key=lambda z:(0 if z[0].startswith('T') else 1,z[0])):
        page.append('<details><summary>'+name.replace('_',' ')+'</summary>'+
                    table.to_html(index=False,border=0,float_format=lambda x:f'{x:.6g}')+'</details>')
    page.append('</body></html>')
    (OUT/'report.html').write_text('\n'.join(page),encoding='utf-8')


if __name__ == '__main__':
    inputs = load()
    tables = compute(inputs)
    export(tables)
    report(tables,draw(inputs,tables))
    print('Completed. Open results/report.html')
