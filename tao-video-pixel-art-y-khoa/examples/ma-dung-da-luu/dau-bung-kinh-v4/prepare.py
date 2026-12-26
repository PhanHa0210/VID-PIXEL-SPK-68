"""Restore the approved V4 source into a new directory from a local canonical checkout."""
from pathlib import Path
import argparse,json,hashlib,shutil
HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('destination',type=Path)
    ap.add_argument('--repo-root',type=Path,default=HERE.parents[3])
    a=ap.parse_args();dest=a.destination.resolve();repo=a.repo_root.resolve()
    if dest.exists() and any(dest.iterdir()):raise SystemExit('Destination must be empty; do not overwrite an existing render.')
    manifest=json.loads((HERE/'dependencies.json').read_text())
    found=[]
    for d in manifest['dependencies']:
        src=(repo/d['repo_path']) if 'repo_path' in d else (HERE/d['archive_path'])
        if not src.is_file():raise SystemExit(f'Missing exact dependency: {src}')
        if sha(src)!=d['sha256'] or ('git_blob_sha1'in d and blob(src)!=d['git_blob_sha1']):
            raise SystemExit(f'Dependency SHA mismatch: {src}. Recover the pinned canonical blob, do not replace it.')
        found.append((src,dest/d['path']))
    dest.mkdir(parents=True,exist_ok=True)
    for src,dst in found:
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    shutil.copy2(HERE/'dependencies.json',dest/'dependencies.json')
    print('RESTORE PASS:',len(found),'files, all SHA256 checked, canonical git blob hashes checked; no network.')
if __name__=='__main__':main()
