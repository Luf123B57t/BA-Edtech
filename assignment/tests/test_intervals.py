"""Focused TASK-207 only; toy fixtures, no training or old evaluator execution."""
from pathlib import Path
import ast
import copy
import json
import math
import numpy as np
import pandas as pd
import pytest
from src.models import intervals as it
from src.evaluation import splits as sp
from src.evaluation import metrics as met
from src.features import build as fe

ROOT=Path(__file__).resolve().parents[1]

def tuning():
    candidates=[{'scope':'protocol_macro_category','protocol':'H28','model':m,'mae':v,'rmse':v+1} for m,v in zip(met.MODELS,[5.,3.,4.,2.])]
    return {'final_test':'LOCKED','final_model_promotion':'NOT_RUN','metrics':candidates,'paired_loss':[]}

def test_selection_h28_only_not_h56_calibration_or_test():
    one=tuning();two=copy.deepcopy(one)
    two['metrics'] += [{'scope':'protocol_macro_category','protocol':'H56','model':met.ETS,'mae':0.,'rmse':0.}]
    two['calibration_outcomes']=['POISON'];two['test_outcomes']=['POISON']
    assert it.select_model(one)==it.select_model(two)
    assert it.select_model(one)['model']==met.ML

def test_selection_tie_and_invalid_candidates():
    d=tuning();d['metrics'][1].update(mae=2.,rmse=1.)
    assert it.select_model(d)['model']==met.REFERENCE
    d['metrics'].pop()
    with pytest.raises(it.IntervalError):it.select_model(d)

@pytest.mark.parametrize('values',[[],[np.nan],[np.inf],[True],['1'],[[1]]])
def test_bad_residuals(values):
    with pytest.raises(it.IntervalError):it.numbers(values)

@pytest.mark.parametrize('point',[-1.,float('nan'),float('inf'),True,'1'])
def test_bad_point(point):
    with pytest.raises(it.IntervalError):it.interval(point,[1.,2.])

def test_aggregation_before_absolute_error_not_sum_marginal_bands():
    a={'STEM':np.ones(28)*10,'Social Sciences':np.ones(28)*10}
    p={'STEM':np.ones(28)*8,'Social Sciences':np.ones(28)*12}
    rows=it.aggregate_paths(a,p)
    total=[r for r in rows if r['group']=='ALL_DOMAINS']
    assert len(rows)==96 and all(x['error']==0 for x in total)
    stemweek=next(x for x in rows if x['group']=='STEM' and x['unit']=='week')
    assert stemweek['actual']==70 and stemweek['point']==56 and stemweek['error']==14
    with pytest.raises(it.IntervalError):it.aggregate_paths({'STEM':a['STEM']},p)

@pytest.mark.parametrize('K',[7,11])
def test_insufficient_K_never_calibrated(K):
    x=it.interval(5.,list(range(K)),independence=True,credible_heldout=True)
    assert x['status']=='EXPLORATORY' and 'K_BELOW_12' in x['reasons'] and x['interval_level'] is None
    assert x['n_effective'] is None

def test_n_effective_conservative_formula_and_degenerate():
    errors=np.sin(np.arange(18)/4)+np.arange(18)/100
    d=it.dependence(errors)
    assert 0<d['n_effective']<=18
    for v in d['series'].values():
        assert v['n_effective']==pytest.approx(min(18,18/(1+2*sum(max(0,r) for r in v['rho']))))
    assert d['n_effective']==min(v['n_effective'] for v in d['series'].values())
    assert it.dependence(np.ones(18))['n_effective'] is None

def test_three_interval_states_and_strict_point_first():
    unavailable=it.interval(10.,[]);assert unavailable['status']=='UNAVAILABLE' and unavailable['lower'] is None
    exploratory=it.interval(10.,np.arange(18,dtype=float));assert exploratory['status']=='EXPLORATORY'
    # A controlled fixture with separately asserted eligibility evidence, not real calibration certification.
    rng=np.random.default_rng(91);errors=rng.normal(size=200)
    calibrated=it.interval(10.,errors,independence=True,credible_heldout=True)
    assert calibrated['status']=='CALIBRATED' and calibrated['interval_level']==.9
    for b in [unavailable,exploratory,calibrated]:
        assert it.response(10.,b)['http_status']==200
        assert it.response(10.,b,'require_calibrated')['http_status']==(200 if b['status']=='CALIBRATED' else 409)
    for b in [exploratory,calibrated]:assert isinstance(b['lower'],int) and isinstance(b['upper'],int) and 0<=b['lower']<=b['upper']
    with pytest.raises(it.IntervalError):it.response(1.,exploratory,'unknown')

