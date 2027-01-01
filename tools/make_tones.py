"""EP와 스트링 녹음으로 ep-*.bin, strings-*.bin 만들기 (파일 구조는 make_piano.py와 같고, 반복 구간이 있으면 [음, 바이트, 시작초, 끝초])
사용: python3 -I make_tones.py ep <출력> <jRhodes3d-st 폴더> <세기들, 앞쪽 우선: 2 또는 5,4>
      python3 -I make_tones.py strings <출력> <VSCO-2-CE/Strings 폴더>
EP: jRhodes3d, Jeffrey Learman, CC BY 4.0 / 스트링: VSCO 2 Community Edition, Versilian Studios, CC0"""
import sys,json,struct,subprocess,glob,os,numpy as np
kind,out,src=sys.argv[1:4];SR=44100
def ff(*a,data=None):return subprocess.run(['ffmpeg','-v','error',*a],input=data,stdout=subprocess.PIPE,check=True).stdout
def load(f):return np.frombuffer(ff('-i',f,'-ar',str(SR),'-ac','2','-f','f32le','-'),'<f4').reshape(-1,2).astype(float)
def db(x):return 10*np.log10((x**2).mean())
def even(lv):
    """이웃 음과 크기를 고르게: 2차 곡선에 맞춘 값과의 차이"""
    i=np.arange(len(lv));return np.polyval(np.polyfit(i,lv,2),i)-lv
clips=[]
if kind=='ep':
    for m in (29,35,40,45,50,55,59,62,65,71,76,81,86,91,96):
        f=next(g[0] for v in sys.argv[4].split(',') if (g:=glob.glob(f'{src}/A_{m:03d}__*_{v}-ST.flac')))
        x=load(f);a=abs(x).max(1);on=int(np.argmax(a>a[:SR].max()*.03));x=x[max(0,on-88):]
        n=min(len(x),int(SR*np.interp(m,[29,60,96],[9,7,2.5])));x=x[:n].copy();k=int(n*.35);x[-k:]*=np.linspace(1,0,k)[:,None]**2
        clips.append([m,x,None,os.path.basename(f)])
    lv=np.array([db(x[:int(SR*.35)]) for _,x,_,_ in clips]);fix=even(lv)-17-np.mean([v for (m,*_),v in zip(clips,lv+even(lv)) if 45<=m<=86])
else:
    C=lambda n:f'{src}/Cello Section/susvib/susvib_{n}_v3_1.wav'
    V=lambda n:f'{src}/Violin Section/susVib/VlnEns_susVib_{n}_v2.wav'
    S,E,X=1.2,5.2,1.0;s,e,w=int(S*SR),int(E*SR),int(X*SR)
    def take(f):
        x=load(f);env=np.sqrt(np.convolve((x**2).mean(1),np.ones(1323)/1323,'same'));lv=np.median(env[SR//2:5*SR])
        on=int(np.argmax(env>lv*.45));x=x[on:on+e].copy();x[:SR//100]*=np.linspace(0,1,SR//100)[:,None]   # 활이 소리를 내기 시작한 곳부터: 늦게 나지 않게
        # 첫 1.2초 안의 느린 커짐을 조금 펴서 누르자마자 들리게
        ev=np.sqrt(np.convolve((x**2).mean(1),np.ones(8820)/8820,'same'))+1e-9;x*=np.clip(np.median(ev)/ev,.6,1.7)[:,None]
        t=np.linspace(0,np.pi/2,w)[:,None];x[e-w:e]=x[e-w:e]*np.cos(t)+x[s-w:s]*np.sin(t)
        return np.vstack([x,x[s:s+SR//5]])/10**(db(x)/20)
    for m,fs in [(36,[C('C1')]),(40,[C('E1')]),(43,[C('G1')]),(47,[C('B1')]),(50,[C('D2')]),(53,[C('F2')]),(57,[C('A2'),V('A2')]),(60,[C('C3')]),
                 (62,[V('D3')]),(66,[V('F#3')]),(69,[V('A3')]),(72,[V('C4')]),(76,[V('E4')]),(79,[V('G4')]),(83,[V('B4')]),(86,[V('D5')])]:
        clips.append([m,sum(take(f) for f in fs)/len(fs)**.5,(S,E),'+'.join(map(os.path.basename,fs))])
    lv=np.array([db(x) for _,x,_,_ in clips]);fix=-20-lv-np.interp([c[0] for c in clips],[60,86],[0,4])
head=[];body=b'';pk=0
for (m,x,lp,f),d in zip(clips,fix):
    x=x*10**(d/20);pk=max(pk,abs(x).max())
    b=ff('-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','128k','-f','mp3','-',data=np.clip(x,-.99,.99).astype('<f4').tobytes())
    head.append([m,len(b),*(lp or ())]);body+=b
h=json.dumps(head).encode();open(out,'wb').write(struct.pack('<I',len(h))+h+body);print(out,'최고',round(pk,2),'보정 dB',np.round(fix-fix.mean(),1),len(body))
