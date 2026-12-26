import tempfile,hashlib,json,wave
from pathlib import Path
import numpy as np
from generate_foley import create,SR
with tempfile.TemporaryDirectory() as temp:
 p=Path(temp);a=create(p/'a',p/'a.json');b=create(p/'b',p/'b.json')
 assert a==b and len(a)==48 and len({x['sha256'] for x in a})==48
 for m in a:
  q=p/'a'/m['file']
  assert hashlib.sha256(q.read_bytes()).hexdigest()==m['sha256']
  assert -.001<m['dc']<.001 and -27<m['peak_dbfs']<-2 and m['rms_dbfs']>-55
  assert 0<=m['onset_sample']<m['duration_samples']//2
  with wave.open(str(q)) as w:
   assert w.getframerate()==SR and w.getsampwidth()==2 and w.getnchannels()==1
   x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2');assert len(x)==m['duration_samples'] and x[0]==x[-1]==0
 for i in range(0,len(a),2):
  assert a[i]['duration_samples']!=a[i+1]['duration_samples'] and a[i]['peak_dbfs']<a[i+1]['peak_dbfs']
 print('PASS: 48 unique/checksum-reproducible WAVs, PCM16/mono/48k, durations/headroom/fades/DC and variant contrast')
