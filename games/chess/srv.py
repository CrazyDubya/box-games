import json,subprocess,threading,http.server,time,re
D='.'
lock=threading.Condition()
def new(base=300,inc=3):
    return {'moves':[],'n':S['n']+1 if 'S' in globals() else 0,'base':base,'inc':inc,'t':[base*1000,base*1000],'since':None,'result':None}
S=new()
def sf(moves,cmd):
    p=subprocess.Popen(['/usr/games/stockfish'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    o,_=p.communicate('position startpos moves '+' '.join(moves)+'\n'+cmd+'\nquit\n');return o
def info(moves):
    o=sf(moves,'d\ngo perft 1')
    legal=re.findall(r'^([a-h][1-8][a-h][1-8][qrbn]?): ',o,re.M)
    fen=re.search(r'Fen: (.*)',o).group(1)
    chk=re.search(r'Checkers:(.*)',o).group(1).strip()
    board=o.split('Fen:')[0].strip()
    return legal,fen,bool(chk),board
def tick():
    # caller holds lock
    if S['since'] and not S['result']:
        i=len(S['moves'])%2;el=(time.time()-S['since'])*1000
        if S['t'][i]-el<=0:
            S['t'][i]=0;S['result']='TIME. '+('AGENT (black) WINS ON TIME' if i==0 else 'STEPHEN (white) WINS ON TIME');S['since']=None;lock.notify_all()
def view():
    tick();o=dict(S);t=list(S['t'])
    if S['since'] and not S['result']:
        t[len(S['moves'])%2]=max(0,t[len(S['moves'])%2]-(time.time()-S['since'])*1000)
    o['t']=t;o['turn']='w' if len(S['moves'])%2==0 else 'b';return o
def play(uci,side):
    tick()
    if S['result'] or len(S['moves'])%2!=side: return 'not your turn or game over'
    legal,_,_,_=info(S['moves'])
    if uci not in legal: return 'illegal move'
    now=time.time()
    if S['since']: S['t'][side]-=(now-S['since'])*1000;S['t'][side]+=S['inc']*1000
    S['prev']=(list(S['t']),S['since']);S['mt']=now
    S['moves'].append(uci);S['since']=now
    l2,_,chk,_=info(S['moves'])
    if not l2:
        S['result']='CHECKMATE. '+('STEPHEN (white) WINS' if side==0 else 'AGENT (black) WINS') if chk else 'STALEMATE. DRAW'
        S['since']=None
    lock.notify_all();return None
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
    def log_message(s,*a): pass
    def j(s,o):
        b=json.dumps(o).encode();s.send_response(200);s.send_header('Content-Type','application/json');s.send_header('Cache-Control','no-store');s.end_headers();s.wfile.write(b)
    def do_GET(s):
        global S
        if s.path.startswith('/api/state'):
            with lock: return s.j(view())
        if s.path.startswith('/api/agent_wait'):
            end=time.time()+90
            with lock:
                while time.time()<end:
                    v=view()
                    if v['result'] or (v['turn']=='b' and time.time()-S.get('mt',0)>2.5): break
                    lock.wait(0.5)
                v=view()
                if v['turn']=='b' and not v['result'] and time.time()-S.get('mt',0)>2.5:
                    legal,fen,chk,board=info(S['moves']);v.update(legal=legal,fen=fen,in_check=chk,board=board)
                return s.j(v)
        return super().do_GET()
    def do_POST(s):
        global S
        L=int(s.headers.get('Content-Length',0));b=json.loads(s.rfile.read(L) or b'{}')
        with lock:
            if s.path=='/api/new':
                n=S['n']+1;S=new(int(b.get('base',300)),int(b.get('inc',3)));S['n']=n;lock.notify_all();return s.j(view())
            if s.path=='/api/undo':
                if S['moves'] and len(S['moves'])%2==1 and not S['result'] and time.time()-S.get('mt',0)<=2.5 and S.get('prev'):
                    S['moves'].pop();S['t'],S['since']=S['prev'];S['prev']=None
                    if len(S['moves'])==0: S['since']=None
                    lock.notify_all()
                return s.j(view())
            if s.path=='/api/move':
                e=play(b['uci'],0);return s.j({'error':e} if e else view())
            if s.path=='/api/agent_move':
                e=play(b['uci'],1);return s.j({'error':e} if e else view())
        s.j({})
http.server.ThreadingHTTPServer(('0.0.0.0',8078),H).serve_forever()
