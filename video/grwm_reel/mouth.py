"""mouth.py SHOT FRAMES.. : mouth position in 720x1280 pictures"""
import sys;A=sys.argv[1:];sys.argv=['x','x']
import cv2,numpy as np,glob;sys.path.insert(0,'/workspace/qira-valen/video/wan_animate2')
from identity import hog,sp
F=sorted(glob.glob(f'/workspace/wa2/base/output/{A[0]}/*.png'))
for j in map(int,A[1:]):
    G=cv2.cvtColor(cv2.imread(F[j])[:800],cv2.COLOR_BGR2RGB);z=1.5;r=hog(cv2.resize(G,None,fx=z,fy=z),0)
    if r: q=np.array([(p.x/z,p.y/z) for p in sp(cv2.resize(G,None,fx=z,fy=z),max(r,key=lambda t:t.area())).parts()]);print(A[0],j,'mouth',q[62:67].mean(0).round(1),'chin',q[8].round(1))
