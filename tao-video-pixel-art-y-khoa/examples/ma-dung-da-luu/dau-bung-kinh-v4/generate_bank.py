"""Regenerate independent original music stems and dry Foley from the exact approved source.

No network, no external samples, no imported episode side effects. Extracts only
the original named synthesis functions from the checked audio_new.py, to avoid
maintaining two divergent generators.
"""
import argparse,ast,hashlib,json,wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
HERE=Path(__file__).resolve().parent
DEFAULT_SEEDS=(684271,684277,684289)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--seed',action='append',type=int,help='Original procedural seed; repeat for multiple. Default: 3 approved seed choices.')
    ap.add_argument('--effects-only',action='store_true')
    ap.add_argument('--music-only',action='store_true')
    a=ap.parse_args()
    if a.music_only and a.effects_only:raise SystemExit('Select at most one of --music-only / --effects-only.')
    out=a.out.resolve()
    if out.exists() and any(out.iterdir()):raise SystemExit('Output must be empty (will not overwrite an existing bank).')
    dep=json.loads((HERE/'dependencies.json').read_text())
    src=HERE/'audio_new.py';exp=next(x['sha256'] for x in dep['dependencies'] if x['path']=='audio_new.py')
    if sha(src)!=exp:raise SystemExit('Approved audio generator SHA mismatch.')
    tree=ast.parse(src.read_text(),filename=str(src))
    names={'wav','lp','add','tone','generate','fx'}
    chosen=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
    if {x.name for x in chosen}!=names:raise SystemExit('Missing expected exact functions.')
    out.mkdir(parents=True,exist_ok=True)
    timeline=json.loads((HERE/'timeline_audio.json').read_text())
    bank=json.loads((HERE/'source/new-audio/MANIFEST.json').read_text())['files']
    ns={'np':np,'wave':wave,'json':json,'Path':Path,'butter':butter,'sosfilt':sosfilt,
        'P':HERE,'D':out,'SR':48000,'L':614400,'GAINS':timeline['gains']}
    exec(compile(ast.Module(body=chosen,type_ignores=[]),str(src),'exec'),ns)
    seeds=a.seed if a.seed is not None else list(DEFAULT_SEEDS)
    if not a.effects_only:
        for seed in seeds:
            if seed<0:raise SystemExit('Seed must be nonnegative.')
            ns['generate'](seed)
    if not a.music_only:
        files=sorted({Path(c['source']).name for c in timeline['cues']})
        for file in files:
            kind,idx=Path(file).stem.rsplit('-',1)
            x=ns['fx'](kind,int(idx));ns['wav'](out/file,np.repeat(x[:,None],2,axis=1))
    records={}
    for p in sorted(out.rglob('*.wav')):
        rel=str(p.relative_to(out));lookup='source/new-audio/'+rel
        expected=bank.get(lookup,{}).get('sha256');actual=sha(p)
        if expected is not None and actual!=expected:raise SystemExit(f'Regenerated asset SHA mismatch: {rel}. Verify Python/numerical library environment.')
        records[rel]={'sha256':actual,'matches_approved_original':expected==actual}
    (out/'REGENERATED-MANIFEST.json').write_text(json.dumps({'original':True,'sample_rate':48000,'seeds':seeds if not a.effects_only else [],'files':records},indent=2))
    print('BANK:',len(records),'WAV; exact approved WAVs',sum(r['matches_approved_original'] for r in records.values()))
if __name__=='__main__':main()
