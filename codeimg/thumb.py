import sys
from PIL import Image, ImageDraw
from txt import paste_fit
B=(17,17,17,255); R=(228,16,16,255)
def make(base,lines,out):
    im=Image.open(base).convert('RGBA'); d=ImageDraw.Draw(im)
    d.rectangle([50,430,1032,952],fill=(252,252,252,255))
    d.rectangle([382,952,1032,1472],fill=(252,252,252,255))
    (t1,c1),(t2,c2),(t3,c3),(t4,c4)=lines
    paste_fit(im,t1,c1,(70,490,1010,660),170,stroke=1)
    paste_fit(im,t2,c2,(62,700,1018,930),230,stroke=2)
    paste_fit(im,t3,c3,(400,1000,1015,1210),220,stroke=2)
    paste_fit(im,t4,c4,(400,1230,1015,1440),230,stroke=2)
    im.convert('RGB').save(out)
if __name__=='__main__':
    make(sys.argv[1],[(sys.argv[3],B),(sys.argv[4],R),(sys.argv[5],B),(sys.argv[6],R)],sys.argv[2])
