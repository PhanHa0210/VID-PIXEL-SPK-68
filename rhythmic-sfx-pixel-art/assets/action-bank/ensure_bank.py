"""Restore the exact original 48-Foley bank from the pinned generator, manifest and SHA."""
from pathlib import Path
import argparse,hashlib,json,tempfile,shutil
from generate_foley import create
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(out,rows):
    return all((out/r['file']).is_file() and sha(out/r['file'])==r['sha256'] for r in rows)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    dest=a.out.resolve();expected=json.loads((HERE/'manifest.json').read_text());rows=expected['roles']
    assert len(rows)==48 and len({r['sha256'] for r in rows})==48
    if verify(dest,rows):print('Exact 48 Foley already available');return
    if dest.exists() and any(dest.iterdir()):raise SystemExit('Incomplete/nonmatching bank; restore into a new empty directory, do not overwrite.')
    with tempfile.TemporaryDirectory() as t:
        src=Path(t)/'wav';m=Path(t)/'manifest.json';create(src,m)
        assert json.loads(m.read_text())==expected and verify(src,rows),'Pinned bank SHA or generation environment mismatch'
        dest.mkdir(parents=True,exist_ok=True)
        for r in rows:shutil.copy2(src/r['file'],dest/r['file'])
    assert verify(dest,rows)
    print('Exact 48 Foley restored; 48 SHA256 match manifest')
if __name__=='__main__':main()
