#!/usr/bin/env python3
"""Run a bounded GROMACS benchmark in the pre-existing Docker image."""
import argparse, datetime as dt, hashlib, json, os, pathlib, re, subprocess, time, uuid


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def parse_yaml(path):
    try:
        import yaml
    except ImportError as e:
        raise SystemExit('PyYAML must be available in the invoking Python environment; no packages are installed by this tool.') from e
    with open(path) as f: return yaml.safe_load(f)


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('config'); a=ap.parse_args(); c=parse_yaml(a.config)
    root=pathlib.Path(__file__).resolve().parents[1]; system=c['system']; sd=root/system
    if not re.fullmatch(r'BC(?:400|600|800)/c[1-8]',system) or not (sd/'topol.tpr').is_file(): raise SystemExit('system must identify an available BC{400,600,800}/c{1..8} topol.tpr')
    steps=int(c.get('steps',5000)); threads=int(c.get('threads',4)); gpu=bool(c.get('gpu',True)); pme=c.get('pme','cpu')
    if steps<1 or threads<1 or pme not in ('cpu','gpu'): raise SystemExit('invalid steps, threads, or pme')
    runid=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
    out=root/c.get('output_root','results/benchmark')/system.replace('/','_')/runid; out.mkdir(parents=True)
    docker=['docker','run','--rm','--network','research-mlflow_default','-v',f'{root}:/work/repo:ro','-v',f'{out}:/work/out','-w','/work/out']
    cmd=docker+[c.get('image','lemon-balm-corrosion-reproducibility:latest'),'bash','-lc',
        f"gmx mdrun -s /work/repo/{system}/topol.tpr -deffnm run -nsteps {steps} -ntmpi 1 -ntomp {threads} -pin {'on' if c.get('pin',True) else 'off'} -pme {pme} {'-nb gpu' if gpu else '-nb cpu'} -cpi run.cpt -append"]
    start=time.monotonic(); status='completed'; rc=0
    try: p=subprocess.run(cmd,check=False); rc=p.returncode; status='completed' if rc==0 else ('interrupted' if rc in (130,143,-2,-15) else 'failed')
    except KeyboardInterrupt: status='interrupted'; rc=130
    wall=time.monotonic()-start
    log=out/'run.log'; steps_done=None
    if log.exists():
        m=list(re.finditer(r' step\s+(\d+)',log.read_text(errors='ignore'))); steps_done=int(m[-1].group(1)) if m else None
    try:
        g=subprocess.run(['docker','run','--rm',c.get('image','lemon-balm-corrosion-reproducibility:latest'),'gmx','--version'],capture_output=True,text=True,timeout=30); version=(g.stdout+g.stderr)[:2000]
    except Exception as e: version=str(e)
    meta={'run_id':runid,'system':system,'status':status,'exit_code':rc,'wall_seconds':wall,'completed_steps':steps_done,'requested':{'steps':steps,'threads':threads,'gpu':gpu,'pin':c.get('pin',True),'pme':pme},'effective_runtime':{'gmx_command':cmd[-1],'container_image':c.get('image'),'gmx_version':version},'input_sha256':{str(x.relative_to(root)):sha(x) for x in [sd/'topol.tpr',sd/'system.top',sd/'eq_sys.gro',sd/'mdout.mdp']},'git_revision':subprocess.run(['git','-C',str(root),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip(),'started_utc':runid[:16]}
    (out/'metadata.json').write_text(json.dumps(meta,indent=2))
    try:
        import mlflow
        mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI','http://research-mlflow-mlflow-1:5000')); mlflow.set_experiment('zz-biochar-benchmark')
        with mlflow.start_run(run_name=runid):
            mlflow.log_params({'system':system,'requested_steps':steps,'threads':threads,'gpu':gpu,'pin':c.get('pin',True),'pme':pme,'git_revision':meta['git_revision']})
            mlflow.log_metrics({'wall_seconds':wall,'completed_steps':steps_done or 0})
            mlflow.set_tag('status',status); mlflow.log_artifact(str(out/'metadata.json'))
    except Exception as e: print(f'MLflow logging failed: {e}')
    print(out); raise SystemExit(rc)
if __name__=='__main__': main()
