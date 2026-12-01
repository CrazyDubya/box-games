import json,threading,http.server,time,random,os,uuid
from data import *
D=os.path.dirname(os.path.abspath(__file__));SAVE=os.path.join(D,'save.json')
PORT=8082;FB_AFTER=6.0
lock=threading.Condition()
BIBLE="""WORLD BIBLE (Embers of Vesk). Setting: Vesk Hill, a hollowed mine. Below burns the Ember, a stone that remembers the dead. Above, Emberfall Camp sleeps on the roofs of drowned Cinderwick around the Hearth (a splinter of the Ember, lit 40 years, which Brannoc knows is feeding the Ember). Orrun Vesk, mine-lord, tried to bargain with the Ember for his dying queen Ysolde; the dead now serve him as the Hollow Court. Gorrath, captain of the Wardens (Ash Compact), still stands a watch no one relieved. Tone: grim, wry, earthy, specific senses (copper, smoke, wet stone). Never exceed the word limit in a request. Never invent rules or stat changes. Write in second person for rooms, in-voice quotes for NPCs. Keep each NPC consistent with their persona and secret; reveal secrets only slowly, at high trust. NPCs: Maera Quill (innkeeper), Brannoc Ashhand (smith, ex-Warden), Sister Ilse (herbalist, chronicler), Tobin Reed (teen scout, liar)."""
def mod(v): return (v-10)//2
G={} # gen requests by id
def rnd(a): return random.choice(a)
def new_state(n=0):
    return {'n':n,'phase':'create','ch':None,'day':1,'slot':0,'story':[],'log':[],'floors':{},'floor':0,'maxfloor':1,'px':0,'py':0,'combat':None,'modal':None,'lore':[],
            'trust':{k:0 for k in NPCS},'met':[],'flags':{},'scout':{},'over':False,'result':None,'dm':[],'steps':0,'gid':0,'npc':None,'xlog':[]}
S=new_state()
def say(t,k='sys'):
    S['log'].append({'k':k,'t':t});S['log']=S['log'][-60:]
def gen(kind,prompt,fb=None,who='DM',amb=False,words=45,ctxextra=None):
    S['gid']+=1;i='g%d_%d'%(S['n'],S['gid'])
    e={'id':i,'who':who,'text':'','src':'pending','amb':amb,'kind':kind,'t0':time.time()}
    S['story'].append(e);S['story']=S['story'][-40:]
    G[i]={'id':i,'kind':kind,'prompt':prompt,'words':words,'ctx':ctx(ctxextra),'fb':fb,'sent':False,'e':e,'amb':amb,'t0':time.time()}
    lock.notify_all();return i
def ctx(extra=None):
    c=S['ch'] or {}
    o={'player':c.get('name'),'role':ROLES.get(c.get('role'),{}).get('n'),'background':BGS.get(c.get('bg'),{}).get('n'),'level':c.get('lvl'),'hp':'%s/%s'%(c.get('hp'),c.get('maxhp')),'day':S['day'],'time':SLOTS[S['slot']],'phase':S['phase'],
       'floor':S['floor'] and FLOORNAME.get(S['floor']),'lore_found':list(S['lore']),'trust':S['trust'],'recent':[l['t'] for l in S['log'][-5:]]}
    if extra:o.update(extra)
    return o
def fb_tick():
    while True:
        time.sleep(.5)
        with lock:
            now=time.time()
            for i,g in list(G.items()):
                e=g['e']
                if e['src']=='pending':
                    if g['fb'] is not None and now-g['t0']>FB_AFTER: e['text']=g['fb'];e['src']='fallback';g['sent']=True
                    elif g['amb'] and now-g['t0']>45:
                        e['src']='gone'
                if now-g['t0']>600:G.pop(i,None)
            S['story']=[e for e in S['story'] if e['src']!='gone']
# ---------- items
def newi(i,q=0): return {'id':i,'q':q}
def iname(it):
    n=ITEMS[it['id']]['n']
    return ('Fine ' if it['q']>0 else 'Crude ' if it['q']<0 else '')+n
def wt(): return sum(ITEMS[i['id']]['wt'] for i in S['ch']['inv'])
def cap(): return 12+S['ch']['str']
def has(i,n=1): return sum(1 for x in S['ch']['inv'] if x['id']==i)>=n
def take(i,n=1):
    for _ in range(n):
        for k,x in enumerate(S['ch']['inv']):
            if x['id']==i: S['ch']['inv'].pop(k);break
def gain(i,q=0,quiet=False):
    if i.startswith('gold:'):
        g=int(i[5:]);S['ch']['gold']+=g;say('+%d gold'%g);return True
    if wt()+ITEMS[i]['wt']>cap(): say('Too heavy, left behind: '+ITEMS[i]['n']);return False
    S['ch']['inv'].append(newi(i,q))
    if not quiet: say('Gained: '+ITEMS[i]['n'])
    return True
