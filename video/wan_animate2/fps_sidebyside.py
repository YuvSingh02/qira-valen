"""fps_sidebyside.py NATIVE60 RIFE60 COUNT OUT.mp4 : left native 60, right 30 made into 60, same moments; once at real speed, once slowed four times (every picture shown four times, nothing added)."""
import cv2,subprocess,sys,numpy as np
A,B,N,O=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4];F=[]
for k in range(N):
    p=[]
    for d,t in ((A,'Native 60 FPS'),(B,'30 FPS interpolated to 60')):
        i=cv2.imread(f'{d}/f_{k+1:05d}_.png');i=cv2.copyMakeBorder(i,48,0,0,0,cv2.BORDER_CONSTANT,value=(20,20,20));cv2.putText(i,t,(14,32),0,.8,(255,255,255),2,cv2.LINE_AA);p.append(i)
    F.append(np.hstack([p[0],np.full((p[0].shape[0],8,3),20,np.uint8),p[1]]))
h,w=F[0].shape[:2];q=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {w}x{h} -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart {O}'.split(),stdin=subprocess.PIPE)
for r,tag in ((1,'real speed'),(1,'real speed'),(4,'four times slower, for inspection')):
    for f in F:
        g=f.copy();cv2.putText(g,tag,(14,h-16),0,.7,(20,20,20),2,cv2.LINE_AA)
        for _ in range(r): q.stdin.write(g.tobytes())
q.stdin.close();q.wait();print('SIDE_OK',w,h)
