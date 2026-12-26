"""Restore exact V11 into a new local work directory using verified stock assets only."""
from pathlib import Path
import argparse,json,hashlib,shutil,subprocess,sys
HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def copy_checked(src,dst,expected):
    if not src.is_file() or sha(src)!=expected:raise SystemExit(f'Dependency missing or mismatched: {src}')
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--repo',type=Path,default=HERE.parents[3]);a=ap.parse_args()
    dest=a.out.resolve();repo=a.repo.resolve()
    if dest.exists() and any(dest.iterdir()):raise SystemExit('Choose an empty output directory (source remains untouched).')
    dest.mkdir(parents=True,exist_ok=True)
    d=json.loads((HERE/'dependencies.json').read_text())
    for r in d['files']:copy_checked(HERE/r['path'],dest/r['path'],r['sha256'])
    # Git stores exact original Foley generator + manifest; the private Library
    # overlay also contains the full WAV bank. In a source checkout lacking
    # WAVs, restore into the work area (never silently modify canonical assets).
    foley=[r for r in d['dependencies'] if r['path'].startswith('audio/assets/action-bank/wav/')]
    tmpbank=dest/'_generated_foley'
    if any(not (repo/r['repo_path']).is_file() for r in foley):
        bank=repo/'rhythmic-sfx-pixel-art/assets/action-bank'
        subprocess.run([sys.executable,str(bank/'ensure_bank.py'),'--out',str(tmpbank)],check=True)
    for r in d['dependencies']:
        src=repo/r['repo_path']
        if not src.is_file() and r['path'].startswith('audio/assets/action-bank/wav/'):src=tmpbank/Path(r['path']).name
        copy_checked(src,dest/r['path'],r['sha256'])
    if tmpbank.is_dir():shutil.rmtree(tmpbank)
    tmp=dest/'_generated_seed'
    subprocess.run([sys.executable,str(repo/d['seed_generator']),'--out',str(tmp),'--seed',str(d['original_seed']),'--music-only'],check=True)
    for n,h in d['generated_stems'].items():copy_checked(tmp/str(d['original_seed'])/Path(n).name,dest/n,h)
    shutil.rmtree(tmp)
    subprocess.run([sys.executable,str(dest/'render_base.py')],cwd=dest,check=True)
    if sha(dest/'world-v5.png')!=d['generated_world']:raise SystemExit('Generated world SHA mismatch')
    for n in ['dependencies.json','approved-qa.json','verify.py','provenance.json']:
        shutil.copy2(HERE/n,dest/n)
    print('RESTORE PASS: exact project-source + stock hashes + original four stems and world')
if __name__=='__main__':main()