def ac():
    c=S['ch'];a=10+mod(c['dex'])
    for s in('armor','charm'):
        e=c['eq'].get(s)
        if e:a+=ITEMS[e['id']].get('ac',0)+(1 if e['q']>0 and s=='armor' else 0)
    return a
def wdie():
    w=S['ch']['eq'].get('weapon')
    if not w:return 3,0,'fists'
    it=ITEMS[w['id']];return it['die'],it.get('bonus',0)+w['q'],iname(w)
def hpmax(): c=S['ch'];return 10+2*mod(c['con'])+4*(c['lvl']-1)
def add_lore(k):
    if k in S['lore']:return False
    S['lore'].append(k);say('CODEX: '+LORE[k][0]);S['dm'].append('lore: '+k);return True
def xp_up(x):
    c=S['ch'];c['xp']+=x;say('+%d XP'%x)
    while c['xp']>=c['lvl']*60:
        c['xp']-=c['lvl']*60;c['lvl']+=1;c[ROLES[c['role']]['stat']]+=1;c['maxhp']=hpmax();c['hp']=min(c['maxhp'],c['hp']+6)
        say('LEVEL UP! Level %d: +4 HP, +1 %s'%(c['lvl'],ROLES[c['role']]['stat'].upper()))
        gen('level','%s just reached level %d. One vivid sentence on what changes in how they carry themselves.'%(c['name'],c['lvl']),None,amb=True,words=30)
def advance(n=1):
    for _ in range(n):
        S['slot']+=1
        if S['slot']>3:S['slot']=0;S['day']+=1
# ---------- floors
W,H=13,9
def gen_floor(n):
    rr=random.Random(S['n']*100+n+int(time.time())%1000)
    g=[['#']*W for _ in range(H)];x,y=1,rr.randrange(1,H-1);g[y][x]='.';sx,sy=x,y;cells=[(x,y)]
    target=int(W*H*.46)
    while len(cells)<target:
        x,y=rr.choice(cells) if rr.random()<.15 else (x,y)
        dx,dy=rr.choice([(1,0),(-1,0),(0,1),(0,-1)])
        nx,ny=x+dx,y+dy
        if 1<=nx<W-1 and 1<=ny<H-1:
            x,y=nx,ny
            if g[y][x]=='#':g[y][x]='.';cells.append((x,y))
    cs=[c for c in cells if c!=(sx,sy)]
    cs.sort(key=lambda c:-(abs(c[0]-sx)+abs(c[1]-sy)))
    sp={}
    def put(c,d):
        sp['%d,%d'%c]=d
    sp['%d,%d'%(sx,sy)]={'t':'wp'}
    far=cs[0];cs.remove(far)
    if n<3:put(far,{'t':'down'})
    else:put(far,{'t':'monster','m':'orrun'})
    if n==2:
        b=cs[0];cs.remove(b);put(b,{'t':'monster','m':'gorrath'})
    rr.shuffle(cs);near=[c for c in cs if abs(c[0]-sx)+abs(c[1]-sy)>2];rr.shuffle(near)
    k=0
    for _ in range(5+n):put(near[k],{'t':'monster','m':rr.choice(FLOORMON[n])});k+=1
    for _ in range(2):put(near[k],{'t':'chest','loot':rr.choice([['iron','coal','gold:%d'%(4*n)],['draught','gold:%d'%(5*n)],['hidec','cloth','jerky'],['salve','resin','gold:%d'%(3*n)],['chain'] if n>1 else ['leather','bread']])});k+=1
    for kind in['ore','ore','herb','bone']:put(near[k],{'t':'node','kind':kind,'left':2});k+=1
    put(near[k],{'t':'shrine'});k+=1
    put(near[k],{'t':'tablet'});k+=1
    if n==2: put(near[k],{'t':'whistle'});k+=1
    if n==3: put(near[k],{'t':'tablet','lore':'ysolde'});k+=1
    return {'g':[''.join(r) for r in g],'sp':sp,'seen':[],'sx':sx,'sy':sy,'n':n}
def fl(): return S['floors'][str(S['floor'])]
def reveal():
    f=fl();r=2 if S['ch']['light']>0 else 1;seen=set(f['seen'])
    for dx in range(-r,r+1):
        for dy in range(-r,r+1):
            x,y=S['px']+dx,S['py']+dy
            if 0<=x<W and 0<=y<H and abs(dx)+abs(dy)<=r+1:seen.add('%d,%d'%(x,y))
    f['seen']=sorted(seen)
