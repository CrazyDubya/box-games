# box-games

Small games built with Instinct on the Simular box, Dec 1 2026.

## Play in the browser (GitHub Pages)
Plasma Life, Lineage Life and Lineage Wars are static pages: `games/<name>/index.html`.

## Needs a live opponent
Chess, Dots and Boxes and Dungeon Master each have a small Python server (`srv.py`) that holds the game state. In the live sessions the opponent (Instinct) read the state through the server and moved by hand; the pages just show the board and send taps. Run one with `cd games/<name> && python3 srv.py` and open the port it prints or uses. Chess calls `/usr/games/stockfish` for move legality. Ports used: chess 8078, dots 8079.
Check the top of each srv.py for the port and paths. Run from inside the game folder.

## Layout
games/plasma-life, lineage-life, lineage-wars, chess, dots-and-boxes, dungeon-master (work in progress as of this commit), bench.py
