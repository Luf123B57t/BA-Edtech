"""Export planning evidence without training, scoring or changing research files."""
import argparse
from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
import sys

PIN = '04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133'


def export(repo, output):
    sys.path.insert(0, str(repo))
    from frontend import planning_model as pm
    manifest_path = repo/'release-manifest.json'
    if sha256(manifest_path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Release manifest pin mismatch')
    manifest=json.loads(manifest_path.read_text())
    archive_pin=next(r['sha256'] for r in manifest['files'] if r['path']=='data/responses.zip')
    if sha256((repo/'data/responses.zip').read_bytes()).hexdigest()!=archive_pin:
        raise ValueError('Forecast archive integrity mismatch')
    weekly,daily,actuals,metadata=pm.load_inputs(repo,manifest['data_version'])
    rows=pm.calculate(weekly)
    data=output/'data'; data.mkdir(parents=True,exist_ok=True)
    def write(name,records): (data/name).write_bytes(pm.csv_bytes(records))
    def dump(name,value): (data/name).write_text(json.dumps(value,default=str,indent=2)+'\n')
    dump('planning_assumptions.json',{**metadata,'classification':'ILLUSTRATIVE_ASSUMED_BUSINESS_SCENARIO',
        'assumptions':asdict(pm.DEFAULT),'cost_units':'VND per additional staff-week; baseline payroll excluded',
        'staffing_units':'temporary staff-weeks; category-specific; each week restarts from baseline',
        'marketing_method':'floor(shared budget * baseline spare / total baseline spare); zero spare retains full budget',
        'source_license':'OULAD CC BY 4.0; see sources/NOTICE.md',
        'limitations':['Synthetic demand; assumed costs and productivity','No validated marketing ROI or causal response',
                       'Custom scenarios change planning only','Retrospective uses frozen default; no actuals in forward logic']})
    provenance=dict(forecast_cutoff=pm.AS_OF,planning_version=pm.VERSION,forecast_source=pm.SOURCE)
    write('weekly_forecast_inputs.csv',[{**r,**provenance} for r in weekly])
    write('daily_forecast_inputs.csv',daily)
    write('weekly_staffing_plan.csv',[{k:r[k] for k in ['week_start','week_end','category','expected_registrations','required_staff','baseline_staff','additional_staff','additional_staffing_cost_vnd']}|provenance for r in rows])
    write('weekly_capacity_plan.csv',[{k:r[k] for k in ['week_start','week_end','category','expected_registrations','current_capacity','forecast_shortage','baseline_spare_capacity','additional_capacity','planned_capacity']}|provenance for r in rows])
    write('weekly_marketing_allocation.csv',[{k:r[k] for k in ['week_start','week_end','category','baseline_spare_capacity','marketing_allocated_vnd','marketing_share_pct','weekly_shared_budget_vnd','weekly_retained_vnd']}|provenance for r in rows])
    cost=[]
    for week in sorted({r['week_start'] for r in rows}):
        totals=pm.summary(pm.select(rows,week=week))
        cost.append(dict(week_start=week,**totals,**provenance))
    write('weekly_cost_summary.csv',cost)
    outcomes=pm.compare_outcomes(rows,actuals)
    write('retrospective_plan_outcomes.csv',[{**r,'plan':'FROZEN_DEFAULT','outcomes':'SYNTHETIC',
        'source':'assignment/reports/onboarding-recommendations.json:retrospective_capacity',**provenance} for r in outcomes])
    totals=pm.summary(rows)
    dump('planning_summary.json',{**provenance,**totals,'retrospective_cases':len(outcomes),
        'retrospective_shortage_cases':sum(r['remaining_shortage']>0 for r in outcomes),
        'retrospective_total_shortage':sum(r['remaining_shortage'] for r in outcomes),
        'precision_note':'Daily decimal sums differ from original binary weekly sums by less than 1e-9 registrations; integer decisions match.'})
    scenarios=[('saved_default',pm.DEFAULT)]
    scenarios += [(f'productivity_{q}',replace(pm.DEFAULT,productivity=q)) for q in [20,30,50,60,80]]
    scenarios += [(f'cost_{cost}',replace(pm.DEFAULT,staff_cost_vnd=cost)) for cost in [5_000_000,20_000_000]]
    scenarios += [(f'budget_{b}',replace(pm.DEFAULT,weekly_budget_vnd=b)) for b in [0,1_000_000,4_000_000]]
    scenarios += [('baseline_18_9',replace(pm.DEFAULT,stem_staff=18,social_staff=9))]
    write('what_if_scenarios.csv',[dict(scenario_id=name,**asdict(a),**pm.summary(pm.calculate(weekly,a)),**provenance) for name,a in scenarios])
    print(json.dumps(totals,default=str))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]/'sources')
    parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args(); export(args.repo.resolve(),args.output.resolve())
