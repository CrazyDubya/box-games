import json,threading,http.server,time,random
D='.'
lock=threading.Condition()
def fresh(n=0):
    return {'n':n,'turn':'DM','hp':20,'maxhp':20,'gold':0,'items':[],'scene':'The Dungeon Master is preparing your dungeon...','choices':[],'last':None,'roll':None,'log':[],'over':False,'result':None,'room':0,'mt':0}
S=fresh()
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
    def log_message(s,*a): pass
    def j(s,o):
        b=json.dumps(o).encode();s.send_response(200);s.send_header('Content-Type','application/json');s.send_header('Cache-Control','no-store');s.end_headers();s.wfile.write(b)
    def do_GET(s):
        if s.path.startswith('/api/state'):
            with lock: return s.j(S)
        if s.path.startswith('/api/dm_wait'):
            end=time.time()+35
            with lock:
                while time.time()<end and S['turn']!='DM': lock.wait(0.4)
                return s.j(S)
        return super().do_GET()
    def do_POST(s):
        global S
        L=int(s.headers.get('Content-Length',0));b=json.loads(s.rfile.read(L) or b'{}')
        with lock:
            if s.path=='/api/new': S=fresh(S['n']+1);lock.notify_all();return s.j(S)
            if s.path=='/api/act' and S['turn']=='S' and not S['over']:
                ch=None
                if 'text' in b: ch={'label':b['text'][:200],'risk':True}
                else:
                    i=int(b['i']);
                    if 0<=i<len(S['choices']): ch=S['choices'][i]
                if not ch: return s.j(S)
                S['last']=ch['label'];S['roll']=random.randint(1,20) if ch.get('risk') else None
                S['log'].append('> '+ch['label']+(' [d20: %d]'%S['roll'] if S['roll'] else ''))
                S['turn']='DM';S['mt']=time.time();lock.notify_all();return s.j(S)
            if s.path=='/api/dm':
                S['scene']=b['scene'];S['choices']=b.get('choices',[])
                S['hp']=max(0,min(S['maxhp'],S['hp']+b.get('hp_delta',0)));S['gold']+=b.get('gold_delta',0)
                for it in b.get('add_items',[]): S['items'].append(it)
                for it in b.get('remove_items',[]):
                    if it in S['items']: S['items'].remove(it)
                S['room']+=b.get('room_delta',0)
                S['log'].append(b['scene'][:160])
                if S['hp']<=0: S['over']=True;S['result']='YOU HAVE FALLEN'
                if b.get('over'): S['over']=True;S['result']=b.get('result','THE END')
                S['turn']='S';lock.notify_all();return s.j(S)
        s.j({})
http.server.ThreadingHTTPServer(('0.0.0.0',8080),H).serve_forever()
