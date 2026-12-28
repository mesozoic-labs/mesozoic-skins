import json, numpy as np
from PIL import Image, ImageDraw
from skimage import measure, morphology
lab=np.load('work_surface/track_lab.npy').astype(int); im=Image.open('work_surface/track_labels.png').convert('RGB'); d=ImageDraw.Draw(im)
k=0.545*6 # px per mm in the enlarged picture
names={6:'III_1',4:'III_2',2:'III_3',8:'II_1',5:'II_2',7:'IV_4'}
P={}
for l,n in names.items():
    m=morphology.dilation(lab==l,morphology.disk(3)); m=np.pad(m,2); c=max(measure.find_contours(m.astype(float),0.5),key=len)-2
    c=measure.approximate_polygon(c,3.0)[:-1]; P[n]=[(float(x),float(y)) for y,x in c]
P['IV_1']=[(372,1135),(352,1175),(350,1240),(375,1290),(430,1338),(520,1357),(590,1340),(670,1290),(715,1230),(735,1160),(720,1090),(690,1050),(640,1015),(580,1000),(500,1003),(465,1025),(425,1070)]
P['IV_2']=[(372,1133),(330,1110),(300,1075),(284,1052),(330,1015),(370,980),(425,945),(445,985),(463,1025),(425,1068)]
P['IV_3']=[(282,1050),(255,1000),(241,945),(246,893),(290,888),(330,862),(348,845),(355,862),(395,900),(425,943),(370,978),(328,1012)]
P['claw_III']=[(500,145),(545,100),(578,55),(590,95),(582,150),(552,210),(535,170)]
P['claw_II']=[(918,518),(980,470),(1028,422),(1030,470),(1015,520),(1005,552),(970,530)]
P['claw_IV']=[(238,705),(200,683),(170,680),(155,695),(165,725),(195,738),(222,728)]
ax=(565,430) ; heel=1357.0
out={}
for n,p in P.items():
    d.line(p+[p[0]],fill=(255,0,0),width=3)
    q=np.array([[(heel-y)/k,(ax[0]-x)/k] for x,y in p])   # x forward from the hind edge of the heel pad, y to the animal's left; axis of toe III at y=0
    A=0.5*abs(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
    th=np.radians(np.arange(0,180,2)); w=[np.ptp(q@[np.cos(t),np.sin(t)]) for t in th]; i=int(np.argmax(w))
    # width across the long axis
    t=th[i]+np.pi/2; wd=np.ptp(q@[np.cos(t),np.sin(t)])
    c=measure.centroid if False else None
    out[n]=dict(length_mm=round(float(max(w)),0),width_mm=round(float(wd),0),centre_mm=[round(float(v),0) for v in q.mean(0)],area_cm2=round(float(A)/100,1),points=[[round(float(a),1),round(float(b),1)] for a,b in q])
    print(n,out[n]['length_mm'],out[n]['width_mm'],out[n]['centre_mm'],out[n]['area_cm2'])
im.save('figures/overlay_pads_track_megalosauripus_TCH1030-T6-L1_left.png'); json.dump(out,open('work_surface/track_pads.json','w'))
allp=np.vstack([np.array(o['points']) for n,o in out.items()]); print('track length without claw',max(p[0] for p in out['III_3']['points']),'with claw',allp[:,0].max(),'width',np.ptp(allp[:,1]))
