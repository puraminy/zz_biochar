#!/usr/bin/env python3
"""Container-side bounded GROMACS benchmark and inventory extraction."""
import argparse, csv, datetime as dt, hashlib, json, os, pathlib, re, subprocess, time, uuid
import yaml
ROOT=pathlib.Path('/work/repo'); OUT=pathlib.Path('/work/results')

def sha(p):
 h=hashlib.sha256(p.read_bytes()).hexdigest(); return h

def mdp(path):
 d={}
 for line in path.read_text(errors='replace').splitlines():
  line=line.split(';',1)[0].strip()
  if '=' in line:
   k,v=line.split('=',1); d[k.strip().lower()]=v.strip()
 return d

def extract(system):
 p=ROOT/system; top=(p/'system.top').read_text(errors='replace'); m=mdp(p/'mdout.mdp'); gro=(p/'eq_sys.gro').read_text().splitlines(); atom_count=int(gro[1]); box=[float(x) for x in gro[-1].split()];
 molecules={}
 in_mols=False
 for line in top.splitlines():
  s=line.split(';',1)[0].strip()
  if s.lower()=='[ molecules ]': in_mols=True; continue
  if s.startswith('['): in_mols=False
  if in_mols and s:
   x=s.split()
   if len(x)>=2:
    try: molecules[x[0]]=int(x[1])
    except ValueError: pass
 ads=[(k,v) for k,v in molecules.items() if k not in ('SOL','NA','CL','K','CA','MG') and not re.fullmatch(r'(?:NA|CL|K|CA|MG)',k,re.I)]
 # System-specific biochar name is the .itp stem included by TOP; do not infer identity from residue labels.
 includes=re.findall(r'^\s*#include\s+["<]([^">]+)',top,re.M)
 biochar=next((pathlib.PurePosixPath(x).stem for x in includes if re.search(r'(?:400C|600C|800C)',x)),None)
 def val(key, cast=float):
  try:return cast(m[key])
  except (KeyError,ValueError):return None
 t=val('dt'); n=val('nsteps',int)
 # Volume for three orthogonal vectors; for triclinic boxes use determinant of vector matrix.
 volume=None
 if len(box)>=9: volume=abs(box[0]*(box[4]*box[8]-box[5]*box[7])-box[1]*(box[3]*box[8]-box[5]*box[6])+box[2]*(box[3]*box[7]-box[4]*box[6]))
 elif len(box)==3: volume=box[0]*box[1]*box[2]
 try:
  dump=subprocess.run(['gmx','dump','-s',str(p/'topol.tpr')],capture_output=True,text=True,timeout=60).stdout
  vers=re.search(r'GROMACS version:\s*(.+)',dump)
  tpr_version=vers.group(1).strip() if vers else None
 except Exception: dump=''; tpr_version=None
 refs=sorted(set(pathlib.Path(x).name for x in includes))
 return {'system':system,'biochar_model':biochar,'atom_count':atom_count,'molecular_composition':molecules,'adsorbate_molecule_count':sum(v for k,v in ads),'water_molecule_count':molecules.get('SOL'),'box_vectors_nm':box,'box_volume_nm3_calculated':volume,'temperature_K_source':val('ref_t'),'pressure_bar_source':val('ref_p'),'timestep_ps_source':t,'steps_source':n,'duration_ns_calculated':t*n/1000 if t is not None and n is not None else None,'output_frequencies_source':{k:m.get(k) for k in ('nstxout','nstvout','nstfout','nstlog','nstenergy','nstxout-compressed')},'force_field_references_source':refs,'gromacs_input_version':tpr_version,'checksums_sha256':{f:sha(p/f) for f in ('eq_sys.gro','system.top','mdout.mdp','topol.tpr')},'unresolved':['adsorbate identity/protonation mapping absent from topology molecule-name metadata; verify against primary methods']}