def test_finite_sample_rank_and_selection_reuse():
    b=it.interval(5.,list(range(7)))
    assert b['rank']==8 and b['q']==6 and 'FINITE_SAMPLE_90_PERCENT_RANK_UNAVAILABLE' in b['reasons']
    assert 'SELECTION_CALIBRATION_REUSE' in it.eligibility(20,20,isolated=False)
    assert 'N_EFFECTIVE_BELOW_10_OR_INVALID' in it.eligibility(18,9.99)

def test_coverage_CI_blocks_not_row_IID_and_deterministic():
    assert it.coverage_ci(np.ones((3,28)))['lower'] is None
    assert it.coverage_ci(np.ones((18,2)))['status']=='NOT_ESTIMABLE_DEGENERATE_COVERAGE'
    matrix=np.array([[i%2,1-i%2] for i in range(18)])
    a=it.coverage_ci(matrix);assert a==it.coverage_ci(matrix)
    assert a['K']==18 and a['block_length']==5 and a['replicates']==500
    assert a['lower'][0]==pytest.approx(1-a['upper'][1])
    with pytest.raises(it.IntervalError):it.coverage_ci([[float('nan')]])

@pytest.mark.parametrize('horizon,origin,count',[(28,871,15),(28,899,16),(28,927,17),(56,843,5),(56,899,6)])
def test_mature_calibration_only_future_residual_poison(horizon,origin,count):
    rows=[{'origin':o,'error':float(o)} for o in sp.PROTOCOLS[horizon].calibration]
    valid=it.mature_errors(rows,origin,horizon);assert len(valid)==count
    later=[{**r,'error':1e20 if r['origin']+horizon>origin else r['error']} for r in rows]
    assert valid==it.mature_errors(later,origin,horizon)
    assert it.interval(10.,valid)==it.interval(10.,it.mature_errors(later,origin,horizon))

@pytest.mark.parametrize('stage,origin', [('test',955),('test',983),('tuning',365)])
def test_forbidden_stage_before_IO(stage,origin,monkeypatch,tmp_path):
    ledger=sp.AccessLedger(28);fold=sp.Fold(28,stage,origin,'STEM')
    monkeypatch.setattr(it.pq,'read_table',lambda *a,**kw:pytest.fail('No forbidden label I/O'))
    with pytest.raises(it.IntervalError):it.read_labels(tmp_path,fold,ledger)
    with pytest.raises(it.IntervalError):it.frozen_points({'rows':[]},fold,met.ML)

@pytest.mark.parametrize('horizon,stage,origin',[(28,'calibration',449),(28,'diagnostic',871),(56,'calibration',533),(56,'diagnostic',843)])
def test_stage_ledger_and_exact_category_maturity_filter(horizon,stage,origin,monkeypatch,tmp_path):
    fold=sp.Fold(horizon,stage,origin,'STEM');ledger=sp.AccessLedger(horizon);seen=[]
    class Table:
        def to_pandas(self):
            idx=np.arange(origin+1,origin+horizon+1)
            return pd.DataFrame({'scenario_id':'SIM_42_MAIN','published_domain':'STEM','time_index':idx,'date':sp.ANCHOR+pd.to_timedelta(idx,unit='D'),fe.TARGET:np.ones(horizon,dtype=int)})
    def read(path,columns,filters):seen.append(filters);return Table()
    monkeypatch.setattr(it.pq,'read_table',read)
    with pytest.raises(sp.SplitError):it.read_labels(tmp_path,fold,ledger)
    assert not seen
    ledger.freeze_recipe('a'*64,knowledge_cutoff=sp.PROTOCOLS[horizon].freeze)
    if stage=='diagnostic':ledger.complete_calibration('b'*64)
    assert len(it.read_labels(tmp_path,fold,ledger))==horizon
    assert seen==[[('scenario_id','=','SIM_42_MAIN'),('published_domain','=','STEM'),('time_index','>=',origin+1),('time_index','<=',origin+horizon)]]
    assert ledger.events[-1]['knowledge_cutoff']==origin+horizon and ledger.phase!='test'

