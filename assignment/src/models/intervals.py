"""TASK-207: tuning selection, persisted recipe, guarded non-test residual intervals.

No training, test unlock or final-test scoring. Coverage on calibration is in-sample;
three/two diagnostic origins do not certify nominal coverage or independence.
"""
from __future__ import annotations
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from src.evaluation import splits as sp
from src.evaluation import metrics as metrics
from src.features import build as fe

VERSION = 'TASK207-scoped-v1'
RECIPE = 'reports/task207-recipe.json'
OUTPUT = 'reports/task207-intervals.json'
CONTEXT = 'reports/task207-closure/context-v2.json'
EXECUTION_VERSION = 'TASK207-chronological-context-v2'
SOURCES = ('src/models/intervals.py', 'tests/test_intervals.py')
TUNING_SHA = '0760d534f7af454947e5491082847983033912f51860f39621c49e43eacad042'
AUTHORIZED_METADATA = {'specs/spec.md','specs/plan.md','specs/decisions.md','reports/calibration-feasibility.md'}
POLICY = {'target_level':.90,'method':'absolute_aggregate_error_quantile',
    'daily_bucket':'individual_horizon_step','weekly_bucket':'origin_relative_complete_7day_position',
    'groups':['STEM','Social Sciences','ALL_DOMAINS'],'scope_type':'aggregate_series',
    'min_K':12,'min_n_effective':10,'n_eff_series':['signed_error','absolute_error'],
    'normalization_count_scale':1.,'max_lag':5,'min_K_for_n_eff':12,
    'quantile_rank':'ceil((K+1)*level);if rank>K empirical higher EXPLORATORY',
    'bootstrap_seed':42,'bootstrap_replicates':500,'bootstrap_block':'ceil(sqrt(K))',
    'independence':'NOT_ESTABLISHED_BY_HEURISTIC_ALONE','credible_diagnostic_min_K':12,
    'integer_bounds':'lower=max(0,floor(point-q));upper=ceil(point+q)',
    'protocol_pooling':False,'residual_pooling':False,'final_test':'LOCKED'}

class IntervalError(ValueError):
    pass

def require(ok, message):
    if not ok: raise IntervalError(message)

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def numbers(values):
    a=np.asarray(values)
    require(a.ndim==1 and a.size>0 and a.dtype.kind in 'iuf','Invalid empty/nonnumeric/bool residual vector')
    a=a.astype(float);require(np.isfinite(a).all(),'Nonfinite residual vector');return a

def select_model(tuning):
    require(tuning['final_test']=='LOCKED' and tuning['final_model_promotion']=='NOT_RUN', 'Tuning scope conflict')
    rows=[r for r in tuning['metrics'] if r['protocol']=='H28' and r['scope']=='protocol_macro_category']
    require(len(rows)==4 and {r['model'] for r in rows}==set(metrics.MODELS),'Four H28 candidates required')
    require(all(np.isfinite([r['mae'],r['rmse']]).all() and min(r['mae'],r['rmse'])>=0 for r in rows),'Invalid tuning score')
    winner=min(rows,key=lambda r:(r['mae'],r['rmse'],r['model']))
    return {'model':winner['model'],'primary':'H28_equal_category_macro_MAE',
        'tie_break':['H28_RMSE','canonical_model_name'],'candidates':rows,
        'robustness':[r for r in tuning['paired_loss'] if r['protocol']=='H28' and r['model']==winner['model']],
        'sensitivity':'H56_REPORTED_SEPARATELY_NOT_USED_TO_CHANGE_PRIMARY_SELECTION',
        'runtime':'INHERITED_MODEL_VS_RECOMPUTED_BASELINE_NOT_COMPARABLE_FOR_SPEED_SELECTION',
        'power':'NOT_ESTIMATED','statistical_superiority':'NOT_ESTABLISHED',
        'course_tolerance':'NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS'}

def write_new(path, value):
    with Path(path).open('x',encoding='utf-8') as f:
        json.dump(value,f,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False);f.write('\n')

def verify_pins(root,pins):
    require(all(fe.sha256(root/p)==h for p,h in pins.items()),'SOURCE_OR_DATA_HASH_MISMATCH')

