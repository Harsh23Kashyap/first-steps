from pathlib import Path
import json,hashlib,base64,re,gzip
ROOT=Path(__file__).resolve().parent;web=ROOT/'website';(web/'families').mkdir(exist_ok=True)
raw_path=ROOT/'results/study.json';raw=raw_path.read_bytes() if raw_path.exists() else gzip.decompress((ROOT/'results/study.json.gz').read_bytes())
r=json.loads(raw);inputs=json.loads((ROOT/'inputs/families.json').read_text());files=[]
for spec,family in zip(inputs['families'],r['families']):
 payload=(json.dumps({'schema':'first-steps-family-v1','input':spec,'result':family},separators=(',',':'))+'\n').encode();name='families/family-'+str(spec['id']).zfill(3)+'.json';(web/name).write_bytes(payload);files.append({'id':spec['id'],'path':name,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest(),'topology':spec['topology'],'reset_probability':spec['reset_probability'],'base_costs':spec['base_costs']})
index={'schema':'first-steps-index-v1','raw_sha256':hashlib.sha256(raw).hexdigest(),'input_sha256':r['input_sha256'],'protocol_sha256':r['protocol_sha256'],'summary':r['summary'],'families':files,'contexts':r['contexts']};payload=(json.dumps(index,separators=(',',':'))+'\n').encode();(web/'study.json').write_bytes(payload)
js_path=ROOT/'src/app.js' if (ROOT/'src/app.js').exists() else web/'app.js'
if js_path.exists():
 js=js_path.read_bytes();name='app.'+hashlib.sha256(js).hexdigest()[:16]+'.js'
 for f in web.glob('app.*.js'):f.unlink()
 (web/name).write_bytes(js);sri='sha384-'+base64.b64encode(hashlib.sha384(js).digest()).decode();html=(web/'index.html').read_text();html=re.sub(r'<meta name="study-sha256"[^>]*>','',html);html=html.replace('<title>','<meta name="study-sha256" content="'+hashlib.sha256(payload).hexdigest()+'"><title>');html=re.sub(r'<script src="app(?:\.[a-f0-9]+)?\.js"[^>]*></script>','<script src="'+name+'" integrity="'+sri+'" defer></script>',html);(web/'index.html').write_text(html)
print(json.dumps({'index_bytes':len(payload),'family_files':len(files),'family_bytes_range':[min(f['bytes'] for f in files),max(f['bytes'] for f in files)],'raw_sha256':index['raw_sha256']},indent=2))