def test_recipe_persisted_before_access_and_no_overwrite(tmp_path):
    pins={}
    for relative in [*it.SOURCES,'reports/ml-models.json']:
        p=tmp_path/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('fixture')
        pins[relative]=fe.sha256(p)
    protocols={str(h):{'policy':it.POLICY,'logical_freeze_cutoff':p.freeze,'calibration_origins':list(p.calibration),'diagnostic_origins':list(p.diagnostic),'selected_model':met.ML,'model_recipe':{},'model_recipe_sha256':it.digest({})} for h,p in sp.PROTOCOLS.items()}
    value={'version':it.VERSION,'final_test':'LOCKED','source_hashes':pins,'protocols':protocols,'model_artifact':'reports/ml-models.json','selection':{'model':met.ML}}
    value['recipe_sha256']=it.digest(value);path=tmp_path/'recipe.json';it.write_new(path,value)
    assert it.load_recipe(tmp_path,path)==value
    with pytest.raises(FileExistsError):it.write_new(path,value)
    changed={**value,'final_test':'UNLOCKED'};path.write_text(json.dumps(changed))
    with pytest.raises(it.IntervalError):it.load_recipe(tmp_path,path)

def test_wrong_source_hash(tmp_path):
    path=tmp_path/'source';path.write_text('a')
    with pytest.raises(it.IntervalError):it.verify_pins(tmp_path,{'source':'a'*64})

def test_scope_response_deterministic_and_wrong_counts():
    assert it.interval(13.1,list(range(18)))==it.interval(13.1,list(range(18)))
    assert 'CREDIBLE_HELDOUT_COVERAGE_CI_NOT_ESTABLISHED' in it.eligibility(18,18)
    assert 'INDEPENDENCE_STABILITY_NOT_ESTABLISHED' in it.eligibility(18,18)

def test_source_has_no_training_evaluation_or_unlock_call():
    tree=ast.parse((ROOT/'src/models/intervals.py').read_text())
    assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('fit','evaluate','unlock_final_test') for n in ast.walk(tree))


def test_empty_protocols_rejected_even_with_recomputed_digest(tmp_path):
    value={'version':it.VERSION,'final_test':'LOCKED','source_hashes':{},'protocols':{}}
    value['recipe_sha256']=it.digest(value);path=tmp_path/'bad.json';it.write_new(path,value)
    with pytest.raises(it.IntervalError,match='Both frozen protocols'):it.load_recipe(tmp_path,path)


def test_toy_pipeline_freeze_order_counts_and_deterministic(tmp_path,monkeypatch):
    (tmp_path/'model.json').write_text('{}')
    recipe={'recipe_sha256':'a'*64,'selection':{'model':met.ML},'model_artifact':'model.json','source_hashes':{}}
    monkeypatch.setattr(it,'load_recipe',lambda *a:recipe)
    reads=[]
    def labels(root,fold,ledger):
        assert fold.stage in ('calibration','diagnostic')
        ledger.authorize(fold,fold.stage,fold.origin+fold.horizon)
        reads.append((fold.stage,fold.origin,fold.category))
        return np.maximum(0,(np.arange(fold.horizon)+fold.origin)%11).astype(float)
    monkeypatch.setattr(it,'read_labels',labels)
    monkeypatch.setattr(it,'frozen_points',lambda document,fold,model:np.ones(fold.horizon)*5)
    one=it.run(tmp_path,tmp_path/'recipe.json',tmp_path/'one.json')
    two=it.run(tmp_path,tmp_path/'recipe.json',tmp_path/'two.json')
    assert one==two and one['counts']=={'calibration_scopes':288,'calibration_residuals':3072,'diagnostic_intervals':672}
    assert all(x['status']=='EXPLORATORY' for x in one['diagnostic_intervals'])
    assert one['final_test']=='LOCKED' and all(stage!='test' for stage,_,_ in reads)
    for horizon,events in one['access_events'].items():
        assert events[0]['event']=='RECIPE_FREEZE_DECLARED'
        assert events[-1]['event']=='OUTCOME_ACCESS_AUTHORIZED' and ':diagnostic:' in events[-1]['fold_id']
        assert not any('UNLOCK' in x['event'] for x in events)
    assert all(x['calibration_origin_max']+x['horizon']<=x['origin'] for x in one['diagnostic_intervals'])
    with pytest.raises(it.IntervalError,match='OUTPUT_EXISTS'):it.run(tmp_path,tmp_path/'recipe.json',tmp_path/'one.json')