def freeze(root, path):
    root=Path(root);path=Path(path);require(not path.exists(),'RECIPE_EXISTS_NO_OVERWRITE')
    require(fe.sha256(root/'reports/task206-run/model-comparison.json')==TUNING_SHA,'Tuning artifact hash conflict')
    tuning=json.loads((root/'reports/task206-run/model-comparison.json').read_text())
    pins={**tuning['protected_before_sha256'],**tuning['source_hashes']}
    for p,h in pins.items():
        require(p in AUTHORIZED_METADATA or fe.sha256(root/p)==h,'Unexpected change: '+p)
    pins={p:fe.sha256(root/p) for p in pins}
    for p in (*SOURCES,'reports/task206-run/model-comparison.json','reports/task206-run/checksums.json'):
        pins[p]=fe.sha256(root/p)
    sp.validate_plan((root/'specs/plan.md').read_text())
    selection=select_model(tuning);selected=selection['model']
    require(selected in (metrics.ML,metrics.ETS),'Selected baseline calibration forecasts unavailable; no fabricated fallback')
    modelpath='reports/ml-models.json' if selected==metrics.ML else 'reports/classical-models.json'
    model=json.loads((root/modelpath).read_text());require(model['final_test']=='LOCKED' and model['outcome_reads']==0,'Previously scored calibration/test selection risk')
    protocols={str(h):{'horizon':h,'logical_freeze_cutoff':p.freeze,'calibration_origins':list(p.calibration),
        'diagnostic_origins':list(p.diagnostic),'selected_model':selected,'policy':POLICY,
        'model_recipe':model['recipe'],'model_recipe_sha256':model['recipe_sha256'],
        'selection_evidence_sha256':TUNING_SHA} for h,p in sp.PROTOCOLS.items()}
    payload={'version':VERSION,'created_utc':datetime.now(timezone.utc).isoformat(),
        'freeze_basis':'OFFLINE_WORKFLOW_DECLARATION_NOT_HISTORICAL_OR_BLINDED_FREEZE',
        'selection':selection,'model_artifact':modelpath,'protocols':protocols,'source_hashes':pins,
        'observed_predecessor_metadata_changes':sorted(p for p in AUTHORIZED_METADATA if tuning['protected_before_sha256'][p]!=pins[p]),
        'calibration_labels_read_at_freeze':0,'final_test':'LOCKED'}
    payload['recipe_sha256']=digest(payload);write_new(path,payload);return payload

def load_recipe(root,path):
    recipe=json.loads(Path(path).read_text());h=recipe['recipe_sha256']
    require(digest({k:v for k,v in recipe.items() if k!='recipe_sha256'})==h,'Recipe digest mismatch')
    require(recipe['version']==VERSION and recipe['final_test']=='LOCKED','Recipe version/access conflict')
    require(set(recipe['protocols'])=={'28','56'},'Both frozen protocols required')
    require(set(SOURCES).issubset(recipe['source_hashes']) and recipe['model_artifact'] in recipe['source_hashes'],'Incomplete source/model provenance')
    context_path=Path(root)/CONTEXT
    if context_path.exists():
        validate_context(Path(root),Path(path),recipe,context_path)
    else:
        verify_pins(Path(root),recipe['source_hashes'])
    for horizon,policy in recipe['protocols'].items():
        p=sp.PROTOCOLS[int(horizon)]
        require(policy['selected_model']==recipe['selection']['model'] and digest(policy['model_recipe'])==policy['model_recipe_sha256'],'Model recipe conflict')
        require(policy['policy']==POLICY and policy['logical_freeze_cutoff']==p.freeze and policy['calibration_origins']==list(p.calibration) and policy['diagnostic_origins']==list(p.diagnostic),'Recipe policy/schedule changed')
    return recipe

PRESERVED_FUNCTIONS = ('digest','numbers','select_model','frozen_points','aggregate_paths',
    'dependence','coverage_ci','eligibility','interval','response','mature_errors')

