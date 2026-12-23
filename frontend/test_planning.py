"""Business arithmetic and UI integration; never fit models or use future targets."""
import csv
from dataclasses import asdict, replace
from decimal import Decimal
import io
from copy import deepcopy

import pytest

from frontend import planning, planning_model as pm
from frontend.test_regressions import ROOT, render, BrokenClient, config
from frontend import artifacts


@pytest.fixture
def inputs():
    report = artifacts.document(ROOT, "planning")
    return pm.load_inputs(ROOT, report["forecast_data_version"])


def test_default_reproduces_original_report_and_reference_values(inputs):
    weekly, _, actuals, _ = inputs
    rows = pm.calculate(weekly)
    totals = pm.summary(rows)
    assert (totals["additional_staff"], totals["additional_capacity"], totals["additional_staffing_cost_vnd"]) == (3, 120, 30_000_000)
    assert (totals["marketing_reserved_vnd"],totals["marketing_allocated_vnd"],totals["marketing_retained_vnd"],totals["combined_planning_budget_vnd"]) == (8_000_000,7_999_998,2,38_000_000)
    assert [r["marketing_allocated_vnd"] for r in rows] == [0,2000000,965697,1034302,1754588,245411,2000000,0]
    assert [f"{r['expected_registrations']:.2f}" for r in rows] == ['741.63','280.05','648.48','286.24','565.28','303.95','533.77','322.47']
    source = artifacts.document(ROOT,"planning")
    saved = {(w["start_date"],c):r for w in source["weeks"] for c,r in w["teams"].items()}
    for r in rows:
        old = saved[r["week_start"],r["category"]]
        assert r["required_staff"] == old["required_instructors"]
        assert r["planned_capacity"] == old["capacity_after_staffing"]
        assert r["additional_staffing_cost_vnd"] == old["cost_incremental"]
        assert r["marketing_allocated_vnd"] == old["marketing_spend_vnd"]
    outcomes = pm.compare_outcomes(rows, actuals)
    assert sum(r["remaining_shortage"]>0 for r in outcomes) == 5
    assert sum(r["remaining_shortage"] for r in outcomes) == 894
    assert [r["remaining_shortage"] for r in outcomes] == [r["shortfall"] for r in source["retrospective_capacity"]["rows"]]


def test_daily_aggregation_uses_full_precision_and_seven_day_alignment(inputs):
    weekly, daily, _, metadata = inputs
    for w in weekly:
        expected = sum(r["point"] for r in daily if r["category"]==w["category"] and w["week_start"]<=r["date"]<=w["week_end"])
        assert w["expected_registrations"] == expected
    assert metadata["forecast_as_of"] == '2026-08-13'
    assert weekly[0]["expected_registrations"] == Decimal('741.63085610059241')


@pytest.mark.parametrize('point,required,additional', [(0,0,0),(39,1,0),(40,1,0),('40.0000000000000001',2,1),(41,2,1),(79,2,1),(80,2,1),(81,3,2)])
def test_ceiling_boundaries(point,required,additional):
    rows = [dict(week_start='2026-08-14',week_end='2026-08-20',category=c,covered_days=7,expected_registrations=Decimal(str(point))) for c in pm.DOMAINS]
    result = pm.calculate(rows, pm.Assumptions(stem_staff=1,social_staff=1))
    assert all(r['required_staff']==required and r['additional_staff']==additional and r['planned_capacity']==40*(1+additional) for r in result)


@pytest.mark.parametrize('field,value', [('stem_staff',-1),('social_staff',None),('productivity',0),('productivity',-1),('productivity',float('nan')),('staff_cost_vnd',-1),('weekly_budget_vnd',-1),('stem_staff',True),('weekly_budget_vnd',1.5)])
def test_invalid_assumptions(field,value):
    with pytest.raises(ValueError): pm.Assumptions(**{**asdict(pm.DEFAULT),field:value})