def inventory():
 records=[extract(f'BC{t}/c{c}') for t in (400,600,800) for c in range(1,9)]
 OUT.mkdir(parents=True,exist_ok=True); (OUT/'inventory.json').write_text(json.dumps(records,indent=2))
 with (OUT/'inventory.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=records[0].keys()); w.writeheader(); w.writerows({**r,'molecular_composition':json.dumps(r['molecular_composition']),'box_vectors_nm':json.dumps(r['box_vectors_nm']),'output_frequencies_source':json.dumps(r['output_frequencies_source']),'force_field_references_source':json.dumps(r['force_field_references_source']),'checksums_sha256':json.dumps(r['checksums_sha256']),'unresolved':json.dumps(r['unresolved'])} for r in records)
 print(OUT/'inventory.csv'); print(OUT/'inventory.json')

def benchmark(cfg):
 c=yaml.safe_load(pathlib.Path(cfg).read_text()); sys=c['system']; p=ROOT/sys; runid=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]; out=OUT/'benchmark'/sys.replace('/','_')/runid; out.mkdir(parents=True)
 steps=int(c.get('steps',5000)); threads=int(c['threads']); pin=c.get('pin',True); gpu=bool(c.get('gpu',True)); pme='cpu'
 cmd=['gmx','mdrun','-s',str(p/'topol.tpr'),'-deffnm',str(out/'run'),'-nsteps',str(steps),'-ntmpi','1','-ntomp',str(threads),'-pin','on' if pin else 'off','-pme',pme,'-nb','gpu' if gpu else 'cpu','-maxh','0.2']
 start=time.monotonic(); rc=None; status='failed'
 try:
  with (out/'run.stdout.log').open('w') as log: rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT).returncode
  status='completed' if rc==0 else 'failed'
 except KeyboardInterrupt: rc=130; status='interrupted'
 wall=time.monotonic()-start; text=(out/'run.stdout.log').read_text(errors='replace') if (out/'run.stdout.log').exists() else ''
 steps_done=[int(x) for x in re.findall(r'^?\s*Step\s+(\d+)',text,re.M)]; m=re.findall(r'Performance:\s*([\d.]+)\s*ns/day',text)
 meta={'run_id':runid,'system':sys,'status':status,'exit_code':rc,'wall_seconds':wall,'completed_steps':steps_done[-1] if steps_done else None,'performance_ns_day':float(m[-1]) if m else None,'requested':{'steps':steps,'threads':threads,'gpu':gpu,'pin':pin,'pme':'cpu','automatic_pme_tuning':True},'effective_runtime':{'command':cmd,'gmx_version':subprocess.run(['gmx','--version'],capture_output=True,text=True).stdout.splitlines()[:8],'runtime_log_excerpt':text[-4000:]},'input_sha256':{f:sha(p/f) for f in ('topol.tpr','system.top','eq_sys.gro','mdout.mdp')},'git_revision':subprocess.run(['git','-C',str(ROOT),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()}
 (out/'metadata.json').write_text(json.dumps(meta,indent=2))
 import mlflow
 mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI','http://research-mlflow-mlflow-1:5000')); mlflow.set_experiment('zz-biochar-benchmark')
 with mlflow.start_run(run_name=runid):
  mlflow.log_params({'system':sys,'requested_steps':steps,'threads':threads,'gpu':gpu,'pin':pin,'pme':'cpu','automatic_pme_tuning':True,'git_revision':meta['git_revision']}); mlflow.log_metrics({'wall_seconds':wall,'completed_steps':meta['completed_steps'] or 0}); mlflow.set_tag('status',status); mlflow.log_artifact(str(out/'metadata.json'))
 print(out); return 0 if status=='completed' else (rc or 1)

if __name__=='__main__':
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='action',required=True); sub.add_parser('inventory'); b=sub.add_parser('benchmark'); b.add_argument('config'); a=ap.parse_args()
 if a.action=='inventory': inventory()
 else: raise SystemExit(benchmark(a.config))
