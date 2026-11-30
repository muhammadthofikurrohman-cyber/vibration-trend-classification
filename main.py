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
def rq(x):
 n=len(x);o=[0.0]*n;s=[]
 for i in range(n):
  bisect.insort(s,x[i])
  if i>15:del s[bisect.bisect_left(s,x[i-16])]
  o[i]=s[min(len(s)-1,int(.85*(len(s)-1)))]
 return o
def tailc(at,sa):
 na=len(at)
 if na<12:return None
 base=md(sa[max(0,na-12):na-6]);c=0
 for i in range(na-1,max(0,na-6)-1,-1):
  if sa[i]-base>0.08:c+=1
  else:break
 if c<2 or c>5:return None
 if at[-1]-at[na-c]>=7:return None
 tm=md(sa[na-c:])
 pr=md(sa[max(0,na-c-6):na-c])
 if tm-pr<0.20:return None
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
 nc=len(ct);mfa=mf(ay);s=rm(mf(cy),5);sa=rm(mfa,5);sm=mfa
 bg=md(s[:max(6,min(15,nc//4))])
 df=sorted(abs(s[i+1]-s[i]) for i in range(nc-1))
 sg=1.4826*(df[len(df)//2] if df else 0.0)
 r=tailc(at,sm)
 if r is not None:return r
 # ---- global hinge: flat before h, line after h (prefix-sum SSE) ----
 px=[0.0];py=[0.0];qx=[0.0];qy=[0.0];qz=[0.0]
 for x,y in zip(ct,s):
  px.append(px[-1]+x);py.append(py[-1]+y);qx.append(qx[-1]+x*x);qy.append(qy[-1]+y*y);qz.append(qz[-1]+x*y)
 def sf(a,b):
  m=b-a
  if m<3:return 1e18
  d=py[b]-py[a]
  return qy[b]-qy[a]-d*d/m
 def sl(a,b):
  m=b-a
  if m<4:return 1e18
  sx=px[b]-px[a];sy=py[b]-py[a];sxx=qx[b]-qx[a];sxy=qz[b]-qz[a];syy=qy[b]-qy[a]
  d=m*sxx-sx*sx
  if d<=0:return sf(a,b)
  u=(m*sxy-sx*sy)/d;ic=(sy-u*sx)/m
  return syy-2*u*sxy-2*ic*sy+u*u*sxx+2*u*ic*sx+m*ic*ic
 bh=None
 for h in range(6,nc-6):
  if ct[h-1]-ct[0]<10 or ct[-1]-ct[h]<14:continue
  e=sf(0,h)+sl(h,nc)
  if bh is None or e<bh[0]:bh=(e,h)
 if bh is None:return "no_change",None
 h=bh[1];pre=md(s[:h])
 u,ic=lq(ct[h:],s[h:])
 late=md(s[-max(3,nc//8):])
 jump=late-pre;rise=u*(ct[-1]-ct[h]);sig=max(0.08,2.5*sg)
 pk=max(s);pi=s.index(pk)
 # best persistent 15-reading level shift (locates small steps the hinge misses)
 bk=None
 for k in range(8,nc-7):
  if ct[k-1]-ct[0]<10 or ct[-1]-ct[k]<14:continue
  pk_=md(s[max(0,k-15):k]);qk_=md(s[k:min(nc,k+15)])
  if qk_-pk_>max(0.08,2.0*sg) and late-pk_>0.06:
   if bk is None or qk_-pk_>bk[0]:bk=(qk_-pk_,k,pk_,qk_)
 lab=None;onset=None
 # spike first: baseline just before the peak, big peak, late level back down
 pre2=md(s[max(0,pi-25):pi]) if pi>0 else pre
 if pk-pre2>0.18 and late-pre2<0.12:
  thr=pre2+0.7*(pk-pre2);a=pi
  while a>0 and s[a-1]>=thr:a-=1
  b=pi
  while b<nc-1 and s[b+1]>=thr:b+=1
  cnt=sum(1 for k in range(a,b+1) if s[k]-pre2>0.10)
  ret=md(s[b+1:min(nc,b+7)]) if b+1<nc else pre2
  if cnt>=2 and ct[b]-ct[a]<=25 and ret-pre2<0.12 and nc-1-b>=7:
   lab="spike_recovery"
   onset=.5*(ct[a-1]+ct[a]) if a>0 else ct[a]
 if lab is None and (jump>sig or rise>sig):
  if rise>0.5*max(jump,0.01) and u>0.003:
   lab="sustained_rise"
   onset=min(max((pre-ic)/u,ct[0]),ct[-1])
   thr2=pre+max(0.04,1.5*sg);fc=None
   for j in range(h,nc-4):
    if s[j]>thr2 and s[j+1]>thr2 and s[j+2]>thr2 and s[j+3]>thr2 and s[j+4]>thr2:
     fc=ct[j];break
   if fc is not None:onset=0.5*(onset+fc)
  else:
   lab="step_stable"
   kk=bk[1] if bk is not None else h
   mid=pre+0.5*jump;j=None
   for k in range(max(0,kk-12),min(nc,kk+13)):
    if s[k]>=mid:j=k;break
   if j is None:onset=ct[kk]
   elif j==0:onset=ct[0]
   else:onset=.5*(ct[j-1]+ct[j])
 if lab is None:
  # extra step path: a persistent shift the global hinge missed entirely
  if bk is not None:
   _,k,pk_,qk_=bk
   lab="step_stable"
   mid=pk_+0.5*(qk_-pk_);j=None
   for q in range(max(0,k-12),min(nc,k+13)):
    if s[q]>=mid:j=q;break
   if j is None:onset=ct[k]
   elif j==0:onset=ct[0]
   else:onset=.5*(ct[j-1]+ct[j])
 if lab is None:
  r=tailc(at,sm)
  return r if r is not None else ("no_change",None)
 # ---- post-hoc gates on the original active series ----
 ai=0
 while ai<na and at[ai]<onset:ai+=1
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
  if qs>=14 and late-pre>0.25:return lab,onset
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
