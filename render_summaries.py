"""Generate static summary graphics from the verified SQL results (requires matplotlib)."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
ROOT=Path(__file__).resolve().parent
r=json.loads((ROOT/'query_results.json').read_text())
ink='#142c3d';teal='#177e83';gold='#c1843b';muted='#607687';bg='#f4f7fa'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'text.color':ink,'font.size':11})
def panel(ax,title):
    ax.set_facecolor('white');ax.set_title(title,loc='left',fontsize=13,fontweight='bold',pad=14)
    ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
def title(fig,t,sub):
    fig.patch.set_facecolor(bg);fig.text(.06,.942,t,fontsize=25,fontweight='bold',color=ink);fig.text(.06,.901,sub,fontsize=11,color=muted)
def kpis(fig,items):
    for i,(label,value) in enumerate(items):
        x=.06+i*.235;fig.text(x,.837,label.upper(),fontsize=10,color=muted);fig.text(x,.787,value,fontsize=24,fontweight='bold',color=teal)
s=r['sales'];year=s['01_yearly_performance'][1]
m=[q for q in s['02_monthly_target_and_yoy'] if q['month'].startswith('2025')]
months=sorted(set(q['month'] for q in m))
revenue=[sum(q['revenue'] for q in m if q['month']==month)/1e5 for month in months];target=[sum(q['target'] for q in m if q['month']==month)/1e5 for month in months]
fig,axes=plt.subplots(1,2,figsize=(13.5,6.5),gridspec_kw={'width_ratios':[1.45,1]});fig.subplots_adjust(left=.075,right=.96,bottom=.13,top=.64,wspace=.58)
title(fig,'Commercial performance','2025 • Synthetic sales and order fulfillment analysis')
kpis(fig,[('Delivered revenue',f"₹{year['revenue']/1e7:.2f} Cr"),('Target achievement',f"{100*sum(revenue)/sum(target):.1f}%"),('Gross margin',f"{year['margin_pct']:.1f}%"),('On-time delivery',f"{year['on_time_pct']:.1f}%")])
x=list(range(12));panel(axes[0],'Monthly revenue vs target')
a=axes[0].bar([i-.18 for i in x],revenue,.34,color=teal,label='Delivered revenue');b=axes[0].bar([i+.18 for i in x],target,.34,color=gold,label='Target')
axes[0].set_xticks(x,['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']);axes[0].set_ylabel('₹ lakh')
axes[0].legend([a,b],['Delivered revenue','Target'],frameon=False,loc='lower left',bbox_to_anchor=(0,1.015),ncol=2,fontsize=10)
cat={}
for q in s['03_category_rank_by_region_2025']:cat[q['category']]=cat.get(q['category'],0)+q['revenue']/1e5
keys=sorted(cat,key=cat.get);panel(axes[1],'Revenue by product category')
axes[1].barh(keys,[cat[k] for k in keys],color=teal,height=.5);axes[1].grid(axis='y',visible=False);axes[1].grid(axis='x',alpha=.15);axes[1].set_xlabel('₹ lakh')
for i,k in enumerate(keys):axes[1].text(cat[k]+.5,i,f'{cat[k]:.1f}',va='center',fontsize=10,color=ink)
axes[1].set_xlim(0,max(cat.values())*1.18)
fig.text(.06,.04,'Illustrative SQL results • no real employer data • static result summary, not Power BI output',fontsize=10,color=muted)
# Position legend below its chart title without obscuring the bars
axes[0].get_legend().remove()
axes[0].set_title('Monthly revenue vs target',loc='left',fontsize=13,fontweight='bold',pad=39)
axes[0].legend([a,b],['Delivered revenue','Target'],frameon=False,loc='lower left',bbox_to_anchor=(0,1.005),ncol=2,fontsize=10)
fig.savefig(ROOT/'commercial_summary.png',dpi=150,facecolor=bg);plt.close(fig)
e=r['education'];d=e['01_funnel_by_year'][1];ch=e['02_channel_effectiveness_2025']
fig,axes=plt.subplots(1,2,figsize=(13,6.5),gridspec_kw={'width_ratios':[1.25,1]});fig.subplots_adjust(left=.12,right=.95,bottom=.13,top=.68,wspace=.43)
title(fig,'Admissions & fee collection','2025 • Synthetic education lead cohort analysis')
kpis(fig,[('Leads',f"{d['leads']:,}"),('Admissions',f"{d['admitted']:,}"),('Conversion',f"{d['conversion_pct']:.1f}%"),('Collected',f"₹{d['collected']/1e7:.2f} Cr")])
labels=['Leads','Contacted','Counselled','Admitted'];values=[d['leads'],d['contacted'],d['counselled'],d['admitted']]
panel(axes[0],'Lead-to-admission funnel');axes[0].barh(labels[::-1],values[::-1],color=[gold,teal,teal,teal],height=.56);axes[0].set_xlim(0,max(values)*1.18);axes[0].grid(axis='y',visible=False);axes[0].grid(axis='x',alpha=.15)
for i,v in enumerate(values[::-1]):axes[0].text(v+60,i,f'{v:,}',va='center',fontsize=11)
ch=sorted(ch,key=lambda x:x['conversion_pct']);panel(axes[1],'Conversion by lead channel');axes[1].barh([q['channel'] for q in ch],[q['conversion_pct'] for q in ch],color=teal,height=.5);axes[1].set_xlim(0,45);axes[1].grid(axis='y',visible=False);axes[1].grid(axis='x',alpha=.15);axes[1].xaxis.set_major_formatter(FuncFormatter(lambda x,p:f'{x:.0f}%'))
for i,q in enumerate(ch):axes[1].text(q['conversion_pct']+.7,i,f"{q['conversion_pct']:.1f}%",va='center',fontsize=10)
fig.text(.06,.04,'Illustrative SQL results • no real student or employer data • cohort snapshot, not cash-flow report',fontsize=10,color=muted)
fig.savefig(ROOT/'admissions_summary.png',dpi=150,facecolor=bg);plt.close(fig)
