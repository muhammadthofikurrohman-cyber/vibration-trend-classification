import bisect,json,math,os
def md(a):
 b=sorted(a);n=len(b)
 return 0.0 if n==0 else b[n//2] if n%2 else .5*(b[n//2-1]+b[n//2])
def mf(x):
 n=len(x)
 return [x[i-1]+x[i]+x[i+1]-min(x[i-1],x[i],x[i+1])-max(x[i-1],x[i],x[i+1]) if 0<i<n-1 else x[i] for i in range(n)]
def rm(x,w):
 n=len(x);h=w//2;o=[0.0]*n;lo=0;hi=0;sm=0.0
 for i in range(n):
  a=i-h
  if a<0:a=0
  b=i+h+1
  if b>n:b=n
  while hi<b:sm+=x[hi];hi+=1
  while lo<a:sm-=x[lo];lo+=1
  o[i]=sm/(b-a)
 return o
def lq(xs,ys):
 n=len(xs)
 if n<2:return 0.0,ys[0] if ys else 0.0
 mx=sum(xs)/n;my=sum(ys)/n;u=d=0.0
 for x,y in zip(xs,ys):
  q=x-mx;u+=q*(y-my);d+=q*q
 s=u/d if d else 0.0
 return s,my-s*mx
def se(xs,ys):
 s,i=lq(xs,ys)
 return sum((y-s*x-i)**2 for x,y in zip(xs,ys))
def rol(x,w):
 n=len(x);o=[0.0]*max(0,n-w+1)
 if n<w:return o
 s=sorted(x[:w]);m=w//2
 o[0]=s[m] if w%2 else .5*(s[m-1]+s[m])
 for k in range(1,n-w+1):
  del s[bisect.bisect_left(s,x[k-1])];bisect.insort(s,x[k+w-1])
  o[k]=s[m] if w%2 else .5*(s[m-1]+s[m])
 return o
def rq(x):
 n=len(x);o=[0.0]*n;s=[]
 for i in range(n):
  bisect.insort(s,x[i])
  if i>15:del s[bisect.bisect_left(s,x[i-16])]
  o[i]=s[min(len(s)-1,int(.85*(len(s)-1)))]
 return o
def kink(s,tt,a,b):
 bt=None
 for k in range(a,b+1):
  A=s[max(0,k-20):k];B=s[k:k+15]
  if len(A)<6 or len(B)<8:continue
  e=se(tt[max(0,k-20):k],A)+se(tt[k:k+15],B)
  if bt is None or e<bt[0]:bt=(e,k)
 return bt[1] if bt else None
def hinge(s,tt,lo,hi,thr,bg):
 n=len(s);W=20
 px=[0.0];py=[0.0];qx=[0.0];qy=[0.0];qz=[0.0]
 for x,y in zip(tt,s):
  px.append(px[-1]+x);py.append(py[-1]+y);qx.append(qx[-1]+x*x);qy.append(qy[-1]+y*y);qz.append(qz[-1]+x*y)
 def sf(a,b):
  m=b-a
  if m<3:return 1e9
  d=py[b]-py[a]
  return qy[b]-qy[a]-d*d/m
 def sl(a,b):
  m=b-a
  if m<4:return 1e9
  sx=px[b]-px[a];sy=py[b]-py[a];sxx=qx[b]-qx[a];sxy=qz[b]-qz[a];syy=qy[b]-qy[a]
  d=m*sxx-sx*sx
  if d<=0:return sf(a,b)
  u=(m*sxy-sx*sy)/d;ic=(sy-u*sx)/m
  return syy-2*u*sxy-2*ic*sy+u*u*sxx+2*u*ic*sx+m*ic*ic
 bt=None
 for h in range(max(6,lo),min(n-4,hi)+1):
  if tt[h-1]-tt[0]<10 or tt[-1]-tt[h]<14:continue
  if md(s[h+3:min(n,h+18)])-md(s[max(0,h-18):max(0,h-3)])<=thr:continue
  b1=min(n,h+10);b2=min(n,h+20)
  if b1-h<3 or b2-b1<3:continue
  if md(s[b1:b2])-md(s[h:b1])<=0.005:continue
  if abs(md(s[max(0,h-W):h])-bg)>thr:continue
  e=sf(max(0,h-W),h)+sl(h,min(n,h+W))
  if bt is None or e<bt[0]:bt=(e,h)
 return bt[1] if bt else None
def tailc(at,sa):
 na=len(at)
 if na<12:return None
 base=md(sa[max(0,na-12):na-6]);c=0
 for i in range(na-1,max(0,na-6)-1,-1):
  if sa[i]-base>0.08:c+=1
  else:break
 if c<2 or c>5:return None
 mid=.5*(at[na-c-1]+at[na-c])
 if at[-1]-mid>=7:return None
 tm=md(sa[na-c:])
 for j in range(0,max(1,na-c-5)):
  if abs(md(sa[j:j+6])-tm)<0.12:return ("no_change",None)
 return ("insufficient_data",None)
def classify(t,v):
 n=len(t)
 if n==0:return "insufficient_data",None
 lv=[math.log10(x) if x>0 else -9.0 for x in v]
 sv=sorted(lv);g=0;gi=-1
 for i in range(n-1):
  if sv[i+1]-sv[i]>g:g=sv[i+1]-sv[i];gi=i
 gt=None
 if g>0.8 and gi+1>=3:
  th=sv[gi];r=0
  for z in lv:
   r=r+1 if z<=th else 0
   if r>=3:gt=th;break
 ref=sv[min(n-1,int(.85*(n-1)))];th2=ref-0.8
 keep=[True]*n;i=0
 while i<n:
  if lv[i]<th2:
   j=i
   while j<n and lv[j]<th2:j+=1
   if j-i>=3:
    for k in range(i,j):keep[k]=False
   i=j
  else:i+=1
 if gt is not None:
  for i in range(n):
   if lv[i]<=gt:keep[i]=False
 at=[t[i] for i in range(n) if keep[i]];ay=[lv[i] for i in range(n) if keep[i]];na=len(at)
 if na<15 or at[-1]-at[0]<14:return "insufficient_data",None
 hi=rq(ay);ct=[];cy=[]
 for i in range(na):
  if ay[i]>=hi[i]-0.45:ct.append(at[i]);cy.append(ay[i])
 if len(ct)<15:ct,cy=at,ay
 nc=len(ct);s=rm(mf(cy),5);sa=rm(mf(ay),5)
 bg=md(s[:max(6,min(15,nc//4))])
 df=sorted(abs(s[i+1]-s[i]) for i in range(nc-1))
 sg=1.4826*(df[len(df)//2] if df else 0.0)
 tl=max(.04,2*sg);tg=max(.04,1.5*sg)
 r5=rol(s,5);cand=[]
 for k in range(6,nc-5):
  if ct[k-1]-ct[0]<10 or ct[-1]-ct[k]<14:continue
  cand.append((r5[k]-r5[k-5],k))
 cand.sort(reverse=True)
 def valid(k):
  post=s[k+5:min(nc,k+25)];pre=s[max(0,k-25):max(0,k-5)]
  if post and pre and md(post)-md(pre)>tg:return True
  pl=md(s[max(0,k-15):k]);pk=max(s[k:min(nc,k+10)]) if k<nc else pl
  ll=md(s[-max(3,nc//8):])
  if pk-pl>0.15 and ll-pl<0.15:
   c=0;t0=t1=None
   for j in range(k,min(nc,k+8)):
    if s[j]-pl>0.10:
     c+=1
     if t0 is None:t0=ct[j]
     t1=ct[j]
   if c>=2 and t1 is not None and t1-t0>=1.0:return True
  return False
 best=None;seen=[]
 for d,k in cand:
  if any(abs(k-q)<=5 for q in seen):continue
  seen.append(k)
  if d<=tl:break
  if valid(k):best=(d,k);break
  if len(seen)>=5:break
 if best is None:
  pk=None;r3=rol(s,3);r10=rol(s,10)
  for k in range(6,nc-3):
   if ct[k-1]-ct[0]<10 or ct[-1]-ct[k]<14:continue
   d=r3[k]-(r10[k-10] if k>=10 else md(s[:k]))
   if d>0.12 and (pk is None or d>pk[0]):pk=(d,k)
  if pk is not None and valid(pk[1]):best=pk
  else:
   r=tailc(at,sa)
   if r is not None:return r
   return "no_change",None
 _,ks=best
 sl=[0.0]*nc
 for j in range(2,nc-2):sl[j]=(s[j+2]-s[j-2])/4.0
 h2=min(nc-3,ks+8);sm=max(sl[ks:h2+1]) if h2>=ks else 0.0;cut=.35*sm
 def wb(bl):
  j=ks;on=None
  while j>1:
   if ct[j]-ct[j-1]>4:on=.5*(ct[j-1]+ct[j]);break
   if sl[j-1]<=cut or s[j-1]<=bl+0.02:break
   j-=1
  if on is None:on=.5*(ct[j-1]+ct[j])
  return j,on
 o1,_=wb(-9.0)
 bl=md(s[max(0,o1-20):max(0,o1-8)]) if o1-8>0 else bg
 o2,_=wb(bl)
 kk=kink(s,ct,max(6,o2-8),min(nc-8,o2+8))
 o=kk if kk is not None else o2
 onset=.5*(ct[o-1]+ct[o])
 bl=md(s[max(0,o-20):max(0,o-8)]) if o-8>0 else bg
 def shape(o):
  pm=md(s[max(0,o-15):o]) if o>0 else bg
  post=s[o:];np_=len(post);th=max(3,np_//3)
  em=md(post[:th]);mm=md(post[th:2*np_//3]);lm=md(post[-th:])
  pk=max(post) if post else pm
  lx=ct[o+2*np_//5:];ly=s[o+2*np_//5:]
  l6,_=lq(lx,ly) if len(lx)>1 and lx[-1]-lx[0]>=2 else (0.0,0.0)
  if lm-pm<0.07:
   return ("spike_recovery" if pk-pm>0.15 else None),pm,lm,pk
  if pk-lm>0.12 and lm<pm+.5*(pk-pm):return "spike_recovery",pm,lm,pk
  if (lm-mm>0.05 and l6>0.001) or l6>0.0025 or lm-em>0.2 or (lm-pm>0.6 and l6>0.001):return "sustained_rise",pm,lm,pk
  return "step_stable",pm,lm,pk
 lab,pm,lm,pk=shape(o)
 if lab is None:return "no_change",None
 if lab=="sustained_rise":
  cb,_=lq(ct[max(0,o-15):o],s[max(0,o-15):o]) if o-max(0,o-15)>=4 else (0.0,0.0)
  ca,_=lq(ct[o:min(nc,o+15)],s[o:min(nc,o+15)]) if min(nc,o+15)-o>=4 else (0.0,0.0)
  if not (ca>2.0*max(cb,0.001) and ca-cb>0.008):
   h=hinge(s,ct,o-25,o+5,max(0.04,1.5*sg),bg)
   if h is not None:
    o=h;onset=.5*(ct[o-1]+ct[o])
    lab2,pm,lm,pk=shape(o)
    if lab2 is not None:lab=lab2
 if lab!="sustained_rise":
  pl2=md(s[ks:min(nc,ks+10)])
  if pl2-bl>0.05:
   lov=bl+0.1*(pl2-bl);hiv=bl+0.9*(pl2-bl);tlo=thi=None
   for j in range(max(0,o-5),min(nc,ks+11)):
    if tlo is None and s[j]>=lov:tlo=ct[j]
    if thi is None and s[j]>=hiv:thi=ct[j]
   if tlo is not None and thi is not None and thi-tlo<7:
    tg2=.5*(bl+pl2);j=min(nc-1,ks+5)
    while j>0 and s[j]>tg2:j-=1
    if j<ks+5:o=j+1;onset=.5*(ct[j]+ct[j+1])
  lab2,pm,lm,pk=shape(o)
  if lab2 is None:return "no_change",None
  lab=lab2
 ai=0
 while ai<na and at[ai]<ct[o]:ai+=1
 tn=0
 for x in range(ai,na):
  if sa[x]-bg>0.08:tn+=1
 if 2<=tn<=5 and na-ai<=5 and ai>0:
  mid=.5*(at[ai-1]+at[ai])
  if at[-1]-mid<7:
   if sa[:max(0,ai-6)] and abs(md(sa[ai:])-md(sa[:max(0,ai-6)]))<0.12:return "no_change",None
   return "insufficient_data",None
 pn=ai;ps=at[ai-1]-at[0] if ai>0 else 0.0;qn=na-ai;qs=at[-1]-at[ai] if ai<na else 0.0
 conf=pn>=6 and ps>=10 and qn>=7 and qs>=14
 if not conf:
  if lab=="spike_recovery":return lab,onset
  if qs>=14 and lm-pm>0.25:return lab,onset
  return "no_change",None
 return lab,onset
def main():
 in_dir=os.environ.get("MAKEFUN_INPUT_DIR","/input")
 out_dir=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
 os.makedirs(out_dir,exist_ok=True)
 try:
  names=sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
 except OSError:
  names=[]
 for fn in names:
  stem=fn[:-3]
  try:
   with open(os.path.join(in_dir,fn),"r",encoding="utf-8") as f:
    data=json.load(f)
   t=[float(x) for x in data["timestamps"]];v=[float(x) for x in data["values"]]
   pairs=[(a,b) for a,b in zip(t,v) if math.isfinite(a) and math.isfinite(b) and b>0]
   pairs.sort()
   tt=[p[0] for p in pairs];vv=[p[1] for p in pairs]
   lab,onset=classify(tt,vv)
   if onset is not None:onset=min(max(onset,tt[0]),tt[-1])
  except Exception:
   lab,onset="insufficient_data",None
  out={"label":lab,"onset_time":onset}
  with open(os.path.join(out_dir,stem+".out"),"w",encoding="utf-8") as f:
   f.write(json.dumps(out)+"\n")
if __name__=="__main__":
 main()
