'use strict';
const $=id=>document.getElementById(id), esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let index,family,context,current=801,view='desk',page=0,timer=null,request=0;
const cache=new Map(),source={paper:'https://arxiv.org/abs/2405.06831v1',repository:'https://github.com/Harsh23Kashyap/first-steps'};
function number(v){const [n,d='1']=String(v).split('/');return Number(n)/Number(d);}
function positive(v){return BigInt(String(v).split('/')[0])>0n;}
function display(v){return number(v).toFixed(4);}
function policyLabel(p){return p.map((a,k)=>'S'+k+': '+['stay','move','jump'][a]).join(' · ');}
function key(p){return p.join(',');}
function chain(p){return family.result.chains.find(c=>key(c.policy)===key(p));}
function finite(p){return chain(p).finite.find(f=>f.start===context.start);}
function stop(){clearInterval(timer);timer=null;$('play').textContent='Play once';}
async function digest(bytes){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');}
async function verified(url,hash){const r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('Request returned HTTP '+r.status);const bytes=await r.arrayBuffer();if(await digest(bytes)!==hash)throw Error('Saved data checksum mismatch');return JSON.parse(new TextDecoder().decode(bytes));}
async function open(value,update=true,force=false){
 stop();const sequence=++request;
 const valid=/^\d+$/.test(String(value))&&Number(value)>=1&&Number(value)<=1296;
 $('invalid').hidden=valid;$('panels').hidden=true;$('export').disabled=true;$('family-error').hidden=true;
 if(!valid){$('invalid').textContent='Enter a whole-number context from 1 to 1296. Previous results are hidden until a valid context is opened.';return;}
 current=Number(value);const chosen=index.contexts[current-1],entry=index.families[chosen.family-1];$('context-id').value=current;$('status').textContent='Loading and verifying family '+chosen.family+'…';
 try{
  if(force)cache.delete(chosen.family);
  let loaded=cache.get(chosen.family);
  if(!loaded){loaded=await verified(entry.path,entry.sha256);if(loaded.schema!=='first-steps-family-v1'||loaded.input.id!==chosen.family||loaded.result.id!==chosen.family||loaded.result.chains.length!==27)throw Error('Saved family schema is invalid');cache.set(chosen.family,loaded);}
  if(sequence!==request)return;
  family=loaded;context=chosen;$('horizon').value=String(context.horizon);$('start').value=context.start;$('panels').hidden=false;$('export').disabled=false;
  render();show(view);$('status').textContent='Context '+current+' loaded from saved exact results. No chain simulation or model ran in the browser.';
  if(update){const u=new URL(location.href);u.searchParams.set('case',current);history.replaceState(null,'',u);}
 }catch(error){if(sequence!==request)return;$('status').textContent='Family unavailable.';$('family-error-copy').textContent=error.message+'. Retry to request a fresh copy.';$('family-error').hidden=false;}
}
function rolePolicy(role){return role==='stationary'?context.stationary_best_policy:role==='finite'?context.static_best_policy:context.greedy_policy;}
function chart(){
 const h=context.horizon,step=Number($('step').value),roles=['stationary','finite','greedy'];
 const curves=roles.map(role=>[0,...finite(rolePolicy(role)).trajectory.slice(0,h).map(p=>number(p.cumulative_cost))]);
 const max=Math.max(1,...curves.flat()),top=Math.ceil(max/5)*5,x=t=>66+t/h*506,y=v=>242-v/top*216;
 let svg='<svg viewBox="0 0 600 300" aria-hidden="true">';
 for(let k=0;k<=4;k++){const value=k*top/4;svg+='<line class="grid" x1="66" x2="572" y1="'+y(value)+'" y2="'+y(value)+'"/><text x="55" y="'+(y(value)+4)+'" text-anchor="end">'+value.toFixed(value%1?1:0)+'</text>';}
 for(const t of new Set([0,Math.ceil(h/2),h]))svg+='<text x="'+x(t)+'" y="267" text-anchor="middle">'+t+'</text>';
 roles.forEach((role,i)=>{svg+='<polyline class="'+role+'-line" points="'+curves[i].map((v,t)=>x(t)+','+y(v)).join(' ')+'"/>';});
 svg+='<line class="cursor" x1="'+x(step)+'" x2="'+x(step)+'" y1="18" y2="242"/><text x="320" y="293" text-anchor="middle">Steps completed</text></svg>';$('chart').innerHTML=svg;
 $('step-output').textContent=String(step);
 $('step-table').innerHTML='<table><caption>After '+step+' steps. Equal curves overlap.</caption><thead><tr><th scope="col">Fixed choice</th><th scope="col">Exact cumulative cost</th><th scope="col">Decimal</th></tr></thead><tbody>'+roles.map(role=>{const v=finite(rolePolicy(role)).trajectory[step-1].cumulative_cost;return '<tr><th scope="row">'+({'stationary':'Steady-state','finite':'Finite fixed','greedy':'Immediate-cost'}[role])+'</th><td>'+esc(v)+'</td><td>'+display(v)+'</td></tr>';}).join('')+'</tbody></table>';
}
function render(){
 const c=context,input=family.input;
 $('family-label').textContent='Family '+input.id+' / '+input.topology+' / reset '+input.reset_probability;
 $('context-title').textContent='Context '+current+' · first '+c.horizon+' steps';
 $('family-caption').textContent=(c.start==='uniform'?'Uniform initial distribution':'Initial state '+c.start.slice(-1))+' · state base costs ['+input.base_costs.join(', ')+'] · '+c.stationary_optima+' steady-state optimal chain'+(c.stationary_optima===1?'':'s');
 $('step').max=String(c.horizon);$('step').value=String(c.horizon);chart();
 const rows=[['Steady-state choice',c.stationary_best_total,policyLabel(c.stationary_best_policy)],['Finite fixed choice',c.static_best_total,policyLabel(c.static_best_policy)],['Immediate-cost choice',c.greedy_total,policyLabel(c.greedy_policy)],['Adaptive control',c.adaptive_total,'Actions may change with remaining time']];
 $('cost-receipt').innerHTML=rows.map(([label,value,note])=>'<div class="receipt-row"><span>'+label+'</span><strong title="Exact: '+esc(value)+'">'+display(value)+'</strong><small>'+esc(note)+'</small></div>').join('');
 $('consequence').innerHTML=positive(c.stationary_regret)?'<strong>'+display(c.stationary_regret)+' extra expected cost</strong><br>The best steady-state chain costs more over this horizon. Exact total regret: '+esc(c.stationary_regret)+'.':'<strong>The fixed objectives agree on cost.</strong><br>The best steady-state choice ties the finite fixed optimum for this start and horizon.';
 $('bias-note').textContent='Steady-state gain: '+c.stationary_gain+' per step. Best/worst finite totals within its optimal set: '+c.stationary_best_total+' / '+c.stationary_worst_total+'. These are costs in authored generic units, not measured bits.';
 renderChain();
 $('candidates').innerHTML='<table><thead><tr><th scope="col">Action tuple</th><th scope="col">Steady-state gain</th><th scope="col">Finite total</th><th scope="col">Steady-state optimal</th></tr></thead><tbody>'+family.result.chains.map(ch=>{const f=ch.finite.find(s=>s.start===c.start);return '<tr><th scope="row">'+ch.policy.join(' · ')+'</th><td>'+esc(ch.gain)+'</td><td>'+esc(f.totals[c.horizon])+'</td><td>'+(ch.gain===family.result.stationary_gain?'Yes':'No')+'</td></tr>';}).join('')+'</tbody></table>';
 $('initial-policy').innerHTML=family.result.algorithm_paths.map(p=>'<option value="'+key(p.initial_policy)+'">'+p.initial_policy.join(' · ')+'</option>').join('');resetPath();
}
function renderChain(){
 const p=rolePolicy($('chain-role').value),ch=chain(p);
 $('chain-table').innerHTML='<table><thead><tr><th scope="col">State / action</th><th scope="col">Cost before transition</th><th scope="col">To S0</th><th scope="col">To S1</th><th scope="col">To S2</th></tr></thead><tbody>'+p.map((a,k)=>{const r=family.input.states[k][a];return '<tr><th scope="row">S'+k+' / '+r.label+'</th><td>'+esc(r.cost)+'</td>'+r.q.map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>';}).join('')+'</tbody></table>';
 $('chain-note').textContent='Selected actions ['+p.join(', ')+']; stationary gain '+ch.gain+'; normalized potential ['+ch.potential.join(', ')+']. Positive return probability to state 0 guarantees a unique recurrent class; some states can be transient.';
}
function activePath(){return family.result.algorithm_paths.find(p=>key(p.initial_policy)===$('initial-policy').value);}
function resetPath(){stop();const p=activePath();$('iteration').max=String(p.trace.length-1);$('iteration').value='0';renderIteration();}
function renderIteration(){
 const path=activePath(),step=Number($('iteration').value),row=path.trace[step];
 $('iteration-receipt').innerHTML='<div class="iteration-note"><div><p>Iteration '+step+' of '+path.updates+'</p><strong>'+esc(row.gain)+'</strong><p>Stationary gain</p></div><div><p>Selected action tuple ['+row.policy.join(', ')+']</p><p>Potential ['+row.potential.join(', ')+']</p><p>'+(step===path.updates?'Projected potential unchanged: fixed point.':'Next: choose the lowest hyperplane of each type.')+'</p></div></div>';
 $('trace-table').innerHTML='<table><thead><tr><th scope="col">Iteration</th><th scope="col">Selected actions</th><th scope="col">Potential x1</th><th scope="col">Potential x2</th><th scope="col">Gain</th></tr></thead><tbody>'+path.trace.map((r,j)=>'<tr class="'+(j===step?'trace-selected':'')+'"><th scope="row">'+j+'</th><td>'+r.policy.join(' · ')+'</td><td>'+esc(r.potential[1])+'</td><td>'+esc(r.potential[2])+'</td><td>'+esc(r.gain)+'</td></tr>').join('')+'</tbody></table>';
 $('next-iteration').disabled=step===path.updates;
}
function filtered(){const h=$('filter-horizon').value,outcome=$('filter-outcome').value,q=$('search').value.trim().toLowerCase();return index.contexts.filter(c=>{const f=index.families[c.family-1];return (h==='all'||c.horizon===Number(h))&&(!q||(c.id+' '+c.family+' '+f.topology+' '+f.reset_probability).toLowerCase().includes(q))&&(outcome==='all'||outcome==='regret'&&positive(c.stationary_regret)||outcome==='tie'&&!positive(c.stationary_regret)||outcome==='adaptive'&&positive(c.adaptive_improvement));});}
function census(){const rows=filtered(),pages=Math.max(1,Math.ceil(rows.length/12));page=Math.min(page,pages-1);$('census-count').textContent=rows.length+' of 1,296 contexts match. Regret is total expected cost in authored units.';$('page-count').textContent='Page '+(page+1)+' / '+pages;$('previous-page').disabled=page===0;$('next-page').disabled=page===pages-1;$('export-census').disabled=!rows.length;
 $('census-table').innerHTML=rows.length?'<table><thead><tr><th scope="col">Context</th><th scope="col">Family</th><th scope="col">Horizon / start</th><th scope="col">Steady-state total</th><th scope="col">Finite fixed total</th><th scope="col">Regret</th><th scope="col">Adaptive total</th></tr></thead><tbody>'+rows.slice(page*12,page*12+12).map(c=>'<tr><td><button data-open="'+c.id+'">'+c.id+'</button></td><td>'+c.family+' / '+index.families[c.family-1].topology+'</td><td>'+c.horizon+' / '+c.start+'</td><td>'+display(c.stationary_best_total)+'</td><td>'+display(c.static_best_total)+'</td><td>'+display(c.stationary_regret)+'</td><td>'+display(c.adaptive_total)+'</td></tr>').join('')+'</tbody></table>':'<p class="empty">No saved contexts match. Clear filters to restore the cohort.</p>';
}
function show(next){stop();view=next;for(const v of ['desk','algorithm','census','methods'])$(v+'-view').hidden=v!==next;document.querySelectorAll('[data-view]').forEach(b=>{if(b.dataset.view===next)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});if(next==='census')census();}
function download(name,text,type){const url=URL.createObjectURL(new Blob([text],{type})),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);$('status').textContent='Export prepared: '+name+'.';}
async function load(){
 $('workspace').hidden=true;$('load-error').hidden=true;$('status').textContent='Loading and verifying saved fieldbook…';
 try{index=await verified('study.json',document.querySelector('meta[name="study-sha256"]').content);if(index.schema!=='first-steps-index-v1'||index.contexts.length!==1296||index.families.length!==54)throw Error('Saved index schema is invalid');$('workspace').hidden=false;$('hashes').textContent='Raw uncompressed study SHA-256: '+index.raw_sha256+'; protocol: '+index.protocol_sha256+'; inputs: '+index.input_sha256+'. Each family derivative has its own SHA-256 in the index, checked before parsing. Selected exports contain exact source records and have a distinct whole-file hash. The complete raw study is also provided as a losslessly compressed file in the repository.';await open(new URL(location.href).searchParams.get('case')||801,false);}
 catch(error){$('status').textContent='Fieldbook unavailable.';$('load-error-copy').textContent=error.message+'. Retry to request a fresh copy.';$('load-error').hidden=false;}
}
$('retry-load').addEventListener('click',load);$('retry-family').addEventListener('click',()=>open(current,false,true));$('open-context').addEventListener('click',()=>open($('context-id').value));$('context-id').addEventListener('keydown',e=>{if(e.key==='Enter')open(e.target.value);});
for(const id of ['horizon','start'])$(id).addEventListener('change',()=>{if(!context)return;const chosen=index.contexts.find(c=>c.family===context.family&&c.horizon===Number($('horizon').value)&&c.start===$('start').value);open(chosen.id);});
$('step').addEventListener('input',chart);$('chain-role').addEventListener('change',renderChain);$('initial-policy').addEventListener('change',resetPath);$('iteration').addEventListener('input',()=>{stop();renderIteration();});$('next-iteration').addEventListener('click',()=>{stop();$('iteration').value=String(Math.min(activePath().updates,Number($('iteration').value)+1));renderIteration();});
$('play').addEventListener('click',()=>{if(timer){stop();return;}if(matchMedia('(prefers-reduced-motion: reduce)').matches){$('next-iteration').click();return;}$('iteration').value='0';renderIteration();$('play').textContent='Pause';timer=setInterval(()=>{const next=Number($('iteration').value)+1;if(next>activePath().updates){stop();return;}$('iteration').value=String(next);renderIteration();},900);});
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>show(b.dataset.view)));
for(const id of ['filter-horizon','filter-outcome','search'])$(id).addEventListener(id==='search'?'input':'change',()=>{page=0;census();});$('clear').addEventListener('click',()=>{$('filter-horizon').value='all';$('filter-outcome').value='all';$('search').value='';page=0;census();});$('previous-page').addEventListener('click',()=>{page--;census();});$('next-page').addEventListener('click',()=>{page++;census();});
$('census-table').addEventListener('click',async e=>{const b=e.target.closest('[data-open]');if(b){await open(b.dataset.open);show('desk');}});
$('export').addEventListener('click',()=>download('first-steps-context-'+current+'.json',JSON.stringify({schema:'first-steps-export-v1',kind:'saved exact generic Markov-chain study; not AIFV code trees',context,family,source,raw_sha256:index.raw_sha256,input_sha256:index.input_sha256,protocol_sha256:index.protocol_sha256,family_sha256:index.families[context.family-1].sha256},null,2)+'\n','application/json'));
$('export-census').addEventListener('click',()=>{const rows=[['context','family','horizon','start','stationary_total','finite_fixed_total','stationary_regret','adaptive_total']];for(const c of filtered())rows.push([c.id,c.family,c.horizon,c.start,c.stationary_best_total,c.static_best_total,c.stationary_regret,c.adaptive_total]);download('first-steps-census.csv',rows.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\n')+'\n','text/csv');});
load();
