"""Decode and check every frame and the AAC track. Run after assemble-district.ps1."""
from pathlib import Path
import json,subprocess,hashlib
import numpy as np
folder=Path(__file__).resolve().parent/'district-cut'
def probe(p):
 data=subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)])
 return json.loads(data)['streams']
path=folder/'the-rumbling.mp4'
v,a=probe(path)
assert v['codec_name']=='h264' and (v['width'],v['height'])==(1920,1080)
assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000'
assert v['r_frame_rate']=='24/1' and int(v['nb_frames'])==2162
assert a['duration_ts']==4324000 and abs(float(a['duration'])-float(v['duration']))<.00002
edges=[0,84,126,192,282,384,468,588,684,792,864,1128,1188,1290,1392,1500,1584,1668,1776,1866,1944,2034,2162]
for j,(x,y) in enumerate(zip(edges,edges[1:])):
 st=probe(folder/'reels'/('%02d.mp4'%j))[0]
 assert int(st['nb_frames'])==y-x,(j,x,y,st['nb_frames'])
 assert (st['width'],st['height'])==(1920,1080)
pts=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts','-of','json',str(path)])
assert sorted(int(p['pts']) for p in json.loads(pts)['packets'])==[512*i for i in range(2162)]
cmd=['ffmpeg','-v','error','-xerror','-i',str(path)]
video=subprocess.check_output(cmd+['-map','0:v','-vf','scale=160:90:flags=area,format=gray','-f','rawvideo','-'])
frames=np.frombuffer(video,np.uint8).reshape(2162,90,160)
lum=frames.mean(axis=(1,2))
assert lum[0]<2 and lum[-1]<2 and lum[16:-31].min()>8
change=np.abs(np.diff(frames.astype('i2'),axis=0)).mean((1,2))
still=np.where(change[2:-4]<.01)[0]+3
assert not len(still),still
jumps=sorted(range(2,2161),key=lambda f:-change[f-1])[:40]
print('Largest changes away from cuts',[(f,round(float(change[f-1]),2)) for f in jumps if f not in edges+[960,1056,1446]][:8])
pcm=np.frombuffer(subprocess.check_output(cmd+['-map','0:a','-f','f32le','-']),'<f4').reshape(-1,2)
assert len(pcm)>=4324000 and np.isfinite(pcm).all()
rms=np.sqrt((pcm[:4324000]**2).mean(0))
assert np.all(rms>.01)
summary=dict(file=path.name,bytes=path.stat().st_size,sha256=hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),
             width=1920,height=1080,frames=len(frames),fps=24,seconds=float(v['duration']),reels=len(edges)-1,
             samples_per_channel=a['duration_ts'],audio_seconds=float(a['duration']),audio_rms=rms.tolist(),audio_peak=float(np.abs(pcm).max()),
             luma_min_without_fades=float(lum[16:-31].min()),frozen_frames=still.tolist())
print(summary,flush=True)
(folder/'verification.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
