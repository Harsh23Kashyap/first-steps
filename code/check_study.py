"""Independent tree-theorem, matrix-power and backward-cost validation."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from copy import deepcopy
import hashlib,json,time,gzip
ROOT=Path(__file__).resolve().parents[1]

def load_results():
    path=ROOT/'results/study.json'
    raw=path.read_bytes() if path.exists() else gzip.decompress((ROOT/'results/study.json.gz').read_bytes())
    return json.loads(raw),hashlib.sha256(raw).hexdigest()

def matmul(a,b):
    return [[sum((a[i][k]*b[k][j] for k in range(3)),F(0)) for j in range(3)] for i in range(3)]

def tree_stationary(q):
    weights=[]
    for root in range(3):
        other=[i for i in range(3) if i!=root];total=F(0)
        for dests in product(*[[j for j in range(3) if j!=i] for i in other]):
            parent=dict(zip(other,dests));valid=True
            for i in other:
                seen=set();v=i
                while v!=root:
                    if v in seen:valid=False;break
                    seen.add(v);v=parent[v]
                if not valid:break
            if valid:total+=q[other[0]][dests[0]]*q[other[1]][dests[1]]
        weights.append(total)
    assert sum(weights)>0
    return [w/sum(weights) for w in weights]

def verify(doc):
    inputs=json.loads((ROOT/'inputs/families.json').read_text());seal=json.loads((ROOT/'analysis/prospective-seal.json').read_text())
    for name,expected in seal['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    assert doc['input_sha256']==seal['sha256']['inputs/families.json'] and doc['protocol_sha256']==seal['sha256']['PROTOCOL.md']
    assert len(doc['families'])==54 and len(doc['contexts'])==1296
    metrics={'chains':0,'paths':0,'static_trajectory_points':0,'telescoping_checks':0,'bellman_states':0,'contexts':0}
    computed_contexts=[];max_updates=0
    for spec,family in zip(inputs['families'],doc['families']):
        assert spec['id']==family['id']
        states=[[{'cost':F(r['cost']),'q':list(map(F,r['q']))} for r in choices] for choices in spec['states']]
        for choices in states:
            for row in choices:assert row['cost']>=0 and row['q'][0]>0 and min(row['q'])>=0 and sum(row['q'])==1
        policies=list(product(range(3),repeat=3));assert len(family['chains'])==27
        chains={}
        for policy,saved in zip(policies,family['chains']):
            assert list(policy)==saved['policy'];q=[states[k][policy[k]]['q'] for k in range(3)];cost=[states[k][policy[k]]['cost'] for k in range(3)]
            pi=tree_stationary(q);assert sum(pi)==1 and min(pi)>=0
            assert [sum(pi[k]*q[k][j] for k in range(3)) for j in range(3)]==pi
            gain=sum(pi[k]*cost[k] for k in range(3));assert F(saved['gain'])==gain
            potential=list(map(F,saved['potential']));assert potential[0]==0
            assert all(cost[k]+sum(q[k][j]*potential[j] for j in range(3))-potential[k]==gain for k in range(3))
            values=[[F(0)]*3]
            for h in range(1,33):values.append([cost[k]+sum(q[k][j]*values[-1][j] for j in range(3)) for k in range(3)])
            powers={0:[[F(i==j) for j in range(3)] for i in range(3)],1:q}
            def power(t):
                if t not in powers:
                    half=power(t//2);v=matmul(half,half);powers[t]=matmul(v,q) if t%2 else v
                return powers[t]
            totals={}
            for start,finite in zip(inputs['initial_distributions'],saved['finite']):
                assert finite['start']==start['label'];initial=list(map(F,start['p']));assert len(finite['trajectory'])==32
                for t,point in enumerate(finite['trajectory']):
                    assert point['step']==t
                    pt=power(t);dist=[sum(initial[k]*pt[k][j] for k in range(3)) for j in range(3)]
                    assert list(map(F,point['distribution']))==dist
                    assert F(point['expected_cost'])==sum(dist[k]*cost[k] for k in range(3))
                    total=sum(initial[k]*values[t+1][k] for k in range(3));assert F(point['cumulative_cost'])==total
                    metrics['static_trajectory_points']+=1
                end=power(32);final=[sum(initial[k]*end[k][j] for k in range(3)) for j in range(3)]
                assert list(map(F,finite['final_distribution']))==final
                for h in inputs['horizons']:
                    total=sum(initial[k]*values[h][k] for k in range(3));assert F(finite['totals'][str(h)])==total
                    end=power(h);final=[sum(initial[k]*end[k][j] for k in range(3)) for j in range(3)]
                    assert total==h*gain+sum(initial[k]*potential[k] for k in range(3))-sum(final[k]*potential[k] for k in range(3))
                    totals[h,start['label']]=total;metrics['telescoping_checks']+=1
            chains[policy]={'gain':gain,'totals':totals,'potential':potential};metrics['chains']+=1
        optimum=min(c['gain'] for c in chains.values());opts=[a for a in policies if chains[a]['gain']==optimum]
        assert F(family['stationary_gain'])==optimum and family['stationary_optimal_policies']==list(map(list,opts))
        assert len(family['algorithm_paths'])==27
        for initial,path in zip(policies,family['algorithm_paths']):
            assert path['initial_policy']==list(initial) and path['terminated']
            trace=path['trace'];assert len(trace)==path['updates']+1 and 1<=path['updates']<=1000
            assert trace[0]['policy']==list(initial)
            for t,entry in enumerate(trace):
                policy=tuple(entry['policy']);assert policy in chains
                assert entry['potential']==list(map(str,chains[policy]['potential'])) and F(entry['gain'])==chains[policy]['gain']
                if t:
                    old=list(map(F,trace[t-1]['potential']))
                    expected=[min(range(3),key=lambda a:states[k][a]['cost']+sum(states[k][a]['q'][j]*old[j] for j in range(3))-old[k]) for k in range(3)]
                    assert entry['policy']==expected and F(entry['gain'])<=F(trace[t-1]['gain'])
                    assert (entry['potential']==trace[t-1]['potential'])==(t==len(trace)-1)
            assert path['returned_policy']==trace[-1]['policy'] and F(path['gain'])==optimum
            metrics['paths']+=1;max_updates=max(max_updates,path['updates'])
        adaptive=[[F(0)]*3];assert family['adaptive'][0]=={'remaining':0,'values':['0']*3,'actions':None}
        for h in range(1,33):
            v=[];actions=[]
            for k in range(3):
                alternatives=[row['cost']+sum(row['q'][j]*adaptive[h-1][j] for j in range(3)) for row in states[k]]
                best=min(range(3),key=lambda a:alternatives[a]);actions.append(best);v.append(alternatives[best]);metrics['bellman_states']+=1
            assert family['adaptive'][h]=={'remaining':h,'values':list(map(str,v)),'actions':actions};adaptive.append(v)
        for h in inputs['horizons']:
            for start in inputs['initial_distributions']:
                key=h,start['label'];best=min(policies,key=lambda a:chains[a]['totals'][key]);stationary=min(opts,key=lambda a:chains[a]['totals'][key]);worst=max(opts,key=lambda a:chains[a]['totals'][key]);greedy=(0,0,0)
                total=lambda a:chains[a]['totals'][key]
                adaptive_cost=sum(F(start['p'][k])*adaptive[h][k] for k in range(3))
                r={'id':len(computed_contexts)+1,'family':spec['id'],'horizon':h,'start':start['label'],'stationary_gain':str(optimum),'stationary_optima':len(opts),'stationary_best_policy':list(stationary),'stationary_best_total':str(total(stationary)),'stationary_worst_policy':list(worst),'stationary_worst_total':str(total(worst)),'static_best_policy':list(best),'static_best_total':str(total(best)),'greedy_policy':list(greedy),'greedy_total':str(total(greedy)),'adaptive_total':str(adaptive_cost),'stationary_regret':str(total(stationary)-total(best)),'greedy_regret':str(total(greedy)-total(best)),'adaptive_improvement':str(total(best)-adaptive_cost)}
                assert F(r['stationary_regret'])>=0 and F(r['adaptive_improvement'])>=0
                if h==1:assert total(best)==total(greedy)==adaptive_cost
                assert doc['contexts'][len(computed_contexts)]==r
                computed_contexts.append(r);metrics['contexts']+=1
    positive=[c for c in computed_contexts if F(c['stationary_regret'])>0];maximum=max(computed_contexts,key=lambda c:F(c['stationary_regret']))
    summary={'families':54,'static_chains':1458,'algorithm_paths':1458,'algorithm_failures':0,'max_algorithm_updates':max_updates,'contexts':1296,'positive_stationary_regret':len(positive),'families_with_stationary_regret':len({c['family'] for c in positive}),'adaptive_strict_improvements':sum(F(c['adaptive_improvement'])>0 for c in computed_contexts),'max_stationary_regret':maximum['stationary_regret'],'max_regret_context':maximum['id'],'by_horizon':{str(h):{'contexts':sum(c['horizon']==h for c in computed_contexts),'positive_stationary_regret':sum(c['horizon']==h and F(c['stationary_regret'])>0 for c in computed_contexts)} for h in inputs['horizons']},'by_start':{s['label']:{'contexts':sum(c['start']==s['label'] for c in computed_contexts),'positive_stationary_regret':sum(c['start']==s['label'] and F(c['stationary_regret'])>0 for c in computed_contexts)} for s in inputs['initial_distributions']}}
    assert doc['summary']==summary
    return metrics

def main():
    start=time.perf_counter();data,raw_hash=load_results();metrics=verify(data)
    mutations=[]
    for name in ['stationary_gain','finite_cost','algorithm_choice','adaptive_choice']:
        mutant=deepcopy(data);family=mutant['families'][0]
        if name=='stationary_gain':family['chains'][0]['gain']='999'
        elif name=='finite_cost':family['chains'][0]['finite'][0]['totals']['1']='999'
        elif name=='algorithm_choice':family['algorithm_paths'][0]['trace'][1]['policy'][0]=(family['algorithm_paths'][0]['trace'][1]['policy'][0]+1)%3
        else:family['adaptive'][1]['actions'][0]=1
        try:verify(mutant)
        except AssertionError:mutations.append({'mutation':name,'rejected':True})
        else:raise AssertionError('Unrejected mutation '+name)
    report={'checks':metrics,'corruptions':mutations,'raw_sha256':raw_hash,'elapsed_seconds':time.perf_counter()-start,'method':'Tree-theorem stationary probabilities, recursive matrix powers, backward static values, Bellman and exact path certificates; no runner import'}
    (ROOT/'analysis/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
