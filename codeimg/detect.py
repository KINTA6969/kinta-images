import numpy as np
from PIL import Image
def runs(idx,gap=2):
    out=[]
    if len(idx)==0: return out
    s=idx[0];p=idx[0]
    for y in idx[1:]:
        if y>p+gap: out.append((s,p)); s=y
        p=y
    out.append((s,p)); return out
def analyze(path):
    a=np.array(Image.open(path).convert('RGB')).astype(int)
    H,W,_=a.shape
    R,G,B=a[...,0],a[...,1],a[...,2]
    white=(R>238)&(G>238)&(B>238)
    c=W//2
    # card x-range: columns with lots of white in middle band
    colfrac=white[int(H*0.1):int(H*0.9)].mean(axis=0)
    k=11
    cf=np.array([colfrac[max(0,i-k):i+k+1].max() for i in range(len(colfrac))])
    ok=cf>0.25
    l=c
    while l>0 and ok[l-1]: l-=1
    r=c
    while r<W-1 and ok[r+1]: r+=1
    # header band (red left column)
    red=(R>180)&(G<100)&(B<100)
    redfrac=red[:, l:l+int((r-l)*0.22)].mean(axis=1)
    hr=[ru for ru in runs(np.where(redfrac>0.25)[0],gap=8) if ru[1]-ru[0]>40]
    hdr=hr[0]
    ym=(hdr[0]+hdr[1])//2
    rx=np.where(red[ym])[0]; tx0=rx[0]
    nonw=np.where(~white[ym, :r])[0]; tx1=nonw[-1]
    # grid lines
    seg=a[hdr[1]+1:, tx0:tx1+1]
    v=seg.mean(axis=2); sat=seg.max(axis=2)-seg.min(axis=2)
    grey=(v>140)&(v<242)&(sat<30)
    frac=grey.mean(axis=1)
    gl=np.where(frac>0.5)[0]+hdr[1]+1
    lines=[(s+p)//2 for s,p in runs(gl)]
    # yellow CTA top
    yel=(R>225)&(G>195)&(B<200)&(R-B>50)
    yf=yel[:, l:r].mean(axis=1)
    yy=[y for y in np.where(yf>0.4)[0] if y>hdr[1]+200]
    cta_top=yy[0] if yy else None
    # card bottom
    col=white[:,c]; yb=H-1
    while yb>0 and not col[yb]: yb-=1
    return dict(size=(W,H),cardx=(l,r),hdr=hdr,tx=(tx0,tx1),lines=lines,cta_top=cta_top,card_bottom=yb)
if __name__=='__main__':
    import glob,os
    for p in sorted(glob.glob('tables/*.png')):
        d=analyze(p); print(os.path.basename(p),'cardx',d['cardx'],'hdr',d['hdr'],'tx',d['tx'],'lines',len(d['lines']),d['lines'],'cta',d['cta_top'],'cb',d['card_bottom'])
