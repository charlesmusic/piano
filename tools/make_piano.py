"""Salamander Grand Piano V3(CC BY 3.0, Alexander Holm) 녹음으로 piano-*.bin 만들기
npm @audio-samples/piano-velocity6, 12 를 풀어 둔 폴더가 필요하다.
사용: python3 -I make_piano.py <출력파일> <ogg 폴더> <세기 번호>
파일 구조: 머리말 길이(4바이트, 리틀엔디언) + JSON [[미디번호, 바이트수], ...] + mp3들"""
import sys,json,struct,subprocess,numpy as np
out,src,ly=sys.argv[1:];SR=44100
N={'C':0,'D#':3,'F#':6,'A':9}
notes=sorted((12*(o+1)+p,f'{n}{o}') for n,p in N.items() for o in range(9) if 21<=12*(o+1)+p<=108)
def ff(*a,data=None):return subprocess.run(['ffmpeg','-v','error',*a],input=data,stdout=subprocess.PIPE,check=True).stdout
clips=[]
for m,name in notes:
    x=np.frombuffer(ff('-i',f'{src}/{name}v{ly}.ogg','-ar',str(SR),'-ac','2','-f','f32le','-'),'<f4').reshape(-1,2)
    a=abs(x).max(1);pk=a[:SR].max();on=int(np.argmax(a>pk*.03))
    x=x[max(0,on-132):]                       # 소리 시작 3ms 전부터
    n=min(len(x),int(SR*float(np.interp(m,[21,48,72,108],[9,7,4.5,2]))))
    x=x[:n].copy();f=int(n*.35);x[-f:]*=np.linspace(1,0,f)[:,None]**2
    clips.append((m,x,pk));print(name,m,'onset ms',round(on/SR*1000,1),'peak',round(float(pk),3),'sec',round(n/SR,1))
# 음마다 들쭉날쭉한 크기를 이웃 음에 맞춰 고르게 하고, 가운데 음역이 -17dB가 되게 한다
lv=np.array([10*np.log10((x[:int(SR*.35)]**2).mean()) for _,x,_ in clips])
sm=np.array([lv[max(0,i-3):i+4].mean() if 2<i<len(lv)-3 else np.polyval(np.polyfit(range(7),lv[:7] if i<3 else lv[-7:],1),i if i<3 else i-len(lv)+7) for i in range(len(lv))])
mid=np.mean([v for (m,_,_),v in zip(clips,sm) if 48<=m<=84])
ks=10**((sm-lv-17-mid)/20);print('dB',np.round(sm-lv,1),'max',max(p*k for (_,_,p),k in zip(clips,ks)))
head=[];body=b''
for (m,x,_),k in zip(clips,ks):
    b=ff('-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','128k','-f','mp3','-',data=np.clip(x*k,-.99,.99).astype('<f4').tobytes())
    head.append([m,len(b)]);body+=b
h=json.dumps(head).encode();open(out,'wb').write(struct.pack('<I',len(h))+h+body)
print('bytes',len(body))