def restock(n):
    f=S['floors'].get(str(n))
    if not f:return
    cells=[(x,y) for y in range(H) for x in range(W) if f['g'][y][x]=='.' and '%d,%d'%(x,y) not in f['sp'] and abs(x-f['sx'])+abs(y-f['sy'])>2]
    random.shuffle(cells)
    for c in cells[:2]:f['sp']['%d,%d'%c]={'t':'monster','m':random.choice(FLOORMON[n][:3])}
    for c in cells[2:4]:f['sp']['%d,%d'%c]={'t':'node','kind':random.choice(['ore','herb','bone']),'left':2}
def enter_floor(n):
    S['floor']=n;S['maxfloor']=max(S['maxfloor'],n)
    if str(n) not in S['floors']:S['floors'][str(n)]=gen_floor(n);first=True
    else:first=False
    f=fl();S['px'],S['py']=f['sx'],f['sy'];S['phase']='dungeon';S['combat']=None
    if S['scout'].get(str(n)) and first:f['seen']=['%d,%d'%(x,y) for x in range(W) for y in range(H)]
    reveal();say('You enter %s.'%FLOORNAME[n])
    gen('floor','%s enters %s (floor %d of Vesk) for the %s time. Describe the arrival and the first thing they sense. Specific, grim, atmospheric.'%(S['ch']['name'],FLOORNAME[n],n,'first' if first else 'next'),rnd(ROOMFB['floor_enter']),words=55)
def tile_prompt(t,extra=''):
    return 'Describe what %s sees at this spot: %s. Floor: %s. %s'%(S['ch']['name'],t,FLOORNAME[S['floor']],extra)
# ---------- combat
def mon_turn():
    c=S['combat'];m=MON[c['m']];roll=random.randint(1,20)
    if roll+m['atk']>=ac():
        d=random.randint(1,m['dmg']);S['ch']['hp']-=d;say('%s hits you (d20 %d): -%d HP'%(m['n'],roll,d),'bad')
    else:say('%s misses (d20 %d).'%(m['n'],roll))
    if S['ch']['hp']<=0:die()
def die():
    S['ch']['hp']=0;S['over']=True;S['phase']='over';S['result']='YOU HAVE FALLEN. Emberfall will add your name to Maera\'s ledger.';say('Darkness takes you.','bad')
    gen('death','%s, a %s, died on %s of the Hollow. Write a short grim epitaph in Maera Quill\'s voice as she writes the name in her ledger.'%(S['ch']['name'],ROLES[S['ch']['role']]['n'],FLOORNAME.get(S['floor'],'the stair')),'Maera dips her pen. Another name, another date. She does not cross it out.',who='Maera',words=45)
def atk_roll(special=None):
    c=S['ch'];cb=S['combat'];m=MON[cb['m']];stat=ROLES[c['role']]['atk'];roll=random.randint(1,20)
    die_,bonus,wn=wdie();dmg_bonus=bonus+max(0,mod(c[stat]))+(2 if c['whet'] else 0)
    hit=roll==20 or roll+mod(c[stat])+2+(2 if special=='smite' else 0)>=m['ac']
    if special=='hex':
        d=random.randint(1,8)+max(0,mod(c['int']));say('Witchfire (no roll): %d damage'%d,'good');return d
    if hit:
        d=random.randint(1,die_)+dmg_bonus
        if roll==20:d*=2
        if special=='smite':d*=2
        if special=='stab':d*=3
        say('You strike (d20 %d): %d damage%s'%(roll,d,' CRIT!' if roll==20 else ''),'good');return d
    say('You miss (d20 %d).'%roll);return 0
def win_fight():
    c=S['ch'];cb=S['combat'];m=MON[cb['m']];f=fl()
    say('%s is slain!'%m['n'],'good');f['sp'].pop(cb['k'],None);xp_up(m['xp']);S['dm'].append('slain: '+m['n'])
    c['whet']=False
    for it,p in m['drop']:
        if random.random()<p:gain(it)
    if random.random()<.6:gain('gold:%d'%random.randint(2,5+S['floor']*2))
    gen('kill','%s killed %s (%s). One vivid line on the end of the fight and what is left behind.'%(c['name'],m['n'],'boss' if m.get('boss') else 'creature'),None,amb=True,words=35)
    if m.get('gear'):gain(m['gear'],1)
    S['combat']=None
    if cb['m']=='gorrath':S['flags']['boss2']=True;say('The stair is open. Something below stirs.')
    if cb['m']=='orrun':S['modal']={'t':'ending'};gen('ending_pre','Orrun Vesk, the Hollow King, has fallen. Ember light floods the throne room. Describe the moment before the player chooses what to do with the Ember. Mention Ysolde. 70 words.','The crown rolls and stops. The Ember rises in the dark behind the throne like a held breath, and every dead thing in Vesk turns to look at you.',words=70)
