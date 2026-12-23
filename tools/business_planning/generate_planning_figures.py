"""Vector PDF and 300-DPI PNG figures, entirely from exported saved results."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

COLORS={'STEM':'#2563eb','Social Sciences':'#b5632b'}
PERIOD='Forecast: 14 Aug - 10 Sep 2026 | cutoff: 13 Aug 2026'


def generate(root):
    data=root/'data'; out=root/'figures'; out.mkdir(exist_ok=True)
    evidence=root/'evidence'; evidence.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'axes.titleweight':'bold','pdf.fonttype':42,'savefig.facecolor':'white'})
    captions=[]
    def read(name):return pd.read_csv(data/name)
    def save(fig,name,caption,sources):
        fig.suptitle(caption.split('. ')[0],fontsize=13,fontweight='bold',x=.08,ha='left')
        fig.text(.08,.925,PERIOD,fontsize=9,color='#475569')
        fig.text(.08,.02,'Illustrative assumptions | Synthetic demand | Baseline payroll excluded',fontsize=8,color='#475569')
        fig.subplots_adjust(top=.80,bottom=.18,left=.09,right=.97,wspace=.28)
        fig.savefig(out/f'{name}.pdf')
        fig.savefig(out/f'{name}.png',dpi=300)
        plt.close(fig)
        captions.append({'name':name,'caption':caption,'source_data':[f'data/{s}' for s in sources],
            'generation_script':'scripts/generate_planning_figures.py','scenario_configuration':'data/planning_assumptions.json',
            'interpretation':'Saved default; synthetic demand and assumed business inputs. No real-world validity or marketing ROI claim.',
            'paths':[f'figures/{name}.pdf',f'figures/{name}.png']})
    capacity=read('weekly_capacity_plan.csv'); staffing=read('weekly_staffing_plan.csv')
    marketing=read('weekly_marketing_allocation.csv'); cost=read('weekly_cost_summary.csv')
    outcomes=read('retrospective_plan_outcomes.csv'); sensitivity=read('what_if_scenarios.csv')
    labels=['14 Aug','21 Aug','28 Aug','4 Sep']; x=np.arange(4)
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    for ax,(c,color) in zip(axes,COLORS.items()):
        d=capacity[capacity.category==c]
        for i,(key,label,col) in enumerate([('expected_registrations','Expected demand',color),('current_capacity','Baseline capacity','#b8c4d3'),('planned_capacity','Planned capacity','#14243d')]):
            ax.bar(x+(i-1)*.24,d[key],.23,label=label,color=col)
        ax.set(title=c,ylabel='Registrations / week',xticks=x,xticklabels=labels);ax.grid(axis='y',alpha=.15); ax.set_axisbelow(True)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.065),ncol=3,frameon=False,fontsize=8)
    save(fig,'weekly_demand_vs_capacity','Weekly demand versus baseline and planned capacity. Category-specific capacity; weekly staff additions reset to baseline.', ['weekly_capacity_plan.csv'])
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    for ax,(c,color) in zip(axes,COLORS.items()):
        d=staffing[staffing.category==c]
        ax.bar(x-.15,d.baseline_staff,.3,color='#b8c4d3',label='Baseline staff')
        ax.bar(x+.15,d.required_staff,.3,color=color,label='Required staff')
        ax.set(title=c,ylabel='Staff for that week',xticks=x,xticklabels=labels)
        for i,r in enumerate(d.itertuples()): ax.annotate(f'+{r.additional_staff}',(i+.15,r.required_staff),ha='center',xytext=(0,5),textcoords='offset points')
        ax.set_ylim(0,max(d.required_staff.max(),d.baseline_staff.max())*1.25)
    axes[0].legend(fontsize=8)
    save(fig,'weekly_staffing_requirements','Weekly staffing requirements. Labels show temporary additions, not permanent hires.', ['weekly_staffing_plan.csv'])
    fig,ax=plt.subplots(figsize=(10,4.8));bottom=np.zeros(4)
    for c,color in COLORS.items():
        d=marketing[marketing.category==c];values=d.marketing_allocated_vnd.to_numpy()/1e6
        ax.bar(x,values,bottom=bottom,label=c,color=color,width=.55);bottom+=values
    ax.set(xticks=x,xticklabels=labels,ylabel='Marketing allocation (million VND / week)',ylim=(0,2.5));ax.legend(ncol=2,loc='upper left',fontsize=9)
    save(fig,'weekly_marketing_allocation','Weekly capacity-based marketing allocation. Allocation uses baseline spare capacity; integer floor leaves a two-VND total balance.', ['weekly_marketing_allocation.csv'])
    fig,ax=plt.subplots(figsize=(10,4.8))
    a=cost.additional_staffing_cost_vnd.to_numpy()/1e6;b=cost.marketing_reserved_vnd.to_numpy()/1e6
    ax.bar(x,a,label='Additional staffing',color='#14243d',width=.55)
    ax.bar(x,b,bottom=a,label='Reserved marketing',color='#93b8f6',width=.55)
    ax.set(xticks=x,xticklabels=labels,ylabel='Planning budget (million VND / week)');ax.legend(fontsize=9)
    save(fig,'weekly_planning_costs','Weekly additional staffing and reserved marketing budgets. Excludes existing baseline payroll; reserved marketing includes retained balances.', ['weekly_cost_summary.csv'])
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    for ax,(c,color) in zip(axes,COLORS.items()):
        d=outcomes[outcomes.category==c]
        ax.bar(x-.16,d.planned_capacity,.32,color='#b8c4d3',label='Frozen planned capacity')
        ax.bar(x+.16,d.simulated_registrations,.32,color=color,label='Simulated registrations')
        ax.set(title=c,ylabel='Registrations / week',xticks=x,xticklabels=labels)
    axes[0].legend(fontsize=8)
    save(fig,'planned_vs_simulated_outcomes','Frozen plan versus subsequent simulated outcomes. Five of eight category-week cases exceed capacity by a total of 894 registrations; no campaign counterfactual is observed.', ['retrospective_plan_outcomes.csv'])
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11,4.8))
    d=sensitivity[sensitivity.scenario_id.str.startswith('productivity_') | (sensitivity.scenario_id=='saved_default')].sort_values('productivity')
    ax.plot(d.productivity,d.additional_staff,'o-',color='#2563eb');ax.set(xlabel='Registrations / staff-week (assumed)',ylabel='Additional staff-weeks / four weeks')
    bx.plot(d.productivity,d.combined_planning_budget_vnd/1e6,'o-',color='#14243d');bx.set(xlabel='Registrations / staff-week (assumed)',ylabel='Combined budget (million VND / four weeks)')
    save(fig,'staffing_budget_sensitivity','Staffing and budget sensitivity to assumed productivity. Forecasts are fixed; business recommendations alone are recomputed.', ['what_if_scenarios.csv'])
    fig,ax=plt.subplots(figsize=(11,4.8));ax.axis('off')
    config=json.loads((data/'planning_assumptions.json').read_text())
    boxes=[(.02,.65,'Frozen H28 forecasts\n2 categories x 28 days'),(.37,.65,'Sum complete weeks\nPreserve daily precision'),(.72,.65,'Assumed staff,\nproductivity and costs'),(.02,.15,'Staffing and capacity\nCeiling demand / productivity'),(.37,.15,'Marketing allocation\nBaseline spare capacity'),(.72,.15,'Frozen plan review\nSynthetic outcomes only')]
    for left,bottom,label in boxes:
        ax.add_patch(FancyBboxPatch((left,bottom),.25,.24,boxstyle='round,pad=.02',facecolor='#eef4fd',edgecolor='#2563eb'))
        ax.text(left+.125,bottom+.12,label,ha='center',va='center',fontsize=9)
    for start,end in [((.29,.77),(.34,.77)),((.70,.77),(.65,.77)),((.49,.61),(.15,.42)),((.49,.61),(.49,.42)),((.64,.27),(.69,.27))]:
        ax.annotate('',xy=end,xytext=start,arrowprops=dict(arrowstyle='->',color='#14243d',lw=1.5))
    save(fig,'business_planning_workflow','Business planning workflow and evidence boundaries. Outcomes support retrospective comparison and never feed forward-looking recommendations.', ['planning_assumptions.json','weekly_forecast_inputs.csv'])
    (evidence/'figure_manifest.json').write_text(json.dumps(captions,indent=2)+'\n')
    (evidence/'figure_captions.md').write_text('# Report figure captions\n\n'+'\n\n'.join(f"**{i+1}. {r['name']}**\n\n{r['caption']}" for i,r in enumerate(captions))+'\n')
    print(f'{len(captions)} vector PDFs and {len(captions)} PNGs at 300 DPI')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1])
    generate(p.parse_args().output.resolve())
