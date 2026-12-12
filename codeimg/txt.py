from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
FD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_c={}
def font(s,bold=False):
    k=(s,bold)
    if k not in _c: _c[k]=ImageFont.truetype(FD if bold else FB,s,index=0)
    return _c[k]
OPEN='「（『'; CLOSE='」）』、。'; MID='・：'
def render(t,size,col,track=-0.06,bold=False,stroke=0):
    """詰め打ちで1行を描いた透明画像を返す"""
    f=font(size,bold)
    asc,desc=f.getmetrics(); h=asc+desc+stroke*2+4
    xs=[];x=stroke
    for ch in t:
        w=f.getlength(ch)
        if ch in OPEN:
            xs.append((ch,x-w*0.42)); x+=w*0.58
        elif ch in CLOSE:
            xs.append((ch,x)); x+=w*0.55
        elif ch in MID:
            xs.append((ch,x-w*0.25)); x+=w*0.5
        else:
            xs.append((ch,x)); x+=w*(1+track)
    W=int(x+stroke*2+4)
    im=Image.new('RGBA',(W,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for ch,px in xs:
        d.text((px,stroke+2),ch,font=f,fill=col,stroke_width=stroke,stroke_fill=col)
    bb=im.getbbox(); return im.crop(bb) if bb else im
def paste_fit(base,t,col,box,size,minsq=0.82,align='c',**kw):
    """box=(x0,y0,x1,y1) に収める。幅がはみ出たら横に縮め(minsqまで)、それでもなら全体を縮める"""
    x0,y0,x1,y1=box; bw=x1-x0; bh=y1-y0
    while True:
        im=render(t,size,col,**kw)
        sq=1.0
        if im.width>bw: sq=bw/im.width
        if sq>=minsq or size<20:
            break
        size=int(size*0.95)
    nw=int(im.width*min(1,sq)); im=im.resize((nw,im.height),Image.LANCZOS)
    if im.height>bh:
        r=bh/im.height; im=im.resize((int(im.width*r),bh),Image.LANCZOS)
    x={'c':x0+(bw-im.width)//2,'l':x0,'r':x1-im.width}[align]
    y=y0+(bh-im.height)//2
    base.alpha_composite(im,(int(x),int(y)))
    return im.size
