import math
AUDIT=[]
def length(v):return math.hypot(*v)
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def mul(a,t):return (a[0]*t,a[1]*t)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def outline(points,width=9):
 p=[]
 for v in points:
  v=tuple(float(x) for x in v)
  if not p or length(sub(v,p[-1]))>1e-6:p.append(v)
 assert len(p)>=2
 tip=p[-1];last=sub(tip,p[-2]);u=mul(last,1/length(last));n=(-u[1],u[0]);half=width/2
 total=sum(length(sub(b,a)) for a,b in zip(p,p[1:]))
 head=min(width*34/9,total*.85);spread=min(width*21/9,head*.72)
 base=sub(tip,mul(u,head));necklen=min(width,total*.04)
 neck=sub(base,mul(u,necklen))
 index=len(p)-2
 while index>=0 and dot(sub(tip,p[index]),u)<head+necklen:index-=1
 shaft=p[:index+1] if index>=0 else [p[0]]
 if length(sub(shaft[-1],neck))>1e-5:shaft.append(neck)
 shaft.append(base)
 # A single closed silhouette owns both shaft and head. No stroke reaches tip.
 def side(sign):
  vec=[sub(b,a) for a,b in zip(shaft,shaft[1:])];vec=[mul(v,1/length(v)) for v in vec]
  normals=[(-v[1]*half*sign,v[0]*half*sign) for v in vec]
  out=[add(shaft[0],normals[0])]
  for i,center in enumerate(shaft[1:-1],1):
   a,b=vec[i-1],vec[i];na,nb=normals[i-1],normals[i];den=cross(a,b)
   if abs(den)<1e-8:out.append(add(center,nb));continue
   t=cross(sub(nb,na),b)/den;v=add(add(center,na),mul(a,t))
   if length(sub(v,center))>width*4:out.extend([add(center,na),add(center,nb)])
   else:out.append(v)
  out.append(add(base,normals[-1]));return out
 left,right=side(1),side(-1)
 wings=[add(base,mul(n,spread)),sub(base,mul(n,spread))]
 points=left+[wings[0],tip,wings[1]]+list(reversed(right))
 center=mul(add(wings[0],wings[1]),.5)
 error=abs(cross(sub(tip,center),u));connection=abs(cross(sub(base,neck),u))
 assert error<1e-7 and connection<1e-7,(error,connection)
 AUDIT.append({'tip':tip,'base_center':base,'shaft_width':width,'head_length':head,'head_half_width':spread,'axis_error':error,'neck_error':connection})
 return points
def path(points):return 'M '+' L '.join(f'{x:.6f},{y:.6f}' for x,y in points)+' Z'
