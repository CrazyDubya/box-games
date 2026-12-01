# static game data for Embers of Vesk
ITEMS={
 # weapons
 'sword':{'n':'Rusty sword','t':'weapon','die':6,'wt':2,'ic':'🗡️'},
 'dagger':{'n':'Notched dagger','t':'weapon','die':6,'wt':1,'ic':'🔪'},
 'staff':{'n':'Ash staff','t':'weapon','die':6,'wt':2,'ic':'🪄'},
 'spade':{'n':'Grave spade','t':'weapon','die':6,'wt':3,'ic':'⛏️'},
 'isword':{'n':'Iron sword','t':'weapon','die':8,'wt':3,'ic':'⚔️'},
 'spear':{'n':'Bone spear','t':'weapon','die':8,'wt':3,'ic':'🔱'},
 'eblade':{'n':'Ember blade','t':'weapon','die':10,'bonus':1,'wt':3,'ic':'🔥'},
 'gblade':{'n':"Gorrath's Warden-blade",'t':'weapon','die':10,'bonus':2,'wt':3,'ic':'🗿'},
 # armor
 'rags':{'n':'Ragged cloak','t':'armor','ac':1,'wt':1,'ic':'🧥'},
 'leather':{'n':'Leather jerkin','t':'armor','ac':2,'wt':3,'ic':'🦺'},
 'hide':{'n':'Hide armor','t':'armor','ac':3,'wt':4,'ic':'🛡️'},
 'chain':{'n':'Chain shirt','t':'armor','ac':4,'wt':5,'ic':'⛓️'},
 'scale':{'n':'Scale hauberk','t':'armor','ac':5,'wt':6,'ic':'🛡️'},
 # charms
 'ward':{'n':'Ember ward','t':'charm','ac':1,'wt':0,'ic':'📿'},
 'tooth':{'n':'Lucky tooth','t':'charm','flee':2,'wt':0,'ic':'🦷'},
 # consumables
 'bread':{'n':'Camp bread','t':'food','fed':3,'wt':1,'ic':'🍞'},
 'jerky':{'n':'Smoked jerky','t':'food','fed':4,'wt':1,'ic':'🥓'},
 'stew':{'n':'Hearth stew','t':'food','fed':6,'heal':4,'wt':1,'ic':'🍲'},
 'salve':{'n':'Herb salve','t':'potion','heal':7,'wt':1,'ic':'🧴'},
 'draught':{'n':'Healing draught','t':'potion','heal':12,'wt':1,'ic':'🧪'},
 'torch':{'n':'Torch','t':'torch','light':30,'wt':1,'ic':'🔦'},
 'whet':{'n':'Whetstone','t':'whet','wt':1,'ic':'🪨'},
 # materials
 'iron':{'n':'Iron scrap','t':'mat','wt':1,'ic':'🔩'},
 'coal':{'n':'Coal','t':'mat','wt':1,'ic':'⬛'},
 'bone':{'n':'Bone','t':'mat','wt':1,'ic':'🦴'},
 'hidec':{'n':'Cured hide','t':'mat','wt':1,'ic':'🟫'},
 'herb':{'n':'Grave-herb','t':'mat','wt':1,'ic':'🌿'},
 'resin':{'n':'Pine resin','t':'mat','wt':1,'ic':'🟡'},
 'cloth':{'n':'Cloth','t':'mat','wt':1,'ic':'🧵'},
 'raw':{'n':'Raw meat','t':'mat','wt':1,'ic':'🥩'},
 'ember':{'n':'Ember shard','t':'mat','wt':1,'ic':'💎'},
 # quest
 'whistle':{'n':"Pip's tin whistle",'t':'quest','wt':0,'ic':'🎺'},
}
RECIPES=[
 {'id':'torch','st':'hearth','out':'torch','n':2,'in':{'resin':1,'cloth':1},'d':'Two torches'},
 {'id':'stew','st':'hearth','out':'stew','n':1,'in':{'raw':1,'herb':1},'d':'Hearth stew (feeds and heals)'},
 {'id':'salve','st':'hearth','out':'salve','n':1,'in':{'herb':2,'cloth':1},'d':'Herb salve'},
 {'id':'whet','st':'forge','out':'whet','n':1,'in':{'iron':1,'coal':1},'d':'Whetstone (+2 damage, next fight)'},
 {'id':'hidea','st':'forge','out':'hide','n':1,'in':{'hidec':3,'cloth':1},'d':'Hide armor (AC 3)'},
 {'id':'spear','st':'forge','out':'spear','n':1,'in':{'bone':3,'resin':1},'d':'Bone spear (d8)'},
 {'id':'isword','st':'forge','out':'isword','n':1,'in':{'iron':3,'coal':1},'d':'Iron sword (d8)'},
 {'id':'scale','st':'forge','out':'scale','n':1,'in':{'iron':4,'hidec':1,'coal':2},'d':'Scale hauberk (AC 5)'},
 {'id':'ward','st':'forge','out':'ward','n':1,'in':{'ember':1,'bone':1},'d':'Ember ward (+1 AC)'},
 {'id':'eblade','st':'forge','out':'eblade','n':1,'in':{'iron':3,'ember':2,'coal':2},'d':"Ember blade (d10+1). Brannoc must trust you.",'trust':('brannoc',3)},
]
ROLES={
 'oath':{'n':'Oathblade','ic':'⚔️','stat':'str','atk':'str','sp':'Smite','spd':'Strike with sure aim for double damage. Cooldown 3.','blurb':'A sworn sword from a broken order. Hits hard, takes hits.','kit':['sword','leather','bread','torch','torch']},
 'rogue':{'n':'Cutpurse','ic':'🗝️','stat':'dex','atk':'dex','sp':'Backstab','spd':'Triple damage, but only the first round of a fight. Cooldown: once per fight.','blurb':'Quick hands, quicker exits. Lives off what others dropped.','kit':['dagger','rags','draught','bread','torch','torch']},
 'witch':{'n':'Hedge-witch','ic':'🔮','stat':'int','atk':'int','sp':'Hex','spd':'Witchfire that ignores armor: d8 + INT. Cooldown 2.','blurb':'Herbs, smoke and bad bargains. Cooks and crafts better.','kit':['staff','rags','salve','herb','herb','bread','torch','torch']},
 'grave':{'n':'Gravewarden','ic':'🪦','stat':'con','atk':'str','sp':'Mend','spd':'Heal 6 + CON mod in the field. Cooldown 4.','blurb':'Buries what rises. Hard to kill, harder to scare.','kit':['spade','rags','bread','bread','torch','torch']},
}
BGS={
 'farmer':{'n':'Hill-farmer','d':'Your fields went to ash-blight. +1 CON, extra bread.','stat':'con','items':['bread','bread']},
 'scribe':{'n':'Disgraced scribe','d':'You copied something you should not have. +1 INT, starts with a lore fragment.','stat':'int','items':[],'lore':'ember'},
 'soldier':{'n':'Deserter','d':'You walked away from a war. +1 STR, a better jerkin.','stat':'str','items':['jerky']},
 'poacher':{'n':'Poacher','d':'The lord\'s deer fed you for years. +1 DEX, hide and jerky.','stat':'dex','items':['hidec','jerky']},
}
MON={
 'rat':{'n':'Giant rat','hp':6,'ac':9,'atk':1,'dmg':4,'xp':10,'ic':'🐀','drop':[('raw',.5),('bone',.3)]},
 'moth':{'n':'Crypt moth swarm','hp':7,'ac':11,'atk':1,'dmg':4,'xp':12,'ic':'🦋','drop':[('cloth',.5)]},
 'skel':{'n':'Rattling skeleton','hp':11,'ac':11,'atk':2,'dmg':6,'xp':25,'ic':'💀','drop':[('bone',.9),('iron',.3)]},
 'gob':{'n':'Vesk goblin','hp':9,'ac':12,'atk':2,'dmg':5,'xp':20,'ic':'👺','drop':[('hidec',.6),('iron',.4),('raw',.3)]},
 'ghoul':{'n':'Hollow ghoul','hp':15,'ac':12,'atk':3,'dmg':6,'xp':35,'ic':'🧟','drop':[('raw',.8),('cloth',.4)]},
 'miner':{'n':'Ashen miner','hp':16,'ac':12,'atk':3,'dmg':7,'xp':40,'ic':'⛏️','drop':[('iron',.8),('coal',.8)]},
 'spider':{'n':'Cave spider','hp':13,'ac':13,'atk':3,'dmg':6,'xp':38,'ic':'🕷️','drop':[('hidec',.4),('resin',.5)]},
 'knight':{'n':'Bone knight','hp':22,'ac':14,'atk':4,'dmg':8,'xp':60,'ic':'☠️','drop':[('iron',.9),('bone',.9),('ember',.2)]},
 'hound':{'n':'Ember hound','hp':20,'ac':13,'atk':4,'dmg':8,'xp':55,'ic':'🐕','drop':[('raw',.7),('ember',.5),('coal',.5)]},
 'courtier':{'n':'Hollow courtier','hp':24,'ac':14,'atk':5,'dmg':8,'xp':70,'ic':'🎭','drop':[('ember',.6),('cloth',.8)]},
 'gorrath':{'n':'Gorrath, the Unrelieved','hp':40,'ac':14,'atk':5,'dmg':9,'xp':150,'ic':'🗿','boss':1,'drop':[('ember',1)],'gear':'gblade'},
 'orrun':{'n':'Orrun Vesk, the Hollow King','hp':60,'ac':15,'atk':6,'dmg':11,'xp':300,'ic':'👑','boss':1,'drop':[('ember',1)]},
}
FLOORMON={1:['rat','moth','skel','gob','ghoul'],2:['skel','ghoul','miner','spider','knight'],3:['miner','knight','hound','courtier']}
FLOORNAME={1:'The Upper Crypts',2:'The Ashen Halls',3:'The Throne of Ash'}
LORE={
 'ember':('The Ember','Under Vesk Hill burns a stone that needs no fuel. Miners called it the Ember. It does not warm so much as remember: hold an ember-shard and you hear a stranger\'s last day.'),
 'orrun':('Orrun Vesk','Orrun, lord of the mines, dug the hill hollow for ember-ore and grew rich, then lonely. He never forgave the Ember for what it cost him, and never stopped digging toward it.'),
 'ysolde':('Ysolde\'s Letter','"My king, the cough is in my bones. Do not take it to the Ember. Do not ask it for me. It will say yes, and you will not like how." Unsent. The wax is pressed with a crown.'),
 'compact':('The Ash Compact','When the dead began to walk the mines, twelve Wardens swore the Ash Compact: seal the stair, keep one fire lit above, and let the Ember\'s hunger point down, never out.'),
 'gorrath':('Gorrath the Unrelieved','Gorrath was captain of the Wardens and stood the last watch when the others fell back. No one came to relieve him. He is still on duty, and still furious about it.'),
 'cinderwick':('Cinderwick','There was a village here, Cinderwick, forty-odd houses. The night the seals cracked the ground took it. Emberfall Camp sleeps on its rooftops, and no one likes to say so.'),
 'courtiers':('The Hollow Court','Orrun\'s servants died at their posts and still hold them. They bow to the living, and mean it, and then they kill you politely.'),
 'wardens_oath':('Warden\'s Oath','"I keep the fire so the fire keeps what is below." Carved over every Warden door. Sister Ilse says the oath says nothing of who is keeping whom.'),
 'hearth':('The Hearth','The camp Hearth has burned for forty years without fuel being added to it. It is a splinter of the Ember. Every night it is lit, the Ember below is fed a little. The camp is not guarding the Hollow. It is the lure.'),
 'pip':('Pip\'s Last Note','Scratched on a wall: "Mum, found the second stair. It is warm down here. Warmer than home. I am not scared. I think I can hear singing." The tin whistle lies beside it.'),
}
TABLETS=['ember','orrun','compact','gorrath','cinderwick','courtiers']
NPCS={
 'maera':{'n':'Maera Quill','ic':'👩‍🍳','title':'Innkeeper and cook','buys':['raw','herb'],'likes':['stew','bread','jerky'],
  'persona':'Blunt, warm, runs the hearth kitchen. Lost her son Pip to the Hollow two winters ago and will not say so unprompted. Keeps a ledger of every delver who went down and did not come back. Calls everyone "love" and does not mean it softly.',
  'secret':'Her ledger has 212 names. She quietly writes the date next to each, and has never crossed one out.',
  'doing':['Kneading dough by the hearth before dawn.','Ladling stew and arguing with a delver about the bill.','Wiping the long table, humming something sad.','Counting the ledger by candle, door half-shut.'],
  'shop':{'bread':3,'jerky':5,'torch':4,'resin':2,'cloth':2}},
 'brannoc':{'n':'Brannoc Ashhand','ic':'🔨','title':'Smith','buys':['iron','coal','bone','hidec','ember'],'likes':['iron','coal','ember'],
  'persona':'One-eyed ex-Warden, ash-grey beard, speaks in short grunts and sudden long confessions. Hates being thanked. Respects people who come back.',
  'secret':'He knows the Hearth is part of the Ember and has kept it lit anyway, because the camp would freeze without it.',
  'doing':['Banking the forge, hammering nothing in particular.','Working iron, sparks everywhere, ignores you for a count of ten.','Sharpening a Warden-blade he never lets anyone touch.','Staring into the forge like it owes him money.'],
  'shop':{'iron':4,'coal':3}},
 'ilse':{'n':'Sister Ilse','ic':'🕯️','title':'Herbalist and chronicler','buys':['herb','cloth'],'likes':['herb','salve'],
  'persona':'Gentle, precise, a lapsed Warden-chaplain who writes the camp\'s history on strips of birch bark. Afraid of fire in a camp built around one. Asks questions as if she already knows the answer.',
  'secret':'She has begun to suspect the Hearth is not what it seems and is afraid to ask Brannoc.',
  'doing':['Gathering herbs at the camp edge in the grey light.','Grinding roots under an awning.','Reading birch-bark scrolls with a magnifying glass.','Praying toward the Hearth, then away from it.'],
  'shop':{'salve':8,'herb':3}},
 'tobin':{'n':'Tobin Reed','ic':'🧢','title':'Scout (age 13, claims 16)','buys':['bone','raw'],'likes':['jerky','bone'],
  'persona':'Cocky teenage scout who runs messages and sells rumors. Lies for fun and tells the truth when it counts. Idolizes whoever just came back alive. Terrified of the second floor and will never admit it.',
  'secret':'He saw Pip alive on the second floor and ran. He has told no one.',
  'doing':['Asleep on a barrel.','Playing knucklebones with a coin he does not own.','Practicing knife tricks, dropping the knife.','Watching the tree line with a face that is not 16.'],
  'shop':{}},
}
SLOTS=['Dawn','Midday','Dusk','Night']
FB={ # fallback lines by npc and kind
 'maera':{'greet':['"Sit, love. Stew is hot and I am not."','"You look like death on a plate. Eat."','"Back again. Good. The ledger is a long enough book."'],
  'lore':['"The Hollow was a mine once. Now it is a mouth. Mind what you feed it."','"Old Brannoc says the hill is hungry. Brannoc says a lot when he is drinking."','"Forty years this camp has stood. Nobody ever asks what it stands on."'],
  'self':['"Me? I cook. That is all anyone needs to know."','"I had a boy. Pip. He wanted to be a delver. Mind your own business, love."','"I keep a book. Names. Do not ask what for."'],
  'chat':['"Hm. Eat something and say that again."','"Careful, love. Down there words are cheap and mistakes are not."']},
 'brannoc':{'greet':['"Hn."','"Forge is hot. Do not touch anything."','"Still alive. Surprising."'],
  'lore':['"The Wardens kept a fire. That is all. Keep the fire."','"Hill was lit from the inside long before I was born. Forget it."','"There is iron in the dead. Take it. They have no use."'],
  'self':['"Lost the eye to a Warden-blade. Mine. Do not ask."','"I was a Warden. Then I was a smith. Smith is easier."','"I hammer. It keeps my hands from thinking."'],
  'chat':['"Grunt. Say it plain."','"If you want it forged, bring me iron. If you want comfort, find Maera."']},
 'ilse':{'greet':['"Peace, traveller. Your boots tell me you have been below."','"Ah. You are here. I had hoped you would be."','"Mind the smoke. I never get used to it."'],
  'lore':['"The Wardens sealed the stair and swore to keep one fire. I record the oath, not the arithmetic."','"Bring me what you find on stone. Tablets. I will tell you what they cost."','"Vesk is not cursed. It is remembered, which is worse."'],
  'self':['"I was a chaplain. Now I am a clerk of ashes."','"I write the camp\'s history on bark. Bark burns. I find that honest."','"I am frightened of the Hearth. Do not tell Brannoc."'],
  'chat':['"Hm. Say more. I am listening."','"A careful thought. Write it down before it leaves you."']},
 'tobin':{'greet':['"Hey! You alive? Cool. Cool cool cool."','"I could have gone down, y\'know. Did not feel like it."','"Psst. Got a rumor. Costs one jerky. Or a true story."'],
  'lore':['"Second floor has a hall that sings. Everyone says I made it up. I did not."','"There is a guy in a crown on the third floor. Everyone says so. Nobody has seen him."','"The skeletons do not like it when you hum."'],
  'self':['"I\'m sixteen. Practically. Ask anyone."','"I scout. Mostly. I run messages. Mostly."','"Do not tell Maera I know what happened to Pip. I do not. I just know."'],
  'chat':['"Ha! Funny. Or you meant it. Hard to tell."','"Keep walking, delver. The hill likes it."']},
}
ROOMFB={
 'floor':['Cold stone, old copper, the drip of somewhere far off.','Dust and bone-meal. Your light draws long shadows from the walls.','A low passage, its roof black with old soot.','The air tastes of struck flint.'],
 'monster':['Something shifts in the dark ahead.','A scrape. A breath. The thing has noticed you.'],
 'chest':['A chest squats here, the lid warped by old damp.'],
 'node':['A seam of something worth taking runs through the wall.'],
 'tablet':['A slab of black stone, scored with cramped letters.'],
 'shrine':['A cracked altar, a bowl of cold ash, a name scraped off the stone.'],
 'floor_enter':['You descend. The air changes. It is warmer, and you wish it were not.','The stair ends in dust and a darkness that watches back.'],
 'wp':['A scorched ring where someone once lit a fire and lived.'],
}
