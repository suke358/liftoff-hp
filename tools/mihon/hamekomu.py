"""机の写真(web_pc_sp_desk_front)の白い画面に、見本の画面を遠近を合わせて入れる。白い画面の明るさを掛けるので、切り欠き・影は写真のまま
使い方: hamekomu.py 見本-pc-l.jpg 見本-sp-l.jpg 出す.jpg 左,上,右,下 幅   (トップの img/top/tsukue-*.jpg はこれで作った。2026/12/29)"""
import os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
SRC=os.path.expanduser('~/src/_素材写真/WEB制作/web_pc_sp_desk_front.jpg')
def kake(src,dst):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float))
def tsukuru(pc,sp,out,box,w,q=84,S=2):
    im=Image.open(SRC).convert('RGB').crop(box); im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
    for f,quad,shiro in ((pc,[(646,409.5),(1078.5,416.5),(1082,685.5),(638.5,681)],250),(sp,[(1256.5,554),(1358,560.5),(1346,770.5),(1241,760)],208)):
        g=Image.open(f).convert('RGB'); qd=[((x-box[0])*S,(y-box[1])*S) for x,y in quad]
        k=kake([(0,0),(g.width,0),(g.width,g.height),(0,g.height)],qd)
        wa=g.transform(im.size,Image.PERSPECTIVE,k,Image.BICUBIC)
        m=Image.new('L',(im.width*2,im.height*2),0); ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in qd],fill=255); m=np.asarray(m.resize(im.size,Image.LANCZOS),float)[...,None]/255
        a=np.asarray(im,float); L=np.clip(a.mean(2,keepdims=True)/shiro,0,1); L=np.where(L>.9,1,L)
        r=np.asarray(wa,float)*.96*L; im=Image.fromarray((a*(1-m)+r*m).clip(0,255).astype('uint8'))
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(out,quality=q,progressive=True,optimize=True); print(out,im.size)
if __name__=='__main__':
    tsukuru(sys.argv[1],sys.argv[2],sys.argv[3],tuple(map(int,sys.argv[4].split(','))),int(sys.argv[5]))
