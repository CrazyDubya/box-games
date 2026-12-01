import json,threading,http.server,time,copy
D='.'
N=5
lock=threading.Condition()
def fresh(n=0): return {'lines':{},'boxes':{},'turn':'S','moves':[],'last':None,'n':n,'mt':0,'prev':None,'dl':None,'T':12,'over':False,'N':N}
T=12
S=fresh()
def valid(i):
    k,r,c=i[0],*map(int,i[1:].split(','))
    return (k=='h' and 0<=r<=N and 0<=c<N) or (k=='v' and 0<=r<N and 0<=c<=N)
def sides(r,c): return ['h%d,%d'%(r,c),'h%d,%d'%(r+1,c),'v%d,%d'%(r,c),'v%d,%d'%(r,c+1)]
def count(r,c): return sum(1 for s in sides(r,c) if s in S['lines'])
def score():
    a=list(S['boxes'].values());return {'S':a.count('S'),'A':a.count('A')}
def play(i,who):
    if S['over'] or S['turn']!=who: return 'not your turn or game over'
    if not valid(i) or i in S['lines']: return 'illegal line'
    S['prev']=copy.deepcopy({k:S[k] for k in ('lines','boxes','turn','moves','last','over')});S['mt']=time.time()
    S['lines'][i]=who;S['moves'].append(who+i);S['last']=i
    k,r,c=i[0],*map(int,i[1:].split(','))
    cand=[(r,c),(r-1,c)] if k=='h' else [(r,c),(r,c-1)]
    got=0
    for (br,bc) in cand:
        if 0<=br<N and 0<=bc<N and count(br,bc)==4 and '%d,%d'%(br,bc) not in S['boxes']:
            S['boxes']['%d,%d'%(br,bc)]=who;got+=1
    if len(S['boxes'])==N*N: S['over']=True
    elif not got: S['turn']='A' if who=='S' else 'S'
    S['dl']=time.time()+2.5+T if S['turn']=='A' and not S['over'] else None
    lock.notify_all();return None
def ascii_():
    o=[]
    for r in range(N+1):
        o.append('+'+''.join(('--' if 'h%d,%d'%(r,c) in S['lines'] else '  ')+'+' for c in range(N)))
        if r<N: o.append(''.join(('|' if 'v%d,%d'%(r,c) in S['lines'] else ' ')+(' '+S['boxes'].get('%d,%d'%(r,c),str(count(r,c)))) for c in range(N))+('|' if 'v%d,%d'%(r,N) in S['lines'] else ' '))
    return '\n'.join(o)
def view():
    o={k:S[k] for k in S if k!='prev'};o['now']=time.time();o['score']=score();return o
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
    def log_message(s,*a): pass
    def j(s,o):
        b=json.dumps(o).encode();s.send_response(200);s.send_header('Content-Type','application/json');s.send_header('Cache-Control','no-store');s.end_headers();s.wfile.write(b)
    def do_GET(s):
        if s.path.startswith('/api/state'):
            with lock: return s.j(view())
        if s.path.startswith('/api/agent_wait'):
            end=time.time()+55
            with lock:
                while time.time()<end and not S['over'] and not (S['turn']=='A' and time.time()-S['mt']>2.5): lock.wait(0.4)
                v=view()
                if S['turn']=='A' and not S['over'] and time.time()-S['mt']>2.5:
                    allL=[p+'%d,%d'%(r,c) for p in 'h' for r in range(N+1) for c in range(N)]+['v%d,%d'%(r,c) for r in range(N) for c in range(N+1)]
                    av=[l for l in allL if l not in S['lines']]
                    cap=[l for l in av if any(count(*b)==3 and '%d,%d'%b not in S['boxes'] for b in ([(int(l[1:].split(',')[0]),int(l[1:].split(',')[1])),(int(l[1:].split(',')[0])-1,int(l[1:].split(',')[1]))] if l[0]=='h' else [(int(l[1:].split(',')[0]),int(l[1:].split(',')[1])),(int(l[1:].split(',')[0]),int(l[1:].split(',')[1])-1)]) if 0<=b[0]<N and 0<=b[1]<N)]
                    def bad(l):
                        r,c=map(int,l[1:].split(','))
                        bs=[(r,c),(r-1,c)] if l[0]=='h' else [(r,c),(r,c-1)]
                        return any(0<=a<N and 0<=b<N and count(a,b)==2 and '%d,%d'%(a,b) not in S['boxes'] for a,b in bs)
                    v.update(board=ascii_(),available=av,capture=cap,safe=[l for l in av if l not in cap and not bad(l)])
                return s.j(v)
        return super().do_GET()
    def do_POST(s):
        global S
        L=int(s.headers.get('Content-Length',0));b=json.loads(s.rfile.read(L) or b'{}')
        with lock:
            if s.path=='/api/new': S=fresh(S['n']+1);lock.notify_all();return s.j(view())
            if s.path=='/api/undo':
                if S['prev'] and S['moves'] and S['moves'][-1][0]=='S' and time.time()-S['mt']<=2.5 and not S['over']:
                    S.update(S['prev']);S['prev']=None;S['dl']=None;lock.notify_all()
                return s.j(view())
            if s.path in('/api/move','/api/agent_move'):
                e=play(b['line'],'S' if s.path=='/api/move' else 'A');return s.j({'error':e} if e else view())
        s.j({})
import random
def auto():
    while True:
        time.sleep(0.3)
        with lock:
            if S['over'] or S['turn']!='A' or not S.get('dl') or time.time()<S['dl']: continue
            allL=['h%d,%d'%(r,c) for r in range(N+1) for c in range(N)]+['v%d,%d'%(r,c) for r in range(N) for c in range(N+1)]
            av=[l for l in allL if l not in S['lines']]
            def sc(l):
                k,r,c=l[0],*map(int,l[1:].split(','))
                bs=[(r,c),(r-1,c)] if k=='h' else [(r,c),(r,c-1)]
                cs=[count(a,b) for a,b in bs if 0<=a<N and 0<=b<N and '%d,%d'%(a,b) not in S['boxes']]
                return 0 if 3 in cs else (1 if 2 not in cs else 2)
            m=min(sc(l) for l in av);play(random.choice([l for l in av if sc(l)==m]),'A');S['auto']=S.get('auto',0)+1
threading.Thread(target=auto,daemon=True).start()
http.server.ThreadingHTTPServer(('0.0.0.0',8079),H).serve_forever()
