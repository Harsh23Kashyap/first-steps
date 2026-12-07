"""Known-answer zero/constant-cost controls for the runner's forward and path code."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import json
from run_study import forward,path
ROOT=Path(__file__).resolve().parents[1]
i=json.loads((ROOT/'inputs/families.json').read_text());count=paths=0
for family in i['families']:
 for constant in [F(0),F(3,2)]:
  states=[[{'cost':constant,'q':list(map(F,r['q']))} for r in choices] for choices in family['states']]
  for policy in product(range(3),repeat=3):
   result=path(states,policy);assert result['updates']==1 and result['gain']==constant and result['returned_policy']==(0,0,0);paths+=1
   rows=[states[k][policy[k]] for k in range(3)]
   for start in i['initial_distributions']:
    _,_,trace=forward(rows,list(map(F,start['p'])),32)
    for h in i['horizons']:assert trace[h-1]['cumulative_cost']==h*constant;count+=1
record={'constant_costs':['0','3/2'],'families':54,'initialized_paths':paths,'finite_cost_checks':count,'all_exact_known_answers':True,'scope':'Auxiliary frozen-form constant/zero-cost controls, separate from primary cohort'}
(ROOT/'analysis/constant-controls.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