# TASK-207 closure: provenance context and physically chronological replay.
def context_fixture(tmp_path):
    metadata=set(it.AUTHORIZED_METADATA)
    snapshots={};historic={};current={}
    # Real frozen source snapshots provide independent AST/method provenance.
    original=json.loads((ROOT/it.RECIPE).read_text())
    snapshot_dir=ROOT/'reports/task207-freeze-snapshot'
    source_blobs={}
    for blob in snapshot_dir.glob('*.blob'):
        for rel in it.SOURCES:
            if fe.sha256(blob)==original['source_hashes'][rel]:source_blobs[rel]=blob.read_text()
    for i,rel in enumerate(sorted(metadata|set(it.SOURCES))):
        if rel in metadata:
            old='frozen governance '+rel
            new=(ROOT/rel).read_text()
        else:
            old=source_blobs[rel];new=(ROOT/rel).read_text()
        p=tmp_path/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(new)
        snap=tmp_path/f'snapshots/{i}.blob';snap.parent.mkdir(parents=True,exist_ok=True);snap.write_text(old)
        historic[rel]=fe.sha256(snap);current[rel]=fe.sha256(p)
        snapshots[rel]={'path':str(snap.relative_to(tmp_path)),'sha256':fe.sha256(snap)}
    for rel in ['data/fixture.txt','reports/model.json']:
        p=tmp_path/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('immutable scientific fixture');historic[rel]=fe.sha256(p)
    protocols={str(h):{'policy':copy.deepcopy(it.POLICY),'logical_freeze_cutoff':p.freeze,'calibration_origins':list(p.calibration),'diagnostic_origins':list(p.diagnostic),'selected_model':met.ML,'model_recipe':{},'model_recipe_sha256':it.digest({})} for h,p in sp.PROTOCOLS.items()}
    recipe={'version':it.VERSION,'final_test':'LOCKED','source_hashes':historic,'protocols':protocols,'model_artifact':'reports/model.json','selection':{'model':met.ML}}
    recipe['recipe_sha256']=it.digest(recipe);path=tmp_path/'recipe.json';it.write_new(path,recipe)
    before={p:{'before':historic[p],'after':current[p]} for p in metadata}
    receipt=tmp_path/'reports/task207-verification.json';it.write_new(receipt,{'final_integrity_and_registry_check':{'authorized_metadata_changes':before}})
    context={'original_recipe_file_sha256':fe.sha256(path),'original_recipe_sha256':recipe['recipe_sha256'],
        'scientific_pins':{p:h for p,h in historic.items() if p not in metadata|set(it.SOURCES)},
        'freeze_snapshots':snapshots,'execution_source_hashes':{p:current[p] for p in it.SOURCES},
        'authorized_governance_hashes':{p:current[p] for p in metadata},'prior_verification_sha256':fe.sha256(receipt),
        'observed_governance_before_closure':{p:x['after'] for p,x in before.items()},
        'preserved_scientific_functions':it.function_fingerprints(source_blobs[it.SOURCES[0]])}
    context['context_sha256']=it.digest(context);cp=tmp_path/it.CONTEXT;cp.parent.mkdir(parents=True,exist_ok=True);it.write_new(cp,context)
    return path,recipe,context

def test_context_valid_historical_sources_and_authorized_metadata_evolution(tmp_path):
    path,recipe,context=context_fixture(tmp_path)
    assert any(fe.sha256(tmp_path/p)!=recipe['source_hashes'][p] for p in it.AUTHORIZED_METADATA)
    assert it.load_recipe(tmp_path,path)==recipe
    assert fe.sha256(path)==context['original_recipe_file_sha256']

