# Embers of Vesk (port 8082): live DM protocol
Loop (via box shell, localhost:8082):
1. GET /api/bible once (world + tone).
2. Long-poll GET /api/dm_wait (22s). Returns {requests:[{id,kind,prompt,max_words,ambient,ctx}], events, state}.
3. For each request write text <= max_words in the stated voice, then POST /api/dm_fill {"fills":[{"id":"...","text":"..."}]} (batch all in one call).
The game never blocks: after 6s a built-in fallback line is shown; your text replaces it live when it lands (badge "live").
Ambient requests (kill, node, craft, night, level) have no fallback and drop after 45s: answer quickly or skip.
Priority: npc_* and floor/room first, then combat, then ambient. Also POST /api/dm_say {"text"} for free narration, /api/dm_give {"item":"potion"|"draught"|"salve"|...}.
Never change stats. Reveal NPC secrets only at trust>=3 (ctx.trust).