def act(b):
    a=b.get('a');c=S['ch']
    if a=='new':return 'new'
    if a=='create':
        if S['phase']!='create':return
        r=b.get('role');bg=b.get('bg');st=b.get('stats',{});name=(b.get('name') or 'Nameless')[:20]
        if r not in ROLES or bg not in BGS:return
        base={k:int(st.get(k,8)) for k in('str','dex','con','int')}
        if any(v<8 or v>15 for v in base.values()) or sum(v-8 for v in base.values())>10:return
        base[ROLES[r]['stat']]+=2;base[BGS[bg]['stat']]+=1
        ch={'name':name,'role':r,'bg':bg,'lvl':1,'xp':0,'gold':8,'inv':[],'eq':{'weapon':None,'armor':None,'charm':None},'fed':8,'light':0,'whet':False,'cd':0,'stab_used':False,'cdmax':0,**base}
        S['ch']=ch;ch['maxhp']=hpmax();ch['hp']=ch['maxhp']
        for i in ROLES[r]['kit']+BGS[bg]['items']:gain(i,quiet=True)
        if bg=='soldier':gain('leather',quiet=True)
        for k,it in enumerate(list(ch['inv'])):
            t=ITEMS[it['id']]['t']
            if t in('weapon','armor') and not ch['eq'][t]:ch['eq'][t]=it
        ch['inv']=[i for i in ch['inv'] if i not in ch['eq'].values()]
        if BGS[bg].get('lore'):add_lore(BGS[bg]['lore'])
        S['phase']='camp';say('Welcome to Emberfall Camp, %s.'%name)
        gen('camp_arrive','%s, a %s (%s), arrives at Emberfall Camp at dusk with 8 gold. Describe the camp: wagons ringed around a never-dying Hearth on the roofs of a drowned village, smoke, faces turning. Introduce the mood, not every NPC. 70 words.'%(name,ROLES[r]['n'],BGS[bg]['n']),'Wagons ring a fire that has not gone out in forty years. The roofs under your boots are older than the camp. Faces turn, measure you, and turn back to the flames.',words=70)
        S['slot']=2;return
    if S['over'] or not c:return
    ph=S['phase']
    # ---- camp actions
    if ph=='camp':
        if a=='talk':
            n=b.get('npc');t=b.get('topic','greet')
            if n not in NPCS:return
            N=NPCS[n];first=n not in S['met']
            if first:S['met'].append(n)
            S['npc']=n;txt=(b.get('text') or '')[:200]
            kind={'greet':'greet','lore':'lore','self':'self','say':'chat'}.get(t,'chat')
            if t=='say' and not txt:return
            tr=S['trust'][n];extra={'npc':N['n'],'npc_persona':N['persona'],'npc_secret_reveal_only_if_trust>=3':N['secret'],'npc_doing_now':N['doing'][S['slot']],'trust_with_player':tr,'first_meeting':first,'player_said':txt}
            pr={'greet':'Greet %s as %s. Mention what you are doing now. %s'%(c['name'],N['n'],'First meeting.' if first else 'You have met before; use trust level to set warmth.'),
                'lore':'%s answers when asked about the Hollow and its history. Reveal only what trust %d allows; hint at one lore fact from lore_found if relevant. Stay in voice.'%(N['n'],tr),
                'self':'%s answers when asked about themselves. At trust 3+ you may hint at your secret; otherwise deflect in character.'%N['n'],
                'chat':'%s replies in voice to the player saying: "%s". React to what they said directly, stay consistent with persona.'%(N['n'],txt)}[kind]
            S['xlog'].append(t)
            e=gen('npc_'+kind,pr,rnd(FB[n][kind]),who=N['n'],words=45,ctxextra=extra)
            S['dm'].append('talk: %s/%s'%(n,t))
            if n=='ilse' and tr>=1:add_lore('wardens_oath')
            if n=='brannoc' and tr>=3:add_lore('hearth')
            return
        if a=='gift':
            n=b.get('npc');i=int(b.get('i',-1))
            if n not in NPCS or not(0<=i<len(c['inv'])):return
            it=c['inv'][i];N=NPCS[n]
            if it['id'] in('whistle',) and n=='maera':
                c['inv'].pop(i);S['trust'][n]+=3;add_lore('pip');c['gold']+=15;say('Maera takes the whistle. She does not speak for a long time. +15 gold. Trust +3.','good')
                gen('npc_whistle','The player gives Maera Quill the tin whistle that belonged to her son Pip, who died on floor 2. Write her reaction, 55 words, restrained and devastating.','Her hand closes around it. "He bought that off a tinker in Harrow. Spent a week of wages." She turns to the wall and says nothing else for a while.',who='Maera',words=55,ctxextra={'npc':N['n'],'npc_persona':N['persona']})
                return
            if it['id'] in N['likes'] or it['id']=='tablet':
                c['inv'].pop(i);S['trust'][n]+=1;say('%s is glad of the %s. Trust %d.'%(N['n'],ITEMS[it['id']]['n'],S['trust'][n]),'good')
                gen('npc_gift','%s gives %s a %s as a gift. Write their reaction in voice. Trust is now %d.'%(c['name'],N['n'],ITEMS[it['id']]['n'],S['trust'][n]),'"Hm. Fair. That is useful. Thank you."' if n!='brannoc' else '"Hn. Good iron. Do not make a habit of it."',who=N['n'],words=35,ctxextra={'npc':N['n'],'npc_persona':N['persona']})
            else:say('%s has no use for that.'%N['n'])
            return
        if a=='buy':
            n=b.get('npc');i=b.get('item');N=NPCS.get(n)
            if not N or i not in N['shop']:return
            p=N['shop'][i]
            if c['gold']<p:say('Not enough gold.');return
            if gain(i):c['gold']-=p;say('Bought %s for %dg.'%(ITEMS[i]['n'],p))
            return
        if a=='scout':
            if c['gold']<15:say('Tobin wants 15 gold.');return
            nf=S['maxfloor']+0;t=str(min(3,nf+(1 if S['flags'].get('boss2') else 0)))
            c['gold']-=15;S['scout'][t]=True;say('Tobin sketches a map of floor %s for your next descent.'%t)
            gen('npc_scout','Tobin Reed sells the player a (partly true) scouting map of floor %s for 15 gold. Tobin\'s voice, cocky and slightly guilty. 40 words.'%t,'"Fifteen gold, honest map. Mostly honest. Okay, a third of it."',who='Tobin',words=40,ctxextra={'npc':'Tobin Reed','npc_persona':NPCS['tobin']['persona']});return
        if a=='sell':
            n=b.get('npc');i=int(b.get('i',-1));N=NPCS.get(n)
            if not N or not(0<=i<len(c['inv'])):return
            it=c['inv'][i]
            if it['id'] in N['buys']:c['inv'].pop(i);c['gold']+=2;say('Sold %s for 2g.'%ITEMS[it['id']]['n'])
            else:say('%s does not buy that.'%N['n'])
            return
        if a=='craft':
            r=next((x for x in RECIPES if x['id']==b.get('r')),None)
            if not r:return
            if 'trust' in r and S['trust'][r['trust'][0]]<r['trust'][1]:say('Brannoc will not forge that for a stranger. Earn his trust.');return
            if not all(has(k,v) for k,v in r['in'].items()):say('Missing materials.');return
            if wt()+ITEMS[r['out']]['wt']*r['n']-sum(ITEMS[k]['wt']*v for k,v in r['in'].items())>cap():say('Pack too heavy.');return
            for k,v in r['in'].items():take(k,v)
            q=0
            if r['st']=='forge':
                roll=random.randint(1,20)+mod(c['dex'])+mod(c['int'])+(2 if S['trust']['brannoc']>=2 else 0)
                q=1 if roll>=15 else -1 if roll<=5 else 0;say('Forge roll %d: %s'%(roll,'FINE work!' if q>0 else 'crude work.' if q<0 else 'sound work.'),'good' if q>=0 else 'bad')
            for _ in range(r['n']):gain(r['out'],q if ITEMS[r['out']]['t'] in('weapon','armor','charm') else 0,quiet=True)
            say('Crafted: %s'%ITEMS[r['out']]['n']);advance(1)
            gen('craft','%s crafts %s at the %s%s. One short, sensory line of the work.'%(c['name'],ITEMS[r['out']]['n'],r['st'],(' (%s result)'%('fine' if q>0 else 'crude' if q<0 else 'sound')) if r['st']=='forge' else ''),None,amb=True,words=30)
            return
        if a=='rest':
            if c['fed']>0:c['hp']=c['maxhp']
            c['fed']=max(0,c['fed']-2)
            while S['slot']!=0:advance(1)
            if c['fed']==0:say('You wake gaunt and hungry. Little healing.','bad')
            else:say('You sleep by the Hearth and wake restored.','good')
            c['cd']=0
            gen('night','%s sleeps at the Hearth and wakes at dawn on day %d. One strange, specific line about a dream or something overheard in the night. Hint at the Ember.'%(c['name'],S['day']),None,amb=True,words=40)
            return
        if a=='descend':
            n=int(b.get('floor',1))
            if n<1 or n>S['maxfloor']:return
            if c['light']<=0 and has('torch'):take('torch');c['light']=30;say('You light a torch.')
            for k in S['floors']:restock(int(k))
            advance(1);enter_floor(n);return
    # ---- both
    if a=='use':
        i=int(b.get('i',-1))
        if not(0<=i<len(c['inv'])):return
        it=c['inv'][i];d=ITEMS[it['id']];t=d['t']
        if t in('food','potion'):
            if 'heal' in d:c['hp']=min(c['maxhp'],c['hp']+d['heal'])
            if 'fed' in d:c['fed']=min(10,c['fed']+d['fed'])
            say('You use %s.'%d['n']);c['inv'].pop(i)
            if S['combat']:mon_turn()
        elif t=='torch':
            c['inv'].pop(i);c['light']=30;say('You light a fresh torch.');reveal() if S['phase']=='dungeon' else None
        elif t=='whet' and not c['whet']:
            c['inv'].pop(i);c['whet']=True;say('Whetstone rasps. Next fight: +2 damage.')
        return
    if a=='equip' and not S['combat']:
        i=int(b.get('i',-1))
        if not(0<=i<len(c['inv'])):return
        it=c['inv'][i];t=ITEMS[it['id']]['t']
        if t in('weapon','armor','charm'):
            old=c['eq'][t];c['eq'][t]=it;c['inv'].pop(i)
            if old:c['inv'].append(old)
            say('Equipped %s.'%iname(it))
        return
    if a=='drop':
        i=int(b.get('i',-1))
        if 0<=i<len(c['inv']) and c['inv'][i]['id']!='whistle':say('Dropped %s.'%ITEMS[c['inv'].pop(i)['id']]['n'])
        return
    # ---- dungeon actions
    if ph=='dungeon':
        cb=S['combat'];f=fl()
        if a=='move' and not cb and not S['modal']:
            x,y=int(b['x']),int(b['y'])
            if abs(x-S['px'])+abs(y-S['py'])!=1 or f['g'][y][x]=='#':return
            k='%d,%d'%(x,y);sp=f['sp'].get(k)
            S['steps']+=1
            c['light']=max(0,c['light']-1)
            if c['light']==0 and S['steps']%1==0:
                if has('torch'):take('torch');c['light']=30;say('Your torch gutters. You light another.')
            if S['steps']%6==0:
                c['fed']=max(0,c['fed']-1)
                if c['fed']==0:say('You are starving. Eat.','bad')
            if c['fed']==0:
                c['hp']-=1;say('Hunger gnaws: -1 HP','bad')
                if c['hp']<=0:die();return
            if sp and sp['t']=='monster':
                m=MON[sp['m']];S['combat']={'m':sp['m'],'hp':m['hp'],'k':k,'rd':0};c['stab_used']=False;say('%s blocks your way!'%m['n'],'bad');S['dm'].append('combat start: '+m['n'])
                gen('combat','%s (%s) faces %s on %s. One tense, specific line introducing the enemy (what it looks like, one odd detail).'%(c['name'],ROLES[c['role']]['n'],m['n'],FLOORNAME[S['floor']]),rnd(ROOMFB['monster']),words=40,ctxextra={'enemy':m['n'],'boss':bool(m.get('boss'))});return
            S['px'],S['py']=x,y;reveal()
            if sp:
                t=sp['t']
                if t=='chest':
                    say('You pry open a chest.')
                    for l in sp['loot']:gain(l)
                    del f['sp'][k];S['dm'].append('chest opened')
                    gen('chest','%s opens a chest on %s. Describe the chest and one detail about who left it. 40 words.'%(c['name'],FLOORNAME[S['floor']]),rnd(ROOMFB['chest']),words=40)
                elif t=='node':
                    kind=sp['kind'];it={'ore':['iron','coal'],'herb':['herb','herb'],'bone':['bone','resin']}[kind]
                    gain(rnd(it));sp['left']-=1
                    say('You gather from the %s.'%{'ore':'ore seam','herb':'grave-herb patch','bone':'bone pile'}[kind])
                    if sp['left']<=0:del f['sp'][k]
                    gen('node','%s harvests a %s on %s. One physical, specific line.'%(c['name'],kind,FLOORNAME[S['floor']]),rnd(ROOMFB['node']),amb=True,words=30)
                elif t=='tablet':
                    lid=sp.get('lore') or next((x for x in TABLETS if x not in S['lore']),None)
                    del f['sp'][k]
                    if lid:add_lore(lid);gen('tablet','%s reads a stone tablet. Write the tablet\'s inscription as a short in-world fragment about: %s. 45 words, archaic and eerie.'%(c['name'],LORE[lid][1][:140]),LORE[lid][1],words=50)
                    else:say('A worn tablet. You have read it all.')
                elif t=='whistle':
                    del f['sp'][k];gain('whistle');add_lore('pip');S['dm'].append('found whistle')
                    gen('whistle','%s finds a child\'s tin whistle and scratched writing on the wall of floor 2. It belonged to Maera\'s son Pip. 50 words, gentle, awful.'%c['name'],LORE['pip'][1],words=50)
                elif t=='shrine':S['modal']={'t':'shrine','k':k};gen('shrine','%s stands before a ruined shrine in the dark. Describe it. A hint that something answers prayers. 45 words.'%c['name'],rnd(ROOMFB['shrine']),words=45)
                elif t=='down':
                    if S['floor']==2 and not S['flags'].get('boss2'):say('The stair is held by Gorrath. He stands in your way.');S['px'],S['py']=S['px']-(x-S['px']),S['py']-(y-S['py']);return
                    enter_floor(S['floor']+1);return
                elif t=='wp':S['modal']={'t':'wp'}
            else:
                if random.random()<.12:gen('ambient','%s walks a dim passage on %s. One ambient sensory line (sound, smell, or draft), under 20 words.'%(c['name'],FLOORNAME[S['floor']]),rnd(ROOMFB['floor']),amb=True,words=20)
            return
        if a=='modal_wp':
            S['modal']=None
            if b.get('go')=='camp':
                c['fed']=max(0,c['fed']-1);advance(2);S['phase']='camp';S['floor']=0;say('You climb back to Emberfall Camp.')
                gen('return','%s returns to Emberfall Camp from the Hollow, day %d. Describe the camp\'s reaction in one or two sentences. Name one NPC.'%(c['name'],S['day']),'Smoke, voices, the Hearth. Someone pushes a bowl toward you without being asked.',words=45)
            return
        if a=='modal_shrine' and S['modal'] and S['modal']['t']=='shrine':
            k=S['modal']['k'];ch=b.get('c');S['modal']=None
            if ch=='leave':return
            f['sp'].pop(k,None)
            if ch=='offer':
                if c['gold']<5:say('You have nothing to offer.');return
                c['gold']-=5
            roll=random.randint(1,20)+(2 if ch=='offer' else 0)
            if roll>=14:c['hp']=c['maxhp'];c['fed']=min(10,c['fed']+3);say('The ash in the bowl glows. You are whole. (d20 %d)'%roll,'good')
            elif roll>=6:gain(rnd(['ember','herb','draught']));say('The shrine gives a gift. (d20 %d)'%roll,'good')
            else:c['hp']=max(1,c['hp']-4);say('The altar bites back: -4 HP. (d20 %d)'%roll,'bad')
            gen('shrine_res','%s %s at a shrine and rolled %d (high is good). Describe the shrine\'s answer in one eerie sentence.'%(c['name'],'prayed' if ch=='pray' else 'made an offering',roll),None,amb=True,words=35)
            return
        if a=='modal_end' and S['modal'] and S['modal']['t']=='ending':
            ch=b.get('c')
            if ch=='free' and 'ysolde' not in S['lore']:return
            S['modal']=None;S['over']=True;S['phase']='over'
            S['result']={'quench':'ENDING: THE QUENCHING. The Hearth dies. The dead lie down. Emberfall freezes and scatters.','carry':'ENDING: THE EMBER-BEARER. You carry the Ember out of Vesk. It is warm. It is remembering you.','free':'ENDING: YSOLDE\'S RELEASE. You give the Ember the one thing it never had: a goodbye.'}.get(ch,'THE END')
            fb={'quench':'You tip the Ember into the dark. The camp\'s Hearth gutters above you and goes out. Forty years of warmth leave the hill all at once.','carry':'The Ember settles into your chest like an old friend. You climb out into the rain. Behind you the Hollow sighs. Ahead is a long, bright, hungry road.','free':'You read Ysolde\'s letter aloud to the stone. The light folds, the dead exhale, and the hill is just a hill.'}[ch if ch in('quench','carry','free') else 'quench']
            gen('ending','%s, a %s, chooses to %s the Ember at the Throne of Ash. Write the ending, 90 words, dignified, specific to the character\'s history in the story. Include one line for Maera, Brannoc, Ilse and Tobin each if possible.'%(c['name'],ROLES[c['role']]['n'],{'quench':'quench','carry':'carry','free':'free Ysolde from'}.get(ch,'quench')),fb,words=90)
            return
        if cb:
            if a=='attack':
                d=atk_roll();cb['hp']-=d
                if cb['hp']<=0:win_fight();return
                mon_turn()
            elif a=='special':
                r=c['role']
                if r=='rogue':
                    if c['stab_used'] or cb['rd']>0:say('Backstab only works on the first round.');return
                    c['stab_used']=True;d=atk_roll('stab')
                elif c['cd']>0:say('Special on cooldown (%d).'%c['cd']);return
                elif r=='oath':c['cd']=3;d=atk_roll('smite')
                elif r=='witch':c['cd']=2;d=atk_roll('hex')
                elif r=='grave':
                    c['cd']=4;h=6+max(0,mod(c['con']));c['hp']=min(c['maxhp'],c['hp']+h);say('You mend: +%d HP'%h,'good');d=0
                cb['hp']-=d
                if cb['hp']<=0:win_fight();return
                cb['rd']+=1;mon_turn()
                if c['cd']>0 and r!='rogue':pass
                return
            elif a=='flee':
                r=random.randint(1,20);bonus=ITEMS[c['eq']['charm']['id']].get('flee',0) if c['eq'].get('charm') else 0
                if MON[cb['m']].get('boss'):say('You cannot flee a boss.');return
                if r+mod(c['dex'])+bonus>=10:say('You slip away (d20 %d).'%r);S['combat']=None
                else:say('Cannot escape (d20 %d)!'%r);mon_turn()
                return
            if S['combat']:
                S['combat']['rd']+=1
                if c['cd']>0 and a=='attack':c['cd']-=1