@pytest.mark.parametrize('defect',['scientific_data','model_parameters','execution_source','governance_unapproved','frozen_source_snapshot','recipe_selection','methodology','context_tampering'])
def test_context_unauthorized_change_fails_closed(tmp_path,defect,monkeypatch):
    path,recipe,ctx=context_fixture(tmp_path)
    target={'scientific_data':'data/fixture.txt','model_parameters':'reports/model.json','execution_source':it.SOURCES[0],
        'governance_unapproved':'specs/plan.md','frozen_source_snapshot':ctx['freeze_snapshots'][it.SOURCES[0]]['path']}.get(defect)
    if target:
        p=tmp_path/target;p.write_text(p.read_text()+'\nUNAUTHORIZED')
    elif defect=='recipe_selection':
        recipe['selection']['model']=met.ETS;recipe['recipe_sha256']=it.digest({k:v for k,v in recipe.items() if k!='recipe_sha256'});path.write_text(json.dumps(recipe))
    elif defect=='methodology':monkeypatch.setitem(it.POLICY,'target_level',.8)
    else:
        cp=tmp_path/it.CONTEXT;ctx['scientific_pins']={};cp.write_text(json.dumps(ctx))
    with pytest.raises(it.IntervalError):it.load_recipe(tmp_path,path)

def test_absent_context_keeps_exact_legacy_guard(tmp_path):
    path,recipe,ctx=context_fixture(tmp_path);(tmp_path/it.CONTEXT).unlink()
    with pytest.raises(it.IntervalError,match='SOURCE_OR_DATA'):it.load_recipe(tmp_path,path)

@pytest.mark.parametrize('action',['rewind','immature','final_clock','test_labels','unfrozen','wrong_purpose'])
def test_global_clock_access_denials(action,monkeypatch,tmp_path):
    ledger=it.AsOfLedger('a'*64)
    monkeypatch.setattr(it.pq,'read_table',lambda *a,**kw:pytest.fail('Forbidden physical label access'))
    ledger.advance(449);ledger.freeze_horizon(28)
    if action=='rewind':
        with pytest.raises(it.IntervalError):ledger.advance(448)
    elif action=='final_clock':
        with pytest.raises(it.IntervalError):ledger.advance(956)
    elif action=='test_labels':
        with pytest.raises(it.IntervalError):it.read_labels(tmp_path,sp.Fold(28,'test',955,'STEM'),ledger)
    elif action=='wrong_purpose':
        ledger.advance(477)
        with pytest.raises(it.IntervalError):ledger.authorize(sp.Fold(28,'calibration',449,'STEM'),'diagnostic',477)
    elif action=='unfrozen':
        ledger.advance(589)
        with pytest.raises(it.IntervalError):it.read_labels(tmp_path,sp.Fold(56,'calibration',533,'STEM'),ledger)
    else:
        ledger.advance(476)
        with pytest.raises(it.IntervalError):it.read_labels(tmp_path,sp.Fold(28,'calibration',449,'STEM'),ledger)

def test_chronological_future_label_poison_changes_only_future_evidence(tmp_path,monkeypatch):
    (tmp_path/'model.json').write_text('{}');recipe={'recipe_sha256':'a'*64,'selection':{'model':met.ML},'model_artifact':'model.json','source_hashes':{}}
    monkeypatch.setattr(it,'load_recipe',lambda *a:recipe)
    monkeypatch.setattr(it,'frozen_points',lambda document,fold,model:np.ones(fold.horizon)*5)
    cutoff=871;poison=False;reads=[]
    def labels(root,fold,ledger):
        ledger.authorize(fold,fold.stage,fold.origin+fold.horizon)
        assert fold.origin+fold.horizon<=ledger.clock<956
        reads.append(ledger.clock);idx=np.arange(fold.origin+1,fold.origin+fold.horizon+1)
        y=(idx%11).astype(float)
        if poison:y[idx>cutoff]=1e8
        return y
    monkeypatch.setattr(it,'read_labels',labels)
    a=it.run(tmp_path,tmp_path/'r',tmp_path/'first.json');assert reads==sorted(reads)
    poison=True;reads.clear();b=it.run(tmp_path,tmp_path/'r',tmp_path/'second.json');assert reads==sorted(reads)
    keep=lambda d:[{k:x[k] for k in ('scope','origin','point','lower','upper','q','K','n_effective','reasons','status')} for x in d['diagnostic_intervals'] if x['origin']<=cutoff]
    assert keep(a)==keep(b) and a['selection']==b['selection']
    assert a['calibration_residuals']!=b['calibration_residuals']
    events=a['global_access_events'];constructed=next(i for i,x in enumerate(events) if x['event']=='DIAGNOSTIC_INTERVAL_CONSTRUCTION' and x['origin']==871)
    later=next(i for i,x in enumerate(events) if x['event']=='OUTCOME_ACCESS_AUTHORIZED' and ':H28:calibration:o869:' in x['fold_id'])
    assert constructed<later
    assert [e.get('knowledge_cutoff',e.get('cutoff')) for e in events]==sorted(e.get('knowledge_cutoff',e.get('cutoff')) for e in events)

