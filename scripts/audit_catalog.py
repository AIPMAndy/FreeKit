#!/usr/bin/env python3
"""Compare public GitHub listings to the curated catalog; never auto-publish."""
import json, os, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXCLUDED={'aipmandy','aipmandy.github.io','freekit'}
def eligible(r):
 return (r.get('owner',{}).get('login','').lower()=='aipmandy' and r.get('private') is False and r.get('visibility')=='public' and r.get('fork') is False and r.get('archived') is False and r.get('name','').lower() not in EXCLUDED)
def compare(repos, catalog):
 actual={r['name'].lower():r['name'] for r in repos if eligible(r)}
 known={r['name'].lower():r['name'] for r in catalog if not r.get('source_path')}
 return {'new_candidates':sorted(actual[n] for n in actual.keys()-known.keys()),'no_longer_eligible_or_missing':sorted(known[n] for n in known.keys()-actual.keys()),'matched':len(actual.keys()&known.keys()),'eligible':len(actual),'action':'Review candidates and removals manually before publishing. No catalog file was modified.'}
def fetch():
 out=[]
 for page in range(1,101):
  req=urllib.request.Request(f'https://api.github.com/users/AIPMAndy/repos?type=owner&per_page=100&page={page}',headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'FreeKit-catalog-audit'})
  # Public data only; no token needed and no private endpoint is used.
  with urllib.request.urlopen(req,timeout=15) as res: batch=json.load(res)
  if not isinstance(batch,list):raise RuntimeError('Unexpected GitHub response')
  out.extend(batch)
  if len(batch)<100:return out
 raise RuntimeError('Pagination cap reached; do not treat partial results as complete')
if __name__=='__main__':
 import sys
 repos=json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else fetch()
 print(json.dumps(compare(repos,json.loads((ROOT/'projects.json').read_text())),ensure_ascii=False,indent=2))