def view():
    o={k:S[k] for k in('n','phase','day','slot','log','floor','maxfloor','px','py','combat','modal','lore','trust','met','over','result','npc','flags')}
    o['slotname']=SLOTS[S['slot']];c=S['ch'];o['ch']=c
    o['story']=[e for e in S['story'] if not(e['amb'] and not e['text'])][-14:]
    if c:
        o['ac']=ac();o['wt']=wt();o['cap']=cap();o['inv_names']=[iname(i) for i in c['inv']]
    if S['phase']=='dungeon' and S['floor']:
        f=fl();o['map']=f['g'];o['seen']=f['seen'];o['sp']={k:v for k,v in f['sp'].items() if k in f['seen']};o['fname']=FLOORNAME[S['floor']]
    o['npcdoing']={k:N['doing'][S['slot']] for k,N in NPCS.items()}
    return o
STATIC={'items':ITEMS,'recipes':RECIPES,'roles':ROLES,'bgs':BGS,'mon':MON,'npcs':{k:{kk:vv for kk,vv in v.items() if kk in('n','ic','title','buys','likes','shop')} for k,v in NPCS.items()},'lore':{k:v for k,v in LORE.items()},'slots':SLOTS,'W':W,'H':H}
def save():
    try:json.dump(S,open(SAVE,'w'))
    except Exception:pass