def function_fingerprints(source):
    tree=ast.parse(source)
    return {n.name:digest(ast.dump(n,include_attributes=False)) for n in tree.body
            if isinstance(n,ast.FunctionDef) and n.name in PRESERVED_FUNCTIONS}

def validate_context(root,recipe_path,recipe,context_path):
    context=json.loads(context_path.read_text())
    require(digest({k:v for k,v in context.items() if k!='context_sha256'})==context['context_sha256'],'Context digest mismatch')
    require(context['original_recipe_file_sha256']==fe.sha256(recipe_path) and context['original_recipe_sha256']==recipe['recipe_sha256'],'Original frozen recipe conflict')
    historic=recipe['source_hashes'];mutable=AUTHORIZED_METADATA|set(SOURCES)
    require(context['scientific_pins']=={p:h for p,h in historic.items() if p not in mutable},'Scientific pin set changed')
    verify_pins(root,context['scientific_pins'])
    require(set(context['freeze_snapshots'])==mutable,'Incomplete freeze snapshots')
    for p,entry in context['freeze_snapshots'].items():
        require(entry['sha256']==historic[p] and fe.sha256(root/entry['path'])==historic[p],'Freeze snapshot mismatch: '+p)
    require(set(context['execution_source_hashes'])==set(SOURCES),'Incomplete execution source pins')
    verify_pins(root,context['execution_source_hashes'])
    require(set(context['authorized_governance_hashes'])==AUTHORIZED_METADATA,'Incomplete governance revision approval')
    verify_pins(root,context['authorized_governance_hashes'])
    prior=root/'reports/task207-verification.json'
    require(fe.sha256(prior)==context['prior_verification_sha256'],'Historical verification receipt changed')
    prior=json.loads(prior.read_text())['final_integrity_and_registry_check']['authorized_metadata_changes']
    require(context['observed_governance_before_closure']=={p:x['after'] for p,x in prior.items()},'Authorized metadata chain conflict')
    frozen=(root/context['freeze_snapshots'][SOURCES[0]]['path']).read_text()
    require(function_fingerprints(frozen)==context['preserved_scientific_functions']==function_fingerprints((root/SOURCES[0]).read_text()),'Scientific selection/interval methodology changed')
    sp.validate_plan((root/'specs/plan.md').read_text())
    return context

class AsOfLedger:
    """Shared logical clock; phase-specific access, never a final-test capability."""
    def __init__(self,recipe_digest):
        self.clock=-1;self.recipe_digest=recipe_digest;self.frozen=set();self.events=[]
    def advance(self,index):
        require(type(index) is int and self.clock<=index<sp.TEST_START,'Nonmonotonic/final-test as-of clock')
        self.clock=index
    def freeze_horizon(self,horizon):
        require(horizon not in self.frozen and self.clock==sp.PROTOCOLS[horizon].freeze,'Wrong freeze clock')
        self.frozen.add(horizon)
        self.events.append({'event':'RECIPE_FREEZE_DECLARED','horizon':horizon,'cutoff':self.clock,'recipe_digest':self.recipe_digest})
    def authorize(self,fold,purpose,knowledge_cutoff):
        fold.validate()
        require(fold.stage in ('calibration','diagnostic'),'FINAL_TEST_LOCKED_OR_SELECTION_FORBIDDEN')
        require(fold.horizon in self.frozen and purpose==fold.stage,'Wrong stage/protocol or recipe not frozen')
        require(knowledge_cutoff==self.clock and fold.origin+fold.horizon<=self.clock<sp.TEST_START,'AS_OF_LABEL_NOT_MATURE')
        self.events.append({'event':'OUTCOME_ACCESS_AUTHORIZED','horizon':fold.horizon,'fold_id':fold.fold_id,
            'purpose':purpose,'knowledge_cutoff':self.clock,'max_label_index':fold.origin+fold.horizon,
            'recipe_digest':self.recipe_digest})
    def construct(self,horizon,origin,scopes):
        require(horizon in self.frozen and self.clock==origin and origin in sp.PROTOCOLS[horizon].diagnostic,'Wrong diagnostic construction clock')
        require(all(x['origin']+horizon<=origin for rows in scopes.values() for x in rows),'Future calibration information in diagnostic')
        self.events.append({'event':'DIAGNOSTIC_INTERVAL_CONSTRUCTION','horizon':horizon,'origin':origin,
            'knowledge_cutoff':self.clock,'mature_calibration_digest':digest(scopes),'recipe_digest':self.recipe_digest})

