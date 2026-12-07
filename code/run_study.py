"""Exact authored chain study and bounded Algorithm-1 reimplementation."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import hashlib

ROOT=Path(__file__).resolve().parents[1]

def solve(matrix,rhs):
    rows=[list(row)+[rhs[i]] for i,row in enumerate(matrix)]
    n=len(rows)
    for c in range(n):
        pivot=next(i for i in range(c,n) if rows[i][c])
        rows[c],rows[pivot]=rows[pivot],rows[c]
        d=rows[c][c];rows[c]=[v/d for v in rows[c]]
        for i in range(n):
            if i!=c:
                d=rows[i][c];rows[i]=[a-d*b for a,b in zip(rows[i],rows[c])]
    return [row[-1] for row in rows]

def intersection(states,policy):
    rows=[states[k][policy[k]] for k in range(3)]
    matrix=[[row['q'][1]-int(k==1),row['q'][2]-int(k==2),F(-1)] for k,row in enumerate(rows)]
    x1,x2,gain=solve(matrix,[-row['cost'] for row in rows])
    return [F(0),x1,x2],gain

def greedy_at(states,x):
    return tuple(min(range(3),key=lambda a: states[k][a]['cost']+sum(states[k][a]['q'][j]*x[j] for j in range(3))-x[k]) for k in range(3))

def path(states,initial):
    policy=initial;x,g=intersection(states,policy)
    trace=[{'policy':policy,'potential':x,'gain':g}]
    seen={tuple(x)}
    for update in range(1,1001):
        policy=greedy_at(states,x);next_x,next_g=intersection(states,policy)
        trace.append({'policy':policy,'potential':next_x,'gain':next_g})
        if next_x==x:
            return {'initial_policy':initial,'trace':trace,'updates':update,'terminated':True,'returned_policy':policy,'gain':next_g}
        assert tuple(next_x) not in seen,'Repeated nonfixed projection'
        seen.add(tuple(next_x));x=next_x
    raise AssertionError('Algorithm-1 safety budget exceeded')

def forward(rows,initial,horizon):
    dist=list(initial);total=F(0);trajectory=[]
    for t in range(horizon):
        step=sum(dist[k]*rows[k]['cost'] for k in range(3));total+=step
        trajectory.append({'step':t,'distribution':dist,'expected_cost':step,'cumulative_cost':total})
        dist=[sum(dist[k]*rows[k]['q'][j] for k in range(3)) for j in range(3)]
    return total,dist,trajectory

def serialize(value):
    if isinstance(value,F):return str(value)
    if isinstance(value,(list,tuple)):return [serialize(v) for v in value]
    if isinstance(value,dict):return {k:serialize(v) for k,v in value.items()}
    return value

def main():
    seal=json.loads((ROOT/'analysis/prospective-seal.json').read_text())
    for n,h in seal['sha256'].items():assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h
    inputs=json.loads((ROOT/'inputs/families.json').read_text());output=[];contexts=[]
    policies=list(product(range(3),repeat=3));hmax=max(inputs['horizons'])
    for spec in inputs['families']:
        states=[[{'cost':F(row['cost']),'q':list(map(F,row['q']))} for row in choices] for choices in spec['states']]
        chains=[]
        for policy in policies:
            x,gain=intersection(states,policy)
            rows=[states[k][policy[k]] for k in range(3)]
            finite=[]
            for start in inputs['initial_distributions']:
                initial=list(map(F,start['p']));total,final,traj=forward(rows,initial,hmax)
                finite.append({'start':start['label'],'trajectory':traj,'final_distribution':final,'totals':{str(h):traj[h-1]['cumulative_cost'] for h in inputs['horizons']}})
            chains.append({'policy':policy,'gain':gain,'potential':x,'finite':finite})
        min_gain=min(c['gain'] for c in chains);optimal=[c for c in chains if c['gain']==min_gain]
        paths=[path(states,initial) for initial in policies]
        assert all(p['gain']==min_gain for p in paths)
        adaptive=[{'remaining':0,'values':[F(0)]*3,'actions':None}]
        for h in range(1,hmax+1):
            prev=adaptive[-1]['values'];values=[];actions=[]
            for k in range(3):
                opts=[row['cost']+sum(row['q'][j]*prev[j] for j in range(3)) for row in states[k]]
                a=min(range(3),key=lambda j:opts[j]);actions.append(a);values.append(opts[a])
            adaptive.append({'remaining':h,'values':values,'actions':actions})
        for h in inputs['horizons']:
            for si,start in enumerate(inputs['initial_distributions']):
                cost=lambda c:c['finite'][si]['totals'][str(h)]
                static=min(chains,key=cost);best_stationary=min(optimal,key=cost);worst_stationary=max(optimal,key=cost);greedy=chains[0]
                adaptive_cost=sum(F(start['p'][k])*adaptive[h]['values'][k] for k in range(3))
                context={'id':len(contexts)+1,'family':spec['id'],'horizon':h,'start':start['label'],'stationary_gain':min_gain,'stationary_optima':len(optimal),'stationary_best_policy':best_stationary['policy'],'stationary_best_total':cost(best_stationary),'stationary_worst_policy':worst_stationary['policy'],'stationary_worst_total':cost(worst_stationary),'static_best_policy':static['policy'],'static_best_total':cost(static),'greedy_policy':greedy['policy'],'greedy_total':cost(greedy),'adaptive_total':adaptive_cost,'stationary_regret':cost(best_stationary)-cost(static),'greedy_regret':cost(greedy)-cost(static),'adaptive_improvement':cost(static)-adaptive_cost}
                assert context['stationary_regret']>=0 and context['adaptive_improvement']>=0
                contexts.append(context)
        output.append({'id':spec['id'],'chains':chains,'stationary_gain':min_gain,'stationary_optimal_policies':[c['policy'] for c in optimal],'algorithm_paths':paths,'adaptive':adaptive})
    primary=[c for c in contexts if c['stationary_regret']>0];max_case=max(contexts,key=lambda c:c['stationary_regret'])
    summary={'families':len(output),'static_chains':sum(len(f['chains']) for f in output),'algorithm_paths':sum(len(f['algorithm_paths']) for f in output),'algorithm_failures':0,'max_algorithm_updates':max(p['updates'] for f in output for p in f['algorithm_paths']),'contexts':len(contexts),'positive_stationary_regret':len(primary),'families_with_stationary_regret':len({c['family'] for c in primary}),'adaptive_strict_improvements':sum(c['adaptive_improvement']>0 for c in contexts),'max_stationary_regret':max_case['stationary_regret'],'max_regret_context':max_case['id'],'by_horizon':{str(h):{'contexts':sum(c['horizon']==h for c in contexts),'positive_stationary_regret':sum(c['horizon']==h and c['stationary_regret']>0 for c in contexts)} for h in inputs['horizons']},'by_start':{s['label']:{'contexts':sum(c['start']==s['label'] for c in contexts),'positive_stationary_regret':sum(c['start']==s['label'] and c['stationary_regret']>0 for c in contexts)} for s in inputs['initial_distributions']}}
    document=serialize({'schema':'first-steps-study-v1','input_sha256':seal['sha256']['inputs/families.json'],'protocol_sha256':seal['sha256']['PROTOCOL.md'],'summary':summary,'families':output,'contexts':contexts})
    (ROOT/'results/study.json').write_text(json.dumps(document,indent=2)+'\n')
    print(json.dumps(document['summary'],indent=2))

if __name__=='__main__':main()