@pytest.fixture(scope='session')
def actual_chronological_replays(tmp_path_factory,research_root):
    folder=tmp_path_factory.mktemp('task207-actual-asof')
    a=it.run(research_root,research_root/it.RECIPE,folder/'replay-1.json')
    b=it.run(research_root,research_root/it.RECIPE,folder/'replay-2.json')
    assert a==b and (folder/'replay-1.json').read_bytes()==(folder/'replay-2.json').read_bytes()
    return folder,a

def test_actual_context_and_deterministic_serialized_replay(actual_chronological_replays):
    folder,new=actual_chronological_replays
    assert new['counts']=={'calibration_scopes':288,'calibration_residuals':3072,'diagnostic_intervals':672}
    assert new['final_test']=='LOCKED' and new['model_training']=='NOT_RUN'
    assert len(new['global_access_events'])==69
    times=[x.get('knowledge_cutoff',x.get('cutoff')) for x in new['global_access_events']];assert times==sorted(times)
    assert max(times)==955 and not any('UNLOCK' in e['event'] for e in new['global_access_events'])

def scientific_projection(result):
    diagnostics=[{k:v for k,v in x.items() if k not in ('constructed_as_of_index','scored_as_of_index')} for x in result['diagnostic_intervals']]
    return {'selection':result['selection'],'counts':result['counts'],'calibration_residuals':result['calibration_residuals'],
        'scope_reports':sorted(result['scope_reports'],key=lambda x:x['scope']),
        'diagnostic_intervals':sorted(diagnostics,key=lambda x:(x['horizon'],x['origin'],x['scope']))}

def test_actual_scientific_results_equal_original_retrospective_run(actual_chronological_replays):
    folder,new=actual_chronological_replays;old=json.loads((ROOT/it.OUTPUT).read_text())
    assert scientific_projection(new)==scientific_projection(old)
    assert all(x['status']=='EXPLORATORY' for x in new['scope_reports'])
    h28=[x['n_effective'] for x in new['scope_reports'] if x['scope'].startswith('H28:')]
    assert min(h28)==pytest.approx(4.388947006917662) and max(h28)==pytest.approx(16.82670381453678)
    assert all(x['K']==7 and x['n_effective'] is None for x in new['scope_reports'] if x['scope'].startswith('H56:'))

def test_actual_residuals_independent_frozen_ML_reconciliation(actual_chronological_replays):
    folder,r=actual_chronological_replays
    # Explicit non-test predicate; never reads956+ labels for reconciliation.
    frame=it.pq.read_table(ROOT/fe.OUTPUT,columns=['published_domain','time_index',fe.TARGET],filters=[('time_index','>=',450),('time_index','<=',955)]).to_pandas()
    values={(x.published_domain,int(x.time_index)):int(getattr(x,fe.TARGET)) for x in frame.itertuples(index=False)}
    model=json.loads((ROOT/'reports/ml-models.json').read_text())
    forecasts={x['fold_id']:x['forecast']['rows'] for x in model['rows'] if x['stage']=='calibration'}
    for scope,entries in r['calibration_residuals'].items():
        protocol,group,unit,pos=scope.split(':');h=int(protocol[1:]);pos=int(pos)
        cats=list(fe.MEMBERS) if group=='ALL_DOMAINS' else [group]
        steps=[pos] if unit=='daily' else range((pos-1)*7+1,pos*7+1)
        for entry in entries:
            origin=entry['origin'];actual=0;point=0.
            for cat in cats:
                path=forecasts[sp.Fold(h,'calibration',origin,cat).fold_id]
                for step in steps:
                    actual+=values[(cat,origin+step)];point+=path[step-1]['prediction']
            assert entry['error']==pytest.approx(actual-point,abs=1e-9)
    for x in r['diagnostic_intervals']:
        assert x['constructed_as_of_index']==x['origin'] and x['scored_as_of_index']==x['origin']+x['horizon']
        assert x['calibration_origin_max']+x['horizon']<=x['origin']
        assert x['covered']==(x['lower']<=x['actual']<=x['upper'])
        assert x['width']==x['upper']-x['lower']