def read_labels(root,fold,ledger):
    fold.validate();require(fold.stage in ('calibration','diagnostic'),'FINAL_TEST_LOCKED_OR_WRONG_STAGE')
    ledger.authorize(fold,purpose=fold.stage,knowledge_cutoff=fold.origin+fold.horizon)
    filters=[('scenario_id','=',fold.scenario_id),('published_domain','=',fold.category),
        ('time_index','>=',fold.origin+1),('time_index','<=',fold.origin+fold.horizon)]
    require(fold.origin+fold.horizon<sp.TEST_START,'FINAL_TEST_LABELS_FORBIDDEN')
    frame=pq.read_table(Path(root)/fe.OUTPUT,columns=[*fe.KEYS,'time_index',fe.TARGET],filters=filters).to_pandas().sort_values('time_index')
    require(frame.time_index.tolist()==list(range(fold.origin+1,fold.origin+fold.horizon+1)),'Incomplete/duplicate labels')
    require(frame.scenario_id.eq(fold.scenario_id).all() and frame.published_domain.eq(fold.category).all(),'Category/scenario contamination')
    require(frame.date.eq(sp.ANCHOR+pd.to_timedelta(frame.time_index,unit='D')).all(),'Wrong label dates')
    y=numbers(frame[fe.TARGET]);require((y>=0).all() and (y==np.floor(y)).all(),'Invalid count labels');return y

def frozen_points(document,fold,selected):
    fold.validate();require(fold.stage in ('calibration','diagnostic'),'FINAL_TEST_FORECAST_FORBIDDEN')
    rows=[r for r in document['rows'] if r['fold_id']==fold.fold_id];require(len(rows)==1,'Missing/duplicate model fold')
    row=rows[0];require(row['stage']==fold.stage and row['fit_status'] in ('ML_FIT_SUCCESS','CLASSICAL_FIT_SUCCESS'),'Failed/wrong model fold')
    pts=row['forecast']['rows'];require(len(pts)==fold.horizon,'Missing frozen path')
    for h,p in enumerate(pts,1):
        require(p['model']==selected and p['scenario_id']==fold.scenario_id and p['published_domain']==fold.category and p['origin']==fold.origin and p['horizon']==fold.horizon and p['horizon_day']==h and pd.Timestamp(p['date'])==sp.index_day(fold.origin+h),'Frozen path identity mismatch')
        stamp=pd.Timestamp(p['as_of_utc'])
        require(stamp.tzinfo is not None and stamp.utcoffset()==pd.Timedelta(0) and stamp.floor('us')==fe.end_of_day(sp.index_day(fold.origin)).floor('us'),'Wrong forecast as-of')
    p=numbers([p['prediction'] for p in pts]);require((p>=0).all(),'Negative forecast');return p

def aggregate_paths(actual,prediction):
    require(set(actual)==set(prediction)==set(fe.MEMBERS),'Both complete categories required; no support shrink')
    n={len(numbers(v)) for v in [*actual.values(),*prediction.values()]};require(len(n)==1,'Unequal group support')
    horizon=n.pop();require(horizon in (28,56),'Wrong horizon')
    a={**actual,'ALL_DOMAINS':sum(np.asarray(actual[c],dtype=float) for c in fe.MEMBERS)}
    p={**prediction,'ALL_DOMAINS':sum(np.asarray(prediction[c],dtype=float) for c in fe.MEMBERS)}
    output=[]
    for group in POLICY['groups']:
        require((numbers(a[group])>=0).all() and (numbers(p[group])>=0).all(),'Invalid aggregate values')
        for unit,y,point in [('daily',np.asarray(a[group]),np.asarray(p[group])),
            ('week',np.asarray(a[group]).reshape(-1,7).sum(axis=1),np.asarray(p[group]).reshape(-1,7).sum(axis=1))]:
            for position,(value,estimate) in enumerate(zip(y,point),1):
                output.append({'group':group,'unit':unit,'position':position,'actual':float(value),'point':float(estimate),'error':float(value-estimate)})
    return output

