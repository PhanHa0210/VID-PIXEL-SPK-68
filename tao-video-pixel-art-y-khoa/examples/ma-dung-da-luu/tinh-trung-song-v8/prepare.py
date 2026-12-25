#!/usr/bin/env python3
"""Materialize exact approved V8 renderer + assets from an existing local checkout.
No remote downloads, no model or audio synthesis, and no modification of base assets.
"""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json, shutil

HERE=Path(__file__).resolve().parent

def within(base, rel):
    p=(base/rel).resolve()
    if Path(rel).is_absolute() or not p.is_relative_to(base):
        raise ValueError(f'Unsafe path: {rel}')
    return p

def prepare(out, repo):
    out=out.resolve(); repo=repo.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit('Destination must be empty/new')
    if out.is_relative_to(HERE):
        raise SystemExit('Use a separate output folder outside the archive')
    m=json.loads((HERE/'dependencies.json').read_text())
    plan=[]
    for item in m['dependencies']:
        source=within(repo,item['repo_path']) if 'repo_path' in item else within(HERE,item['archive_path'])
        target=within(out,item['path'])
        if not source.is_file() or sha256(source.read_bytes()).hexdigest()!=item['sha256']:
            raise SystemExit(f"Missing/different dependency: {source} (expected {item['sha256']})")
        plan.append((source,target))
    for source,target in plan:
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    print(f'Prepared {len(plan)} files with verified SHA-256: {out}')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    p.add_argument('--repo-root',type=Path,default=HERE.parents[3],help='Existing local repo checkout')
    a=p.parse_args();prepare(a.destination,a.repo_root)
