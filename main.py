import os,json,time,urllib.request as U
D=((-1,-1),(-1,1),(1,-1),(1,1))
def q(r,c):return r*4+(c-(r%2==0))//2 if 0<=r<8 and 0<=c<8 and(r+c)%2 else -1
S=[];J=[];P=[];G=[]
for i in range(32):
 r=i//4;c=(i%4)*2+(1-r%2);S.append([q(r+a,c+b) for a,b in D]);J.append([q(r+2*a,c+2*b) for a,b in D]);P.append((7-r)*5+(3 if 2<=c<=5 else 0)+(4 if r==7 else 0));G.append(4 if 2<=r<=5 and 2<=c<=5 else 0)
def bits(x):
 while x:
  l=x&-x;yield l.bit_length()-1;x^=l
def gen(w,k,b,K,s):
 om,ok=(w,k) if s==0 else (b,K);op=(b|K) if s==0 else (w|k);oc=w|k|b|K;cp=[];ms=[]
 def dfs(p,pa,tk,kg):
  ex=0
  for d in range(4):
   if not kg and d//2!=s:continue
   m=S[p][d];l=J[p][d]
   if m<0 or l<0 or not(op>>m)&1 or(tk>>m)&1 or((oc&~tk)>>l)&1:continue
   ex=1
   if not kg and l//4==(0 if s==0 else 7):cp.append((pa+(l,),tk|(1<<m)))
   else:dfs(l,pa+(l,),tk|(1<<m),kg)
  if not ex and len(pa)>1:cp.append((pa,tk))
 for x in bits(om|ok):
  dfs(x,(x,),0,(ok>>x)&1);kg=(ok>>x)&1
  for d in range(4):
   if not kg and d//2!=s:continue
   l=S[x][d]
   if l>=0 and not(oc>>l)&1:ms.append(((x,l),0))
 if cp:return cp
 return ms
def app(st,s,pa,tk):
 a=list(st);f=pa[0];t=pa[-1];i=s*2;j=i+1
 if(a[i]>>f)&1:
  a[i]&=~(1<<f);a[j if t//4==(0 if s==0 else 7) else i]|=1<<t
 else:a[j]&=~(1<<f);a[j]|=1<<t
 o=2-s*2;a[o]&=~tk;a[o+1]&=~tk
 return tuple(a)
def ev(w,k,b,K):
 v=0
 for x,t,a in((w,100,P),(b,-100,P),(k,175,G),(K,-175,G)):
  while x:
   l=x&-x;i=l.bit_length()-1;v+=t+a[i] if t>0 else t-a[i^28];x^=l
 return v
B=[0];N=[0];T={}
def sr(w,k,b,K,s,d,a,be,ck):
 N[0]+=1
 if N[0]>B[0]:raise TimeoutError
 mv=gen(w,k,b,K,s)
 if not mv:return -9999+d
 if ck>=80:return 0
 if d==0:
  st=ev(w,k,b,K)*(1 if s==0 else -1)
  if st>=be:return be
  a=max(a,st)
  for pa,tk in mv:
   if tk:
    v=-sr(*app((w,k,b,K),s,pa,tk),1-s,0,-be,-a,0)
    if v>=be:return be
    if v>a:a=v
  return a
 z=(w,k,b,K,s,d)
 if z in T:return T[z]
 r2=-10**9
 for pa,tk in mv:
  v=-sr(*app((w,k,b,K),s,pa,tk),1-s,d-1,-be,-a,0 if tk else ck+1)
  if v>r2:r2=v
  if r2>a:a=r2
  if a>=be:break
 T[z]=r2
 return r2
def best(st,s):
 mv=gen(*st,s)
 if len(mv)==1:return mv[0]
 pc=sum(map(int.bit_count,st))
 B[0]=15000 if pc>16 else 25000 if pc>10 else 40000
 N[0]=0;T.clear();bm=mv[0]
 try:
  for d in range(1,9):
   sc=[]
   for m in mv:
    v=-sr(*app(st,s,m[0],m[1]),1-s,d-1,-10**9,10**9,0 if m[1] else 1)
    sc.append((v,m))
   sc.sort(key=lambda z:(-z[0],z[1][0]));bm=sc[0][1]
 except TimeoutError:pass
 return bm
def nm(i):
 r=i//4;c=(i%4)*2+(1-r%2);return chr(97+c)+str(8-r)
def parse(st,sw=0,fl=0):
 bd=st.get('board',st.get('fen',st.get('position','')));w=k=b=K=0
 def put(ch,i):
  nonlocal w,k,b,K
  if fl:i=31-i
  if ch=='w':w|=1<<i
  elif ch=='W':k|=1<<i
  elif ch in 'br':b|=1<<i
  elif ch in 'BR':K|=1<<i
 if isinstance(bd,str):
  if len(bd)==64:
   for n,ch in enumerate(bd):
    r,c=n//8,n%8
    if(r+c)%2:put(ch,q(r,c))
  elif len(bd)==32:
   for i,ch in enumerate(bd):put(ch,i)
 t=str(st.get('turn',st.get('to_move','white'))).lower();s=0 if t[0] in'w0' or t=='red' else 1
 if sw:w,k,b,K,s=b,K,w,k,1-s
 return w,k,b,K,s
URL=os.environ.get('MAKEFUN_ENV_URL','')
def post(p,d=None):
 r=U.Request(URL+p,data=b'' if d is None else json.dumps(d).encode())
 with U.urlopen(r,timeout=15) as f:return json.load(f)
def main():
 if not URL:print('no env');return 1
 st=post('/game')
 while True:
  if st.get('status') in('finished','done','over','ended') or st.get('winner') or st.get('game_over'):break
  y=st.get('you',st.get('player',st.get('color')))
  w,k,b,K,s=parse(st)
  if y is not None and s!=(0 if str(y).lower() in('white','w','0','red') else 1):
   time.sleep(.5);st=post('/game');continue
  lm=st.get('legal_moves') or st.get('legalMoves') or []
  if lm:
   mine={''.join(map(nm,m[0])) for m in gen(w,k,b,K,s)}
   if mine!=set(lm):
    a=parse(st,1,0)
    if {''.join(map(nm,m[0])) for m in gen(*a[:4],a[4])}==set(lm):w,k,b,K,s=a
  mv=best((w,k,b,K),s);st=post('/move',{'move':''.join(map(nm,mv[0]))})
  if 'board' not in st and 'fen' not in st:st=post('/game')
 return 0
if __name__=='__main__':raise SystemExit(main())
