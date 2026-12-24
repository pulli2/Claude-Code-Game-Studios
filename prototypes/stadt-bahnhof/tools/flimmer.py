"""Sucht waagrechte Flächen gleicher Höhe, die sich mit verschiedenem Material überdecken (Flimmern).
Aufruf: python flimmer.py <modell.glb>"""
import json,struct,sys,numpy as np
from collections import defaultdict
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[28+n:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride')
    if st and st!=k*int(t[1]): return np.stack([np.frombuffer(d,'<'+t,k,o+q*st) for q in range(a['count'])])
    return np.frombuffer(d,'<'+t,a['count']*k,o).reshape(-1,k)
R=.10; g=defaultdict(set)
for nd in j['nodes']:
    if 'mesh' not in nd or nd['name'].startswith('muster') or nd.get('translation') or nd.get('rotation'): continue
    for p in j['meshes'][nd['mesh']]['primitives']:
        P=acc(p['attributes']['POSITION']); F=acc(p['indices']).reshape(-1,3); T=P[F]; m=j['materials'][p['material']]['name']
        f=np.ptp(T[:,:,1],axis=1)<1e-4; T=T[f]; ar=np.abs(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1])/2
        for t in T[ar>.05]:
            nz=np.sign(np.cross(t[1]-t[0],t[2]-t[0])[1]); x=t[:,[0,2]]; lo=np.ceil(x.min(0)/R).astype(int); hi=np.floor(x.max(0)/R).astype(int)
            if (hi<lo).any(): continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1),indexing='ij'); q=np.stack([X,Y],-1)*R+[.013,.017]
            s=[(x[(k+1)%3,0]-x[k,0])*(q[...,1]-x[k,1])-(x[(k+1)%3,1]-x[k,1])*(q[...,0]-x[k,0]) for k in range(3)]
            I=(np.minimum.reduce(s)>1e-6)|(np.maximum.reduce(s)<-1e-6); h=round(float(t[0,1])*500)
            for a,c in zip(X[I],Y[I]): g[(h,int(nz),int(a),int(c))].add(m)
e=defaultdict(list)
for k,v in g.items():
    if len(v)>1: e[(k[0]/500,k[1],tuple(sorted(v)))].append((k[2]*R,-k[3]*R))
for k,v in sorted(e.items(),key=lambda q:-len(q[1]))[:25]:
    a=np.array(v); print(k,len(v),'Zellen x',a[:,0].min().round(1),a[:,0].max().round(1),'y',a[:,1].min().round(1),a[:,1].max().round(1))
