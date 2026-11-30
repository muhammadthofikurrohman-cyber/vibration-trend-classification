import bisect,json,math,os
I="insufficient_data";N="no_change"
def md(a):
 b=sorted(a);n=len(b)
 return 0.0 if n==0 else b[n//2]if n%2 else .5*(b[n//2-1]+b[n//2])
def mf(x):
 n=len(x)
 return [x[i-1]+x[i]+x[i+1]-min(x[i-1],x[i],x[i+1])-max(x[i-1],x[i],x[i+1])if 0<i<n-1 else x[i] for i in range(n)]
def rm(x,w):
 n=len(x);h=w//2;o=[0.0]*n;lo=0;hi=0;sm=0.0
 for i in range(n):
  a=max(0,i-h);b=min(n,i+h+1)
  while hi<b:sm+=x[hi];hi+=1
  while lo<a:sm-=x[lo];lo+=1
  o[i]=sm/(b-a)
 return o
def tc(a,b):
 na=len(a)
 if na<12:return None
 base=md(b[na-12:na-6]);c=0
 for i in range(na-1,na-7,-1):
  if b[i]-base>0.08:c+=1
  else:break
 if c<2 or c>5:return None
 if a[-1]-a[na-c]>=7:return None
 tm=md(b[na-c:]);pr=md(b[na-c-6:na-c])
 if tm-pr<0.20:return None
 for j in range(na-c-5):
  if abs(md(b[j:j+6])-tm)<0.12:return (N,None)
 return (I,None)
def c(t,v):
 n=len(t)
 if n==0:return I,None
 lv=[math.log10(x)if x>0 else-9 for x in v]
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
   if j-i>=3:keep[i:j]=[False]*(j-i)
   i=j
  else:i+=1
 if gt is not None:
  for i in range(n):
   if lv[i]<=gt:keep[i]=False
 at=[a for a,k in zip(t,keep)if k];ay=[a for a,k in zip(lv,keep)if k];na=len(at)
 if na<15 or at[-1]-at[0]<14:return I,None
 hi=[0.0]*na;w=[]
 for i in range(na):
  bisect.insort(w,ay[i])
  if i>15:del w[bisect.bisect_left(w,ay[i-16])]
  hi[i]=w[min(len(w)-1,int(.85*(len(w)-1)))]
 ct=[a for a,y,h in zip(at,ay,hi)if y>=h-.45];cy=[y for y,h in zip(ay,hi)if y>=h-.45]
 if len(ct)<15:ct,cy=at,ay
 nc=len(ct);mfa=mf(ay);s=rm(mf(cy),5);sa=rm(mfa,5)
 bg=md(s[:max(6,min(15,nc//4))])
 df=sorted(abs(a-b)for a,b in zip(s,s[1:]))
 sg=1.4826*(df[len(df)//2]if df else 0.0)
 r=tc(at,mfa)
 if r is not None:return r
 px=[0.0];py=[0.0];qx=[0.0];qy=[0.0];qz=[0.0]
 for x,y in zip(ct,s):
  px.append(px[-1]+x);py.append(py[-1]+y);qx.append(qx[-1]+x*x);qy.append(qy[-1]+y*y);qz.append(qz[-1]+x*y)
 def sf(a,b):
  m=b-a
  return 1e18 if m<3 else qy[b]-qy[a]-(py[b]-py[a])**2/m
 def sl(a,b):
  m=b-a
  if m<4:return 1e18
  sx=px[b]-px[a];sy=py[b]-py[a];sxx=qx[b]-qx[a];sxy=qz[b]-qz[a];syy=qy[b]-qy[a]
  d=m*sxx-sx*sx
  if d<=0:return sf(a,b)
  u=(m*sxy-sx*sy)/d;ic=(sy-u*sx)/m
  return syy-2*u*sxy-2*ic*sy+u**2*sxx+2*u*ic*sx+m*ic**2
 def so(k,mid):
  j=None
  for q in range(max(0,k-12),min(nc,k+13)):
   if s[q]>=mid:j=q;break
  return ct[k] if j is None else ct[0] if j==0 else .5*(ct[j-1]+ct[j])
 bh=None
 for h in range(6,nc-6):
  if ct[h-1]-ct[0]<10 or ct[-1]-ct[h]<14:continue
  e=sf(0,h)+sl(h,nc)
  if bh is None or e<bh[0]:bh=(e,h)
 if bh is None:return N,None
 h=bh[1];pre=md(s[:h])
 xs=ct[h:];ys=s[h:];nn=len(xs);mx=sum(xs)/nn;my=sum(ys)/nn;u=d=0.0
 for x,y in zip(xs,ys):
  q=x-mx;u+=q*(y-my);d+=q*q
 u=u/d if d else 0.0;ic=my-u*mx
 late=md(s[-max(3,nc//8):])
 jump=late-pre;rise=u*(ct[-1]-ct[h]);sig=max(0.08,2.5*sg)
 pk=max(s);pi=s.index(pk)
 bk=None
 for k in range(8,nc-7):
  if ct[k-1]-ct[0]<10 or ct[-1]-ct[k]<14:continue
  pk_=md(s[max(0,k-15):k]);qk_=md(s[k:min(nc,k+15)])
  if qk_-pk_>max(0.08,2.0*sg) and late-pk_>0.06:
   if bk is None or qk_-pk_>bk[0]:bk=(qk_-pk_,k,pk_,qk_)
 lab=None;onset=None
 pre2=md(s[max(0,pi-25):pi])if pi>0 else pre
 if pk-pre2>0.18 and late-pre2<0.12:
  thr=pre2+0.7*(pk-pre2);a=pi
  while a>0 and s[a-1]>=thr:a-=1
  b=pi
  while b<nc-1 and s[b+1]>=thr:b+=1
  cnt=sum(s[k]-pre2>.10 for k in range(a,b+1))
  ret=md(s[b+1:min(nc,b+7)])if b+1<nc else pre2
  if cnt>=2 and ct[b]-ct[a]<=25 and ret-pre2<0.12 and nc-1-b>=7:
   lab="spike_recovery"
   onset=.5*(ct[a-1]+ct[a])if a>0 else ct[a]
 if lab is None and (jump>sig or rise>sig):
  if rise>0.5*max(jump,0.01) and u>0.003:
   lab="sustained_rise"
   onset=min(max((pre-ic)/u,ct[0]),ct[-1])
   thr2=pre+max(0.04,1.5*sg);fc=None
   for j in range(h,nc-4):
    if all(s[j+d]>thr2 for d in range(5)):fc=ct[j];break
   if fc is not None:onset=0.5*(onset+fc)
  else:
   lab="step_stable"
   onset=so(bk[1]if bk is not None else h,pre+0.5*jump)
 if lab is None and bk is not None:
  _,k,pk_,qk_=bk
  lab="step_stable"
  onset=so(k,pk_+0.5*(qk_-pk_))
 if lab is None:
  r=tc(at,mfa)
  return r if r is not None else (N,None)
 ai=bisect.bisect_left(at,onset)
 tn=sum(y-bg>.08 for y in sa[ai:])
 if 2<=tn<=5 and na-ai<=5 and ai>0:
  mid=.5*(at[ai-1]+at[ai])
  if at[-1]-mid<7:
   pb=sa[:max(0,ai-6)]
   if pb and abs(md(sa[ai:])-md(pb))<0.12:return N,None
   return I,None
 pn=ai;qn=na-ai;ps=at[ai-1]-at[0]if ai else 0;qs=at[-1]-at[ai]if ai<na else 0
 conf=pn>=6 and ps>=10 and qn>=7 and qs>=14
 if not conf:
  if lab=="spike_recovery":return lab,onset
  if qs>=14 and late-pre>0.25:return lab,onset
  return N,None
 return lab,onset
def main():
 e=os.environ.get;in_dir=e("MAKEFUN_INPUT_DIR","/input");out_dir=e("MAKEFUN_OUTPUT_DIR","/output")
 J=os.path.join;fi=math.isfinite
 os.makedirs(out_dir,exist_ok=True)
 try:
  names=sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
 except OSError:
  names=[]
 for fn in names:
  stem=fn[:-3]
  try:
   with open(J(in_dir,fn),"r",encoding="utf-8") as f:
    data=json.load(f)
   t=[float(x)for x in data["timestamps"]];v=[float(x)for x in data["values"]]
   pairs=sorted((a,b)for a,b in zip(t,v)if fi(a)and fi(b)and b>0)
   tt,vv=zip(*pairs)if pairs else([],[])
   lab,onset=c(tt,vv)
   if onset is not None:onset=min(max(onset,tt[0]),tt[-1])
  except Exception:
   lab,onset=I,None
  with open(J(out_dir,stem+".out"),"w",encoding="utf-8") as f:
   f.write(json.dumps({"label":lab,"onset_time":onset})+"\n")
if __name__=="__main__":
 main()
