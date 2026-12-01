#!/usr/bin/env python3
# Lineage Wars: turn-based Conway duel. usage: lw.py new | move <who> <text> | show
import json,sys,os,random,re
W,H,ROUNDS=20,12,25
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'lw_state.json')
def idx(c):
    m=re.fullmatch(r'([A-Ta-t])(\d{1,2})',c.strip())
    if not m: return None
    x=ord(m.group(1).upper())-65;y=int(m.group(2))-1
    return (x,y) if 0<=x<W and 0<=y<H else None
def new():
    g=[[0]*W for _ in range(H)]
    for x,y in [(5,4),(6,4),(4,5),(5,5),(5,6)]:
        g[y][x]=1; g[y][W-1-x]=2
    s=dict(grid=g,turn=1,round=1,next=1,zaps={'1':2,'2':2},log=[],over=False,winner=None)
    save(s);return s
def load(): return json.load(open(P))
def save(s): json.dump(s,open(P,'w'))
def step(g):
    n=[[0]*W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c=[]
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    if dx or dy:
                        xx,yy=x+dx,y+dy
                        if 0<=xx<W and 0<=yy<H and g[yy][xx]: c.append(g[yy][xx])
            if g[y][x] and len(c) in(2,3): n[y][x]=g[y][x]
            elif not g[y][x] and len(c)==3: n[y][x]=max(set(c),key=c.count)
    return n
def count(g):
    a=[0,0,0]
    for r in g:
        for v in r:a[v]+=1
    return a[1],a[2]
def move(s,who,text):
    if s['over']: return 'game over'
    if s['next']!=who: return 'not your turn'
    t=text.strip().split(); g=s['grid']; k=str(who)
    if not t: return 'empty move'
    cmd=t[0].lower()
    if cmd=='pass': note='passed'
    elif cmd in('zap','z') and len(t)==2:
        p=idx(t[1])
        if not p: return 'bad square'
        if s['zaps'][k]<1: return 'no zaps left'
        if g[p[1]][p[0]]==0: return 'nothing there to zap'
        g[p[1]][p[0]]=0; s['zaps'][k]-=1; note='zapped '+t[1].upper()
    else:
        p=idx(t[0])
        if not p: return 'bad square'
        if g[p[1]][p[0]]: return 'square taken'
        g[p[1]][p[0]]=who; note='placed '+t[0].upper()
    s['grid']=step(g)
    a,b=count(s['grid'])
    s['log'].append(f"R{s['round']} {'Stephen' if who==1 else 'Instinct'}: {note} -> {a}-{b}")
    if who==2: s['round']+=1
    s['next']=3-who; s['turn']+=1
    if s['round']>ROUNDS or a==0 or b==0:
        s['over']=True; s['winner']='Stephen' if a>b else 'Instinct' if b>a else 'draw'
    save(s); return 'ok'
if __name__=='__main__':
    c=sys.argv[1]
    if c=='new': s=new()
    elif c=='move': s=load();r=move(s,int(sys.argv[2]),' '.join(sys.argv[3:]));print(r)
    else: s=load()
    print(json.dumps(s))