@pytest.mark.parametrize('damage', ['missing','duplicate','nan','negative','wrong_category','order'])
def test_invalid_daily_inputs_fail_closed(inputs,damage):
    _, daily, _, _ = inputs
    records = {c:[dict(date=r['date'],point=r['point']) for r in daily if r['category']==c] for c in pm.DOMAINS}
    if damage=='missing': records['STEM'].pop()
    elif damage=='duplicate': records['STEM'][1]['date']=records['STEM'][0]['date']
    elif damage=='nan': records['STEM'][0]['point']='NaN'
    elif damage=='negative': records['STEM'][0]['point']=-1
    elif damage=='wrong_category': records.pop('Social Sciences')
    else: records['STEM'].reverse()
    with pytest.raises(ValueError): pm.aggregate_daily(records)


@pytest.mark.parametrize('q,budget', [(1,2000000),(40,0),(20,1),(80,2000001)])
def test_marketing_conservation_and_zero_spare(inputs,q,budget):
    rows=pm.calculate(inputs[0],replace(pm.DEFAULT,productivity=q,weekly_budget_vnd=budget))
    for start in {r['week_start'] for r in rows}:
        w=[r for r in rows if r['week_start']==start]
        assert sum(r['marketing_allocated_vnd'] for r in w)+w[0]['weekly_retained_vnd']==budget
        if not sum(r['baseline_spare_capacity'] for r in w):
            assert sum(r['marketing_allocated_vnd'] for r in w)==0
            assert w[0]['weekly_retained_vnd']==budget
    if q==1: assert all(r['marketing_allocated_vnd']==0 for r in rows)


def test_incomplete_or_duplicated_weeks_are_rejected(inputs):
    weekly=deepcopy(inputs[0]); weekly[0]['covered_days']=6
    with pytest.raises(ValueError): pm.calculate(weekly)
    with pytest.raises(ValueError): pm.calculate(inputs[0]+inputs[0][:1])
    with pytest.raises(ValueError): pm.calculate([])


def test_filter_chart_table_csv_and_shared_budget_consistency(inputs):
    rows=pm.calculate(inputs[0]); selected=pm.select(rows,'STEM','2026-08-21')
    assert len(selected)==1 and selected[0]['marketing_allocated_vnd']==965697
    assert selected[0]['marketing_share_pct'] < 50
    exported=planning.export_rows(selected, pm.compare_outcomes(selected,inputs[2]),pm.DEFAULT,'Saved default scenario',inputs[3])
    csv_rows=list(csv.DictReader(io.StringIO(pm.csv_bytes(exported).decode())))
    assert Decimal(csv_rows[0]['expected_registrations'])==selected[0]['expected_registrations']
    assert int(csv_rows[0]['marketing_allocated_vnd'])==965697
    for chart in [planning.capacity_chart(selected),planning.marketing_chart(selected)]:
        spec=chart.to_dict()
        datasets=[r for dataset in spec['datasets'].values() for r in dataset]
        assert {r['category'] for r in datasets}=={'STEM'}
        assert {r['week_start'] for r in datasets}=={'2026-08-21'}
    with pytest.raises(ValueError):pm.select(rows,'Unknown')
    with pytest.raises(ValueError):pm.select(rows,week='2026-08-15')


def test_what_if_changes_only_assumptions_and_reset_restores_saved_plan(inputs):
    original=deepcopy(inputs)
    rows=pm.calculate(inputs[0],replace(pm.DEFAULT,productivity=20))
    assert pm.summary(rows)['additional_staff'] > 3
    assert inputs==original
    app=render(BrokenClient(),page='planning')
    app.radio(key='planning_mode').set_value('Custom what-if scenario').run()
    assert not app.exception
    app.number_input(key='plan_productivity').set_value(20).run()
    assert not app.exception and app.metric[1].value==str(pm.summary(rows)['additional_staff'])
    assert app.metric[-1].value=='894' # retrospective stays frozen
    app.radio(key='page').set_value('Data & Insights').run()
    app.radio(key='page').set_value('Business Planning').run()
    assert app.number_input(key='plan_productivity').value==20
    app.button(key='planning_reset').click().run()
    assert not app.exception and not app.error
    assert app.radio(key='planning_mode').value=='Saved default scenario'
    assert app.metric[1].value=='3' and app.metric[5].value=='38.00M VND'
    app.radio(key='planning_mode').set_value('Custom what-if scenario').run()
    assert app.number_input(key='plan_productivity').value==40
