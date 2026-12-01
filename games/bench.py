import time,hashlib,json
t=time.time();s=0
for i in range(3_000_000): s+=i*i%7
a=time.time()-t
t=time.time();h=b'x'
for i in range(200000): h=hashlib.sha256(h).digest()
b=time.time()-t
t=time.time();N=60;g=[[1 if (i*7+j*13)%5==0 else 0 for j in range(N)] for i in range(N)]
for _ in range(50):
    g=[[ (lambda k,a:(k==3 or (a and k==2)))(sum(g[(i+di)%N][(j+dj)%N] for di in(-1,0,1) for dj in(-1,0,1) if di or dj),g[i][j]) for j in range(N)] for i in range(N)]
c=time.time()-t
print(json.dumps({'loop3M_s':round(a,3),'sha200k_s':round(b,3),'life60x60x50_s':round(c,3)}))