class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=D,**k)
    def log_message(s,*a):pass
    def j(s,o):
        b=json.dumps(o).encode();s.send_response(200);s.send_header('Content-Type','application/json');s.send_header('Cache-Control','no-store');s.end_headers();s.wfile.write(b)
    def do_GET(s):
        if s.path.startswith('/api/state'):
            with lock:return s.j(view())
        if s.path.startswith('/api/static'):return s.j(STATIC)
        if s.path.startswith('/api/bible'):return s.j({'bible':BIBLE})
        if s.path.startswith('/api/dm_wait'):
            end=time.time()+22
            with lock:
                def pend():return [g for g in G.values() if not g['sent'] and g['e']['src']=='pending']
                while time.time()<end and not pend() and not S['dm']:lock.wait(0.4)
                reqs=[]
                for g in pend()[:6]:
                    g['sent']=True;reqs.append({'id':g['id'],'kind':g['kind'],'prompt':g['prompt'],'max_words':g['words'],'ambient':g['amb'],'ctx':g['ctx']})
                # also late upgrades: fallback entries not yet given to DM
                for g in G.values():
                    if g['e']['src']=='fallback' and not g.get('up') and time.time()-g['t0']<120 and len(reqs)<6:
                        g['up']=True;reqs.append({'id':g['id'],'kind':g['kind'],'prompt':g['prompt'],'max_words':g['words'],'ambient':g['amb'],'ctx':g['ctx'],'note':'fallback shown already; your text will replace it'})
                ev=list(S['dm']);S['dm']=[]
                return s.j({'requests':reqs,'events':ev,'phase':S['phase'],'state':view()})
        return super().do_GET()
    def do_POST(s):
        global S
        L=int(s.headers.get('Content-Length',0));b=json.loads(s.rfile.read(L) or b'{}')
        with lock:
            try:
                if s.path=='/api/act':
                    r=act(b)
                    if r=='new':S=new_state(S['n']+1);G.clear()
                    save();lock.notify_all();return s.j(view())
                if s.path=='/api/dm_fill':
                    fills=b.get('fills') or [b];n=0
                    for f in fills:
                        g=G.get(f.get('id'))
                        if g and f.get('text'):
                            g['e']['text']=str(f['text'])[:600];g['e']['src']='dm';g['sent']=True;n+=1
                    return s.j({'filled':n})
                if s.path=='/api/dm_say':say('DM: '+b['text'],'dm');S['story'].append({'id':'x%d'%time.time(),'who':'DM','text':b['text'],'src':'dm','amb':False,'kind':'say','t0':time.time()});return s.j({})
                if s.path=='/api/dm_give':
                    if S['ch']:gain(b['item'])
                    return s.j({})
            except Exception as ex:
                import traceback;traceback.print_exc();return s.j({'error':str(ex)})
        s.j({})
if __name__=='__main__':
    threading.Thread(target=fb_tick,daemon=True).start()
    http.server.ThreadingHTTPServer(('0.0.0.0',PORT),Hd).serve_forever()
