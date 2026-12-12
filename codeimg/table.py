import json, sys
from PIL import Image, ImageDraw
from txt import render, paste_fit
WHITE=(253,253,253,255); BLACK=(20,20,20,255); GRAY_T=(95,95,95,255)
RED_T=(222,12,10,255); YEL=(253,240,177,255); PILL=(251,220,106,255)
HEAD=[(253,63,34,255),(107,107,107,255),(0,146,248,255),(207,44,44,255)]
LINE=(190,190,192,255); BROWN=(122,40,10,255)
X=[48,333,537,835,1033]
def lines_block(im,text,box,size,col,bold=True,gap=6):
    if col==RED_T: gap=2
    ls=text.split('\n'); x0,y0,x1,y1=box
    imgs=[render(l,size,col,bold=bold,track=-0.03) for l in ls]
    bw=x1-x0-26
    imgs=[i.resize((min(i.width,bw),i.height),Image.LANCZOS) for i in imgs]
    th=sum(i.height for i in imgs)+gap*(len(imgs)-1)
    y=y0+(y1-y0-th)//2
    for i in imgs:
        im.alpha_composite(i,(x0+(x1-x0-i.width)//2,y)); y+=i.height+gap
def make(base,spec,out):
    im=Image.open(base).convert('RGBA'); d=ImageDraw.Draw(im)
    emoji=im.crop((847,1530,887,1580))
    d.rectangle([45,115,1040,1380],fill=WHITE)
    d.rectangle([45,1605,1035,1738],fill=WHITE)
    d.rectangle([58,1393,888,1597],fill=YEL)
    # 小見出し（黄色い帯）
    d.rounded_rectangle([140,122,940,208],radius=14,fill=PILL)
    paste_fit(im,spec['sub'],BLACK,(160,128,920,202),62,track=-0.02)
    # 大見出し
    paste_fit(im,spec['title'],BLACK,(52,226,1028,320),92,minsq=0.78,track=-0.04)
    # 見出し行
    top=345; hb=465
    for i,(h,small) in enumerate(spec['head']):
        d.rectangle([X[i],top,X[i+1],hb],fill=HEAD[i])
        if small:
            paste_fit(im,h,WHITE,(X[i]+6,top+8,X[i+1]-6,top+66),52,track=-0.02)
            paste_fit(im,small,WHITE,(X[i]+6,top+68,X[i+1]-6,hb-8),32,bold=True)
        else:
            paste_fit(im,h,WHITE,(X[i]+6,top+10,X[i+1]-6,hb-10),52,track=0)
    # 中身：行の高さは行数で決める
    rows=spec['rows']; n=[max(len(c.split('\n')) for c in r[:3]) for r in rows]
    total=1358-hb; unit=total/sum(k+0.9 for k in n)
    y=hb
    for r,k in zip(rows,n):
        h=round(unit*(k+0.9)); y2=min(y+h,1358)
        for i in range(4):
            box=(X[i],y,X[i+1],y2)
            if i==3:
                if r[3] in ('ー','-','―'):
                    cy=(y+y2)//2; d.rectangle([X[3]+78,cy-5,X[4]-78,cy+5],fill=RED_T)
                elif '\n' in r[3]:
                    lines_block(im,r[3],box,34,RED_T)
                else:
                    paste_fit(im,r[3],RED_T,(X[3]+10,y+8,X[4]-10,y2-8),44,track=-0.02)
            else:
                lines_block(im,r[i],box,38,GRAY_T if i==1 else BLACK)
        d.line([X[0],y2,X[4],y2],fill=LINE,width=2); y=y2
    for x in X: d.line([x,hb,x,1358],fill=LINE,width=2)
    d.rectangle([X[0],top,X[4],1358],outline=LINE,width=2)
    # 黄色い枠の文
    yy=1408
    for j,l in enumerate(spec['box']):
        right=830 if j==len(spec['box'])-1 else 885
        sz=paste_fit(im,l,BROWN,(72,yy,right,yy+58),spec.get('box_size',44),align='l',minsq=0.86,bold=True,track=-0.03)
        if j==len(spec['box'])-1:
            im.alpha_composite(emoji,(72+sz[0]+6,yy+6))
        yy+=62
    # 注記
    ny=1618
    for l in spec['note']:
        paste_fit(im,l,(60,60,60,255),(72,ny,1010,ny+38),31,align='l',bold=True,minsq=0.9,track=-0.02)
        ny+=40
    im.convert('RGB').save(out)
if __name__=='__main__':
    make(sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3])