def dependence(errors):
    e=numbers(errors);K=len(e);detail={};limits=[]
    if K<POLICY['min_K_for_n_eff']:return {'K':K,'n_effective':None,'reason':'INSUFFICIENT_K_FOR_STABLE_ESTIMATE','series':{}}
    for name,x in [('signed_error',e),('absolute_error',np.abs(e))]:
        rho=[]
        for lag in range(1,min(POLICY['max_lag'],K//4)+1):
            a,b=x[:-lag],x[lag:]
            if np.var(a)<=1e-12 or np.var(b)<=1e-12:return {'K':K,'n_effective':None,'reason':'DEGENERATE_SERIES','series':detail}
            r=float(np.corrcoef(a,b)[0,1]);require(math.isfinite(r),'Invalid correlation');rho.append(r)
        neff=min(float(K),K/(1+2*sum(max(0,r) for r in rho)));limits.append(neff)
        detail[name]={'lags':list(range(1,len(rho)+1)),'rho':rho,'n_effective':neff}
    return {'K':K,'n_effective':min(limits),'reason':'HEURISTIC_NOT_INDEPENDENCE_PROOF','series':detail}

def coverage_ci(vectors):
    matrix=np.asarray(vectors,dtype=float)
    require(matrix.ndim==2 and len(matrix)>0 and np.isfinite(matrix).all() and np.isin(matrix,[0,1]).all(),'Invalid coverage origin vectors')
    K=len(matrix)
    if K<12:return {'lower':None,'upper':None,'status':'NOT_ESTIMABLE_INSUFFICIENT_ORIGIN_BLOCKS','K':K}
    if np.ptp(matrix,axis=0).max()==0:return {'lower':None,'upper':None,'status':'NOT_ESTIMABLE_DEGENERATE_COVERAGE','K':K}
    rng=np.random.default_rng(42);block=math.ceil(math.sqrt(K));values=[]
    for _ in range(500):
        starts=rng.integers(0,K,size=math.ceil(K/block));idx=np.concatenate([(start+np.arange(block))%K for start in starts])[:K]
        values.append(matrix[idx].mean(axis=0))
    bounds=np.quantile(values,[.025,.975],axis=0)
    return {'lower':bounds[0].tolist(),'upper':bounds[1].tolist(),'status':'DESCRIPTIVE_MOVING_BLOCK_BOOTSTRAP_NOT_INDEPENDENCE_PROOF','K':K,'block_length':block,'replicates':500}

def eligibility(K, n_effective, *, independence=False, credible_heldout=False, isolated=True):
    reasons=[]
    if K<12:reasons.append('K_BELOW_12')
    if n_effective is None:reasons.append('N_EFFECTIVE_UNKNOWN')
    elif not math.isfinite(n_effective) or not 10<=n_effective<=K:reasons.append('N_EFFECTIVE_BELOW_10_OR_INVALID')
    if not independence:reasons.append('INDEPENDENCE_STABILITY_NOT_ESTABLISHED')
    if not credible_heldout:reasons.append('CREDIBLE_HELDOUT_COVERAGE_CI_NOT_ESTABLISHED')
    if not isolated:reasons.append('SELECTION_CALIBRATION_REUSE')
    return reasons

def interval(point,errors,*,independence=False,credible_heldout=False,isolated=True):
    require(type(point) in (int,float) and math.isfinite(point) and point>=0,'Invalid point')
    if len(errors)==0:return {'point':point,'lower':None,'upper':None,'status':'UNAVAILABLE','interval_level':None,'target_level':.9,'K':0,'n_effective':None,'reasons':['NO_MATURE_CALIBRATION_RESIDUALS']}
    e=numbers(errors);d=dependence(e);K=len(e);rank=math.ceil((K+1)*.9)
    q=float(np.sort(np.abs(e))[rank-1]) if rank<=K else float(np.quantile(np.abs(e),.9,method='higher'))
    reasons=eligibility(K,d['n_effective'],independence=independence,credible_heldout=credible_heldout,isolated=isolated)
    if rank>K:reasons.append('FINITE_SAMPLE_90_PERCENT_RANK_UNAVAILABLE')
    status='EXPLORATORY' if reasons else 'CALIBRATED'
    return {'point':point,'lower':max(0,math.floor(point-q)),'upper':math.ceil(point+q),'status':status,
        'interval_level':.9 if status=='CALIBRATED' else None,'target_level':.9,'K':K,
        'n_effective':d['n_effective'],'dependence':d,'q':q,'rank':rank,'reasons':reasons}

def response(point,band,mode='prefer_calibrated'):
    require(mode in ('prefer_calibrated','require_calibrated'),'Unknown interval mode')
    require(type(point) in (int,float) and math.isfinite(point) and point>=0,'Invalid point')
    require(band['status'] in ('CALIBRATED','EXPLORATORY','UNAVAILABLE'),'Unknown interval status')
    if mode=='require_calibrated' and band['status']!='CALIBRATED':return {'http_status':409,'code':'INSUFFICIENT_CALIBRATION'}
    return {'http_status':200,'point':point,'interval':band}

def mature_errors(entries,origin,horizon):
    return [r['error'] for r in entries if r['origin']+horizon<=origin]

def run(root,recipe_path,output_path):
    root=Path(root);require(not Path(output_path).exists(),'OUTPUT_EXISTS_NO_OVERWRITE')
    recipe=load_recipe(root,recipe_path);document=json.loads((root/recipe['model_artifact']).read_text())
    selected=recipe['selection']['model'];calibration={};diagnostics=[]
    ledger=AsOfLedger(recipe['recipe_sha256']);pending={};timeline=[]
    for h,plan in sp.PROTOCOLS.items():
        timeline.append((plan.freeze,0,'freeze',h,plan.freeze))
        timeline.extend((o+h,1,'calibration',h,o) for o in plan.calibration)
        timeline.extend((o,2,'construct',h,o) for o in plan.diagnostic)
        timeline.extend((o+h,3,'diagnostic',h,o) for o in plan.diagnostic)
    for clock,_,action,horizon,origin in sorted(timeline):
        ledger.advance(clock);plan=sp.PROTOCOLS[horizon]
        if action=='freeze':
            ledger.freeze_horizon(horizon);continue
        if action=='construct':
            mature={key:[x for x in entries if x['origin']+horizon<=origin]
                    for key,entries in calibration.items() if key.startswith(f'H{horizon}:')}
            ledger.construct(horizon,origin,mature)
            points={cat:frozen_points(document,sp.Fold(horizon,'diagnostic',origin,cat),selected) for cat in fe.MEMBERS}
            # A zero placeholder supplies shapes only; no diagnostic labels are read here.
            dummy={cat:np.zeros(horizon) for cat in fe.MEMBERS};bands={}
            for x in aggregate_paths(dummy,points):
                key=f"H{horizon}:{x['group']}:{x['unit']}:{x['position']}"
                rows=mature.get(key,[]);band=interval(x['point'],[r['error'] for r in rows])
                bands[key]={'scope':key,'origin':origin,'horizon':horizon,**band,
                    'calibration_origin_max':max((r['origin'] for r in rows),default=None),
                    'constructed_as_of_index':clock}
            pending[(horizon,origin)]=(points,bands);continue
        actual={};points={}
        for cat in fe.MEMBERS:
            fold=sp.Fold(horizon,action,origin,cat)
            points[cat]=(frozen_points(document,fold,selected) if action=='calibration' else pending[(horizon,origin)][0][cat])
            actual[cat]=read_labels(root,fold,ledger)
        for x in aggregate_paths(actual,points):
            key=f"H{horizon}:{x['group']}:{x['unit']}:{x['position']}"
            if action=='calibration':
                calibration.setdefault(key,[]).append({'origin':origin,'error':x['error'],'max_label_index':clock})
            else:
                band=pending[(horizon,origin)][1][key]
                diagnostics.append({**band,'actual':x['actual'],
                    'covered':None if band['lower'] is None else bool(band['lower']<=x['actual']<=band['upper']),
                    'width':None if band['lower'] is None else band['upper']-band['lower'],'scored_as_of_index':clock})
        if action=='calibration' and origin==plan.calibration[-1]:
            own={k:v for k,v in calibration.items() if k.startswith(f'H{horizon}:')}
            ledger.events.append({'event':'CALIBRATION_COMPLETION_DECLARED','horizon':horizon,'knowledge_cutoff':clock,'evidence_digest':digest(own)})
    diagnostics.sort(key=lambda x:(x['horizon'],x['origin'],x['scope']))
    reports=[]
    for key,entries in sorted(calibration.items()):
        errors=[r['error'] for r in entries];band=interval(0.,errors);diag=[r for r in diagnostics if r['scope']==key]
        cover=[int(r['covered']) for r in diag if r['covered'] is not None]
        reports.append({'scope':key,'scope_type':'aggregate_series','K':len(entries),'n_raw':len(entries),
            'origin_count_not_multiplied_by_days_or_categories':len(entries),'n_effective':band['n_effective'],
            'dependence':band['dependence'],'q':band['q'],'status':band['status'],'reasons':band['reasons'],
            'calibration_coverage_in_sample':float(np.mean(np.abs(errors)<=band['q'])),
            'diagnostic_origins':len(diag),'diagnostic_coverage':float(np.mean(cover)) if cover else None,
            'diagnostic_mean_width':float(np.mean([r['width'] for r in diag])) if diag else None,
            'diagnostic_coverage_ci':coverage_ci(np.asarray(cover).reshape(-1,1)) if cover else {'status':'UNAVAILABLE'},
            'origins':[r['origin'] for r in entries]})
    load_recipe(root,recipe_path)
    context_path=root/CONTEXT
    context=json.loads(context_path.read_text()) if context_path.exists() else None
    result={'version':EXECUTION_VERSION,'recipe_sha256':recipe['recipe_sha256'],'selection':recipe['selection'],
        'calibration_residuals':calibration,'scope_reports':reports,'diagnostic_intervals':diagnostics,
        'access_events':{f'H{h}':[e for e in ledger.events if e['horizon']==h] for h in sp.PROTOCOLS},
        'global_access_events':ledger.events,'label_access_policy':'GLOBAL_CHRONOLOGICAL_AS_OF_V2',
        'provenance_context_sha256':context['context_sha256'] if context else None,
        'execution_source_hashes':context['execution_source_hashes'] if context else {},'source_hashes':recipe['source_hashes'],
        'counts':{'calibration_scopes':len(reports),'calibration_residuals':sum(map(len,calibration.values())),
            'diagnostic_intervals':len(diagnostics)},'final_test':'LOCKED','final_test_metrics':'DEFERRED_FINAL_TEST_LOCKED',
        'E214':'PASS_TUNING_SELECTION_FREEZE','E215':'PARTIAL_HELDOUT_FINAL_TEST_COMPONENT_DEFERRED',
        'calibration_diagnostic_shared_days':{'H28':82,'H56':82},'no_independent_holdout_claim':True,
        'synthetic_only':True,'calibration_independence':'NOT_ESTABLISHED','final_test_coverage_CI':'NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS',
        'model_training':'NOT_RUN','model_parameters_changed':False,'TASK208':'NOT_OPENED'}
    result['semantic_sha256']=digest(result);write_new(output_path,result);return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,default=Path.cwd())
    group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--freeze-only',action='store_true');group.add_argument('--run',action='store_true')
    parser.add_argument('--output-path',type=Path,help='New isolated output path;original output never overwritten')
    args=parser.parse_args();root=args.root.resolve()
    value=freeze(root,root/RECIPE) if args.freeze_only else run(root,root/RECIPE,args.output_path.resolve() if args.output_path else root/OUTPUT)
    print(json.dumps({'recipe_sha256':value.get('recipe_sha256'),'counts':value.get('counts'),'final_test':'LOCKED'}))
if __name__=='__main__':main()
