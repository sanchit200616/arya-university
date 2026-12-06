#!/usr/bin/env python3
"""Layered Arya University verification runner; skipped checks are never passes."""
from __future__ import annotations
import argparse, datetime as dt, html, json, os, shutil, subprocess, sys, time, uuid
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BACKEND=ROOT/'backend'; FRONTEND=ROOT/'frontend'

def check(name, category, cmd=None, cwd=ROOT, env=None, timeout=300, skip=None):
    item={'name':name,'category':category,'command':cmd or [],'status':'SKIPPED' if skip else 'NOT RUN','duration_seconds':0,'exit_code':None,'summary':skip or '', 'output':''}
    if skip: return item
    t=time.monotonic()
    try:
        p=subprocess.run(cmd,cwd=cwd,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
        item.update(exit_code=p.returncode,status='PASSED' if p.returncode==0 else 'FAILED',summary='Command completed' if p.returncode==0 else f'Exit code {p.returncode}',output=p.stdout[-25000:])
    except subprocess.TimeoutExpired as e:
        out=e.stdout or ''; out=out.decode('utf8','replace') if isinstance(out,bytes) else out
        item.update(status='TIMED OUT',summary=f'Exceeded {timeout}s timeout',output=out[-25000:])
    except FileNotFoundError as e: item.update(status='SKIPPED',summary=f'Executable unavailable: {e}')
    except Exception as e: item.update(status='FAILED',summary=f'{type(e).__name__}: {e}')
    item['duration_seconds']=round(time.monotonic()-t,2); return item

def junit_counts(path):
    if not path.exists(): return {}
    try:
        root=ET.parse(path).getroot(); suites=[root] if root.tag=='testsuite' else list(root.iter('testsuite'))
        d={k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')}
        d['passed']=max(0,d['tests']-d['failures']-d['errors']-d['skipped']); return d
    except Exception:return {}

def write_checkpoint(out, results, backend=None, final=False):
    """Persist a durable report after every completed check, not only at exit."""
    counts={'passed':sum(x['status']=='PASSED' for x in results),
            'failed':sum(x['status']=='FAILED' for x in results),
            'timed_out':sum(x['status']=='TIMED OUT' for x in results),
            'skipped':sum(x['status']=='SKIPPED' for x in results),
            'not_run':sum(x['status']=='NOT RUN' for x in results)}
    report={'project':'Arya University Public Demonstration Edition',
            'generated_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
            'state':'FINAL' if final else 'IN_PROGRESS',
            'summary':counts,'backend_test_counts':backend or {},'results':results,
            'note':'Skipped and timed-out checks are not passes. An IN_PROGRESS report is a checkpoint, not a complete run.'}
    tmp=out/'report.json.tmp'
    tmp.write_text(json.dumps(report,indent=2),encoding='utf8'); tmp.replace(out/'report.json')
    rows=''.join(f"<tr><td>{html.escape(x['category'])}</td><td>{html.escape(x['name'])}</td><td>{x['status']}</td><td>{x['duration_seconds']}s</td><td>{html.escape(x['summary'])}</td></tr>" for x in results)
    page=f"<!doctype html><meta charset='utf-8'><title>Arya University Test Report</title><h1>Arya University — Test Report ({report['state']})</h1><p>{report['generated_at_utc']}</p><pre>{html.escape(json.dumps(counts,indent=2))}</pre><table><tr><th>Category</th><th>Check</th><th>Status</th><th>Duration</th><th>Details</th></tr>{rows}</table><p>Skipped and timed-out checks are not passes.</p>"
    (out/'report.html').write_text(page,encoding='utf8')
    md=['# Arya University — Comprehensive Test Report', '', f"State: **{report['state']}**", f"Generated: {report['generated_at_utc']}", '', f"Summary: `{counts}`", '', '| Category | Check | Status | Duration |', '|---|---|---:|---:|']+[f"| {x['category']} | {x['name']} | **{x['status']}** | {x['duration_seconds']}s |" for x in results]
    (out/'report.md').write_text('\n'.join(md)+'\n',encoding='utf8')
    return report

class CheckpointList(list):
    def __init__(self, out): super().__init__(); self.out=out
    def append(self, item):
        super().append(item); write_checkpoint(self.out, self)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--backend-timeout',type=int,default=900); ap.add_argument('--e2e-timeout',type=int,default=300); ap.add_argument('--skip-backend',action='store_true'); ap.add_argument('--skip-e2e',action='store_true'); ap.add_argument('--skip-docker',action='store_true'); ap.add_argument('--skip-security-tools',action='store_true'); a=ap.parse_args()
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'); out=ROOT/'test-reports'/stamp; out.mkdir(parents=True,exist_ok=True); py=sys.executable; results=CheckpointList(out)
    benv=os.environ.copy(); benv.setdefault('DATABASE_URL',f"sqlite:///{(out/'backend-tests.db').as_posix()}"); benv.setdefault('AUTO_CREATE_SCHEMA','true')
    results.append(check('Python compilation','static',[py,'-m','compileall','-q','app','migrations'],BACKEND,benv))
    junit=out/'backend-junit.xml'
    if a.skip_backend: results.append(check('Complete backend pytest suite','backend',skip='Skipped by option'))
    else: results.append(check('Complete backend pytest suite','backend',[py,'-m','pytest','-q',f'--junitxml={junit}'],BACKEND,benv,a.backend_timeout))
    backend=junit_counts(junit)
    results.append(check('Frontend syntax','frontend',['node','--check','app.js'],FRONTEND))
    results.append(check('Frontend unit and contract tests','frontend',['node','--test','test_runner.mjs'],FRONTEND,timeout=300))
    results.append(check('Frontend production build','frontend',['node','build.mjs'],FRONTEND,timeout=300))
    menv=os.environ.copy(); menv.update(DATABASE_URL=f"sqlite:///{(out/'migration.db').as_posix()}",AUTO_CREATE_SCHEMA='false')
    results.append(check('Clean Alembic migration to head','database',[py,'-m','alembic','upgrade','head'],BACKEND,menv,180))
    if a.skip_e2e: results.append(check('Playwright browser journeys','browser',skip='Skipped by option'))
    elif not (FRONTEND/'node_modules'/'@playwright'/'test').exists(): results.append(check('Playwright browser journeys','browser',skip='Playwright not installed; run npm ci and npx playwright install chromium'))
    else: results.append(check('Playwright browser journeys','browser',['npm','run','test:e2e'],FRONTEND,timeout=a.e2e_timeout))
    if a.skip_docker: results.append(check('Docker Compose config','deployment',skip='Skipped by option'))
    elif shutil.which('docker'): results.append(check('Docker Compose config','deployment',['docker','compose','config','--quiet'],ROOT,timeout=60))
    else: results.append(check('Docker Compose config','deployment',skip='Docker CLI unavailable'))
    if a.skip_security_tools:
        for n in ('Bandit static analysis','pip-audit dependency audit'): results.append(check(n,'security',skip='Skipped by option'))
    else:
        results.append(check('Bandit static analysis','security',['bandit','-q','-r','app'],BACKEND,timeout=180) if shutil.which('bandit') else check('Bandit static analysis','security',skip='Install bandit'))
        results.append(check('pip-audit dependency audit','security',['pip-audit','-r','requirements.txt'],BACKEND,timeout=240) if shutil.which('pip-audit') else check('pip-audit dependency audit','security',skip='Install pip-audit'))
    pg=os.environ.get('TEST_POSTGRES_URL')
    if pg:
        penv=os.environ.copy(); penv.update(DATABASE_URL=pg,AUTO_CREATE_SCHEMA='false'); results.append(check('PostgreSQL migration integration','database',[py,'-m','alembic','upgrade','head'],BACKEND,penv,180))
    else: results.append(check('PostgreSQL migration integration','database',skip='Set TEST_POSTGRES_URL to a disposable PostgreSQL database'))
    senv=benv.copy(); senv['DATABASE_URL']=f"sqlite:///{(out/'api-smoke.db').as_posix()}"
    results.append(check('Live API smoke journey','integration',[py,'scripts/full_system_test.py'],BACKEND,senv,120))
    report=write_checkpoint(out, results, backend, final=True)
    counts=report['summary']
    print('Reports:',out); print('Summary:',counts); print('Backend:',backend)
    return 1 if counts['failed'] or counts['timed_out'] else 0
if __name__=='__main__': raise SystemExit(main())
