"""Replot the regional analysis from the disclosure-limited summaries."""
import pandas as pd, numpy as np, json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Patch
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.ticker import FixedLocator
from inputs import ROOT, OUT
root=ROOT/"regional"
r=pd.read_csv(root/'cells.csv').set_index('cell')
outline=json.loads((root/'outline.json').read_text())['features'][0]['geometry']['coordinates']
ring=max([np.array(poly[0])/1000 for poly in outline],key=len)
ink='#142d40'
plt.rcParams.update({'text.color':ink,'font.size':10,'font.family':'DejaVu Sans','axes.labelcolor':ink,'axes.edgecolor':'#86969a','xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42})
def base(a):
 land=Polygon(ring,facecolor='#e6ecef',edgecolor='none')
 a.add_patch(land)
 a.set(xlim=(155,900),ylim=(100,800),aspect='equal')
 a.set_xticks(np.arange(250,900,100),range(2,9))
 a.set_yticks(np.arange(150,800,100),range(1,8))
 a.tick_params(length=0,pad=3,labelsize=9)
 a.spines[:].set_visible(False)
 return land
def border(a,land):
 for i in range(100,901,100):
  for ln in [a.axhline(i,color='white',lw=1),a.axvline(i,color='white',lw=1)]:ln.set_clip_path(land)
 a.add_patch(Polygon(ring,fc='none',ec=ink,lw=1))
def save(f,name):
 for ext in ['png','pdf']:
  f.savefig(OUT/"figures"/(name+'.'+ext),metadata={'CreationDate':None,'ModDate':None} if ext=='pdf' else None,dpi=330,bbox_inches='tight',pad_inches=.08)
cmap=LinearSegmentedColormap.from_list('oa',['#963e28','#e38d51','#f9dc99','#97d4be','#248c88','#074367'])
norm=Normalize(30,80)
f,axes=plt.subplots(1,2,figsize=(11.6,6))
f.subplots_adjust(left=.025,right=.99,wspace=.065,top=.92,bottom=.18)
for a,v,title in zip(axes,['M1','M3'],['A   AlphaEarth   ·   M1','B   Sentinel-2, full year   ·   M3']):
 land=base(a)
 for key,value in r[v].items():
  i,j=map(int,key.split('_'))
  patch=Rectangle((100*i,100*j),100,100,fc=cmap(norm(value)))
  a.add_patch(patch);patch.set_clip_path(land)
  a.text(100*i+50,100*j+(63 if key=='4_2' else 50),f'{value:.1f}',ha='center',va='center',color='white' if value>65 or value<40 else ink,fontsize=11,fontweight='bold')
 border(a,land)
 a.set_title(title,loc='left',fontweight='bold',fontsize=14,color=ink)
cax=f.add_axes([.09,.092,.48,.032])
bar=f.colorbar(ScalarMappable(norm,cmap),cax=cax,orientation='horizontal',ticks=range(30,81,10))
bar.set_label('Agreement with declarations (%)',labelpad=3)
bar.outline.set_visible(False)
f.legend(handles=[Patch(fc='#e6ecef',ec='#b5c3c9',label='Insufficient support or no test records')],loc='center right',bbox_to_anchor=(.98,.09),frameon=False)
save(f,'Fig_S9_regional_accuracy')
f=plt.figure(figsize=(11.6,5.5))
a=f.add_axes([.025,.14,.395,.78]);land=base(a)
pal=['#af4926','#126b72','#b6c4cd']
for x,y,w,h,col in [(100,100,300,700,pal[1]),(400,500,500,300,pal[1]),(500,100,400,200,pal[0]),(400,300,500,200,pal[2]),(400,100,100,200,pal[2])]:
 p=Rectangle((x,y),w,h,fc=col);a.add_patch(p);p.set_clip_path(land)
border(a,land)
a.set_title('A   Exploratory zones',loc='left',fontsize=13,fontweight='bold',color=ink)
for x,y,k,c in [(635,245,'SE','white'),(446,565,'WN','white'),(610,441,'Other',ink)]:
 a.text(x,y,k,color=c,fontsize=12,weight='bold',ha='center',va='center',bbox=dict(facecolor={'SE':pal[0],'WN':pal[1],'Other':pal[2]}[k],ec='none',pad=2))
b=f.add_axes([.57,.18,.41,.69]);b.axvline(0,color=ink,lw=1,ls='--')
q=pd.read_csv(root/'comparison.csv')
for i,m in enumerate(['OA','balanced','no_soy']):
 for j,v in enumerate(['M1','M3']):
  y=3*i+j
  h=q[(q.zone=='SE-WN')&(q.metric==m)&(q.variant==v)].iloc[0]
  b.hlines(y,h.low,h.high,color=pal[j],lw=2.4)
  b.plot(h.est,y,'os'[j],color=pal[j],ms=7)
  b.text(10,y,f'{h.est:+.2f}',ha='left',va='center',fontsize=10,color=pal[j],weight='bold')
b.set_yticks([.5,3.5,6.5],['All records','Equal weight\nper class','Excluding\nsoybean'])
b.set_xticks([-10,-5,0,5,10])
b.set(xlim=(-13.5,14),ylim=(7.85,-.9),xlabel='SE minus WN (percentage points)')
b.spines[['left','right','top']].set_visible(False)
b.tick_params(axis='y',length=0)
b.grid(axis='x',alpha=.15)
b.set_title('B   Accuracy difference by weighting scheme',loc='left',fontsize=13,fontweight='bold',color=ink,pad=16)
for y in [2,5]:b.axhline(y,color='#dfe6ea',lw=.8)
for j,v in enumerate(['M1 · AlphaEarth','M3 · Sentinel-2']):
 b.plot([],[],'os'[j],label=v,color=pal[j])
b.legend(loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.5,-.13))
save(f,'Fig_S10_zone_contrast')
