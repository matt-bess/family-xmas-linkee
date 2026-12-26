# Family Xmas Linkee: the 3D edition

`3d/` is a copy of the game with a 3D Christmas Eve room on the TV, new phone and question master screens, and a self-playing demo.
It uses the same Firebase project, family code, cards and game document as the page at the root, which is not changed.
Any screen can move between the two links in the middle of a game.

- Game: https://matt-bess.github.io/family-xmas-linkee/3d/
- Demo (made-up teams and cards, never touches the real game): https://matt-bess.github.io/family-xmas-linkee/3d/demo.html

Working on it, or adding a side game? Read [WORKING.md](WORKING.md) first.

## How the page is made

`3d/index.html` is generated. `tools/3d/src/build_page.py` takes the live game's `index.html` and applies about 100 exact, checked
replacements, so the engine stays the live game's own code. If the live page changes and a replacement no longer matches, the build
stops and says which one.

    tools/3d/build.sh 20261224-1      # a new build number each time, so open screens refresh themselves

| File in `tools/3d/src` | What it holds |
|---|---|
| `a-core.js`, `b-stage.js`, `b2-people.js`, `b3-marley.js`, `b4-play.js`, `b5-pics.js`, `b6-host.js`, `b7-party.js`, `c-play.js`, `c2-duel.js`, `c3-shot.js`, `d-show.js` | the TV scene, joined in that order into `3d/show.js` |
| `people.js` | the cartoon people: every look is a handful of small numbers, plus the poses they can strike |
| `dog.js` | Marley, in 3D |
| `cast.js`, `mates.js`, `mates.css`, `rec.js` | joining: pick characters, team or teammate, record a shout; several phones on one team |
| `pad.js` | the "Have a play" pad: phones make things happen on the TV between cards |
| `quick.js`, `quick.css`, `quick.txt` | Quick Shot, the fourth head to head, and its questions |
| `steal.js`, `steal.css` | Marley steals a spare letter |
| `host.js` | the quiz master's own character on the TV |
| `party.js` | the winners' party and the group photo |
| `flat.js` | what the simple scoreboard shows during a head to head |
| `theme.css`, `theme2.css` | styles for phones, then the question master and the TV's overlays |
| `views.js` | page layouts and the players' faces |
| `logic.js` | phone buzzer, throwing, ice, autocue, keys, and the link between the game and the TV scene |
| `duel.js` | head to head: rules, question master controls and phone screens |
| `sound.js` | plays `3d/sfx/*.mp3` (made by `art/sfx.py`, `sfx2.py` and `sfx3.py`) |
| `qr.json` | the QR code for the `/3d/` address |

Saves write `G.build` as the live page's build number (`ENGINE`) and `G.b3` as this edition's. Screens on the old link follow
`G.build`; screens here follow `G.b3`. If the live page gets a new build number, change `ENGINE` in `build_page.py` to match.

## Head to head

Between cards, one player picked at random from each team competes in Stop the clock, Follow the lights or Quick draw. Quick Shot
is for two players from two teams: the quiz master reads the question, first to shout it slides a coin away, and the last coin gone
means playing for the shot (`G.duel.g === "shot"`, coins left in `c`, rock, paper, scissors in `ph: "rps"`). The winner
gets a random letter for their team, but never the one that would finish LINKEE.

- `duel.js` runs the round on the question master's page, in `G.duel`. `G.phase` stays `won` or `dead` the whole time, so screens on
  the old link simply carry on. Each phone times its own player and reports in `teams/<id>.du`, once through Firebase and once as a
  plain web request, in case one of them has stalled.
- `c2-duel.js` is what the TV shows. The page hands it `hhView()` whenever anything changes.
- `G.hh === false` turns the random ones off, `G.hhn` counts how many goes each person has had, and `G.duel.by` is the question
  master screen in charge. If that screen goes quiet, another one takes over.

## People

Players pick a cartoon person, made from the choices in `people.js` (`LIST` and the colour lists). Everybody's look and name lives in
Firestore as `voices/a_<id>` with a list in `voices/a_index`, readable only by signed-in members. The question master can add a file of
people under People, and anyone can make one up on their phone. No real names, photos or looks are in this repo.

A team can play on several phones. `teams/<id>.dv` lists each phone with the people on it, `pl` is everyone on the team, buzzes go to
`buzzes/<team>` with who pressed, and answers are shared through `voices/n_<team>`.

Between cards the game keeps two more things in the game document: `G.steal` (Marley has run off with a letter; phones report a hit in
`teams/<id>.sl`) and `G.party` (the winners' party; the photo goes to `voices/party`).

## Pictures

`art/` holds the Blender (bpy) scripts for the room, the phone artwork and the dog. They were run in a workshop folder and have its
paths written in, so expect to edit those first. The room is rendered once in four light layers (fire, tree, moonlight, lamps) that
the TV mixes live.

## Keeping it smooth

Drawing is what costs. `people(T, { lite, k })` and `dog(T, K, { k, shells })` take a coarseness: the scoreboard uses 1.3 and 1.25, the side games 1.4 and up.
Beards, hands, hat brims and antlers stay fine, because they're thin. Shadows are redrawn every other frame, and the depth picture isn't resolved after
the multisampled one (`resolveDepthBuffer: false`), which alone was a sixth of every frame on Intel graphics. To see where the time goes on a real
laptop, wrap the passes in `EXT_disjoint_timer_query_webgl2` queries in the demo pages. A laptop that's locked or idle runs several times slower, so
measure while it's in use.

## Tests

`tests/wall.mjs` opens the TV, phones and question master together against the demo's stand-in database and drives them.
`rig-wall.html` has to sit beside `index.html` while testing. Don't publish it.
`w20.mjs` also needs `old-test.html` there: the live page's `index.html` with its three Firebase script tags swapped for `demo-db.js`.
`full.mjs` plays a whole evening from joining to the win. `w61.mjs` and `w65.mjs` take back a Right and a Wrong that were mistakes, at every awkward moment. `wk-linkee.mjs` and `wk-games.mjs` do the phone pages in WebKit, the engine iPhones use (`apt install webkit2gtk-driver xvfb`).
It checks that old and new screens can share one game.
`full.mjs` is the whole game played by real taps on five phones, the question master's screen and the TV, with every kind of round.
Head to head: `w23` plays all three games on three phones, `w28` and `w29` try the awkward cases, reloads and stalled connections,
`w26` steps the TV scene by hand, `w31` checks small and sideways phones, `w32` lets the demo play itself and `w33` watches memory.
`w35` tries the automatic picture quality on made-up machines, including a laptop that is saving its battery.
`w47` team photos, `w82` everyone seeing quick draw at once, `w83` the tunes, `w84` recording the quiz master's lines, `w85` catching Marley, `w48` and `w49` Quick Shot, `w50` the steal, `w51` the quiz master, `w52` the party, `w53` a TV that reloads mid-card.

## The big reveal, and choosing a game (24 Dec)

**The big reveal** is for the very first time the family sees it. The question master taps "Put the code on the TV", and the TV shows one
code to scan and nothing else. The code carries the family code after the `#`, so it never leaves the phone and nobody types anything.
When everybody's in, a giant present lands on the TV; shaking or flicking the phones opens it (about 12 seconds if everybody joins in), and
Marley jumps out into the living room.

- `src/reveal.js` is the page's side of it: the code (a small QR maker, checked by decoding its output), the phones, the question master's
  buttons, and `rvStep()`, which works out how far along it is. `src/reveal/gift-a.js`, `-b` and `-c` join up into `3d/gift.js`, which only
  draws: the box, the strips of paper that peel, the ribbon, the light, the burst.
- `voices/z_rv {id, ph, at, c, tag}` says where it's got to: `scan`, `gift`, `open`, `done` or `off`. Each phone reports in
  `voices/r_<phone> {rv, h, n, at}`: how hard it's being shaken and how much so far, never more than about twice a second.
- Sounds: `art/sfx8.py` and `art/tunes2.py`. The picture of the present on phones (`ui/gift.webp`) comes from `tests/giftpic.mjs`.
- Look at it on its own, a frame at a time: `node tests/gift.mjs tag`. The whole thing with three phones: `w86`. Scanning straight in: `w87`.

**Choosing a game** (`src/hub.js`). People say who they are once. Then the question master picks Linkee or a side game, and either the TV
draws the teams (`hbDraw()`) or people choose their own. It can be done again for every game.

- `voices/i_<phone> {k:"in", p:[people], at}` is who's on each phone, whatever they're playing.
- `voices/z_hub {id, ph, g, mode, A, T, at}` is what's been chosen: `who`, `draw`, `go` or `off`; `rand` or `own`; everyone in the hat; and the
  teams or sides. Phones see `go` and put themselves on the right team (`hbAdopt()`), or go off to the court.
- `games/tv.js` reads the same note, so whoever was drawn goes on the side they were drawn on.
- People who share a phone are always kept together. The quiz master sits out the quiz but not the side games. Test: `w88`.

**The booster pack.** Cards with `pack: "booster"` stay out of the deal until every other card's been played, or the question master opens the
pack early (`G.boost`). Test: `w89`.

## Side games (24 Dec): pickleball, Bauble Smash, Carols and crazy golf

`3d/games.html` is one page for both ends: choose **The TV** on the laptop and **A player** on each phone (the QR code opens `#play`). `3d/games-demo.html` is the same thing with a made-up database: a TV and two phones in one page, playing by itself.

- `src/games/pickle.js` the match (rules, ball, computer players, help levels, XP) and `smash.js` Bauble Smash: no drawing, so `tests/psim.mjs` and `tests/bsim.mjs` can play thousands of rallies to check the difficulty.
- `court.js` draws the court over a rendered picture (`gset/`, made by `art/court.py`, `cshoot.py`, `cfinal.py`, `cassets.py`); `smashview.js` the baubles; `tv.js` runs the TV; `pad.js` the phone; `net.js` the link between them.
- The phones talk straight to the TV over the house Wi-Fi (WebRTC). If the network won't allow it, the same messages go through Firestore and the game waits a little longer for each swing.
- Database notes, all in `voices/` so no rules change was needed: `pk_tv` (the TV is here), `pk_p_<phone>` and `pk_o_<phone>` (finding each other, and the slow route), `pk_xp` (everybody's points), `pk_hi` (Bauble Smash scores).
- Sounds: `art/sfx4.py` and `art/make_umpire.py` (Kokoro TTS, Apache 2.0).
- Build: `python3 src/games/build_games.py <build> <3d folder>`. Test: `tests/g.sh <tag> "$(cat tests/gs-singles.js)"`.

### Carols round the piano

Ten carols, up to four people at once. The notes slide down the lid of the piano on the TV, one strip for each player, and the phone is
three or four coloured keys. Judging, the streak multiplier, "Marley power" and the stars are all in `carol.js`, which draws nothing, so
`tests/csim.mjs` can play thousands of songs to check the difficulty.

Tellies on HDMI can run up to a third of a second late. Every game here works out how late from people's own taps and swings, and moves to meet them;
set `LATE=.25` when running `psim`, `bsim` or `csim` to check that still holds, and `tests/gs-late.js` does it in the browser.

- `band.js` plays the accompaniment and keeps the clock; the tune is played live, note by note, by whoever hits it, on their own
  instrument (piano, bells, strings, brass). Miss a note and you hear the gap.
- `piano.js` draws it all over a rendered picture (`pset/`, made by `art/piano.py`, `pshoot.py`, `pfinal.py`, `passets.py`); `stage.js` is
  the part it shares with the court; `carolview.js` runs a song on the TV.
- The music is ours: every tune, chord and word is typed out in `art/carols/songs.py`, and `make_songs.py` turns it into the arrangement,
  the `gsong/*.mp3` and the note charts. All ten carols are out of copyright. To add one, add it to `songs.py` and run `make_songs.py`.
- Scores are kept in `voices/pk_car`, next to the others.

### Crazy golf (24 Dec)

Nine holes round the snowy garden, for up to four people on their own balls, or two pairs taking turns with one (foursomes). It plugs in
through `extra.json`, like any newer game.

- `src/games/course.js` where everything is on each hole, for the physics, the models and the plan on the phones. `golf.js` how a ball rolls, bounces, jumps and drops, with the scoring: no drawing, so `golf/solve.mjs` can check that every hole can be done.
- `golf-scene.js` the garden; `golf-tv.js` whose go it is, the cameras, the calls and the scorecards; `golf-pad.js` the phone as a putter (pull back and let go, or hold the button and swing it).
- `tools/3d/golf/`: the models (`kit.py`, `links.py`, `yard.py`), the light (`world.py`) and `bake.py`, which path-traces the light into the models' colours and a light map, and writes `3d/golfset/`. About 27 minutes in full; `python3 bake.py fast` for a draft in three. `GOLFOUT=folder` writes somewhere else. Change a hole in `course.js` and it needs baking again.
- Sounds: `art/sfx9.py`, `art/tunes3.py` (Jolly Old Saint Nicholas, 1870s, as a bossa nova) and `golf/words.py`.
- Best rounds of nine are kept in `voices/pk_golf`.
- The hole: once a ball's caught, `Drop` in `golf.js` drops it down a cup three balls deep, in three dimensions (`tests/dropsim.mjs` tries thousands), and `peek()` in `golf-tv.js` looks down into it. `tests/gs-golf-cup.js` pictures it.
- Tests, from `tests/`: `./try.sh golf` makes a trial copy, then with `LKROOT=/home/claude/try3d`: `node g.mjs gs-golf.js` (a round of three; `NINE=1` for nine), `gs-golf-look.js` (every hole from the tee), `gs-golf-fx.js` (the special moments), `gs-golf-four.js` (foursomes, `"auto=0&phones=4"`), `gs-golf-drop.js`, `gs-golf-slow.js` (`"auto=0&rtc=0&lag=250"`), `gs-golf-swing.js`.

### Shuffleboard at the Marley Arms

Table shuffleboard in a snug pub on Christmas Eve: four stones a side, singles or teams of any size. The phone is the stone: slide it to line up,
then flick it up the screen. How fast the flick is, is how hard it goes (a gentle one stops well short, a big one sails off the end); curve the flick
and the stone curls the same way (`curl()` in `shuffle-rules.js`).

There are three more games on the same table, picked under "Which game?" on a phone: nearest the star (a star lands somewhere new every round), three
in a row (stop in a square to claim it, or to pinch it) and last one standing (everybody for themselves, one stone each, lose a bauble if you're off
the board or furthest from the end). Which of them are offered is the `"more"` list in `extra.json`.

- `shuffle-rules.js` is the sliding, knocking, scoring, how a flick's read (`reach`, `steady`, `curl`) and the computer player, with no pictures, so
  `tests/ssim.mjs` can play hundreds of games. A shot is worked out in full the moment it's let go and handed over as a film, so the TV knows when to
  go slowly and where to look. `shuffle-more.js` is the rules of the other three, and `shuffle-modes.js` how they're painted (the same few lines do the
  board and the map) and what's said after each stone.
- `shuffle-scene.js` is the pub, the stones, the people and Marley; `shuffle-tv.js` whose go it is, the camera, the map and the scoreboard;
  `shuffle-pad.js` the phone; `shuffle-snd.js` the sounds. Only the finished shot has to reach the TV.
- Singles with more people than two is winner stays on: whoever's been waiting longest plays next, and somebody new goes to the back of the queue.
- The pub (`pubset/`) is built and lit in Blender by `shuffle/pub.py` and `shuffle/bake.py` (about an hour on two cores). Its light is painted on in
  three layers, lamps, fire and fairy lights, that can be turned up and down. `shuffle/portrait.py` painted Marley, `shuffle/tree.py` the tree,
  `shuffle/sfx.py` made the sounds. The landlady's lines are in `shuffle/lines.py`; `shuffle/voice.py` says them, and `shuffle/landlady.py` keeps the best
  and puts her in the pub. A new moment is a new list in `lines.py`, then `python3 landlady.py say <name>`, `python3 landlady.py pub`, and
  `snd.tell("<name>")` in the game: everything she could say for it gets used before any comes round again.
- Tests, no pictures: `ssim.mjs` and `smore.mjs` (the rules), `scpu.mjs` and `scpu2.mjs` (how hard the computer is to beat), `shflick.mjs` (reading a
  flick on a slow phone). With pictures: `tests/st.sh` shows the pub on its own; `./try.sh shuffle` makes a trial copy (`./shtry.sh` puts it in
  `/home/claude/try-sh` with all three extra games on), then `LKROOT=<that folder> node g.mjs tag "$(cat gs-x.js)" "auto=0&phones=2" 1300 1000` with
  `gs-shuffle.js` (singles), `gs-shteam.js` (eight people), `gs-shone.js` (one against the computer), `gs-shplay.js` (a whole game, filmed),
  `gs-shmore.js` (`GAME=star|row|last N=2..8`), `gs-shlast.js` (somebody stopping half way), `gs-shqueue.js` (four at singles), `gs-shcurl.js` (curving),
  `gs-shsound.js` (the landlady), `gs-shdrop.js` (phones and TVs that come and go) and `gs-shphones.js` (every size of phone). `wk-shuffle.mjs` is the
  iPhone's engine. `sbot.js` is the pretend finger. `GAME=shuffle node w91.mjs` opens it from Linkee's chooser; on a slow machine it can draw the teams
  before the fifth pretend person has arrived, which isn't a fault.

## Credits

- Piano: **Salamander Grand Piano V3 by Alexander Holm**, Creative Commons Attribution 3.0 (https://creativecommons.org/licenses/by/3.0/).
  Used for the accompaniment and, one note in three, as the player's piano. Shortened and turned into MP3s.
- Bells, strings, brass, choir and percussion: FluidR3 GM by Frank Wen, MIT licence.
- The landlady: **Pocket TTS by Kyutai**, Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/), copying a made-up voice mixed from two of
  Kokoro's. The room was added afterwards.
- Voice of the umpire: Kokoro TTS, Apache 2.0. 3D: three.js, MIT. Fonts: Oswald and Gochi Hand, SIL Open Font Licence.

## 26 December: changing the TV, making themselves at home, new toys

- **Changing the TV.** Every screen on a phone in the side games has "Change the TV" (a little TV beside the × while playing), and so does Linkee's own page while the side games are on. Two taps on a game, or on Linkee, and it changes for everybody. `sheet()` in `games/pad.js`, `change()` in `games/tv.js`, `tvSheet()` and `tvGo()` in `side.js`; `voices/z_tv` has `sw: 1` when it's a swap. Tests: `gs-change.js`, `w117.mjs`.
- **The LINKEE button sleeps** until 0.9 seconds after question 1 appears (`bzHold()` in `logic.js`), so a thumb that was throwing sprouts can't buzz. Test: `w116.mjs`.
- **Making themselves at home** (`b9-idle.js`). After half a minute with nobody arriving, somebody sits in the armchair with Marley on their lap, and two others play a guess-the-face game on the rug (our own boards and faces). Test: `w115.mjs` (`N=7` for more people).
- **Marley's toys** (`toys` in `b3-marley.js`): his ball, a light-up football and a soft carrot. `icons.mjs` makes the pictures for the buttons.

## Boxing Day afternoon (26 Dec 2026)

- **Answers stay up** on the TV after a card's won or binned, until the next card's dealt or the question master taps "Let everybody play" (`G.play`, action `letplay`). The letter flies to the shelf with the answers still showing. A photo finish has its few seconds first.
- **Quick Shot has a countdown** in Linkee (`G.qsx`, 10, 15, 20 or 0 for no limit; `src/quick.js`, `src/c3-shot.js`), and **is a side game** too (`src/games/quick-tv.js`, `quick-pad.js`, `quick.css`), in the pub from shuffleboard. Buzz, say it, and the others judge. Test: `gs-quick.js`, `w121.mjs`.
- **Board games on the rug** (`GAMES9` in `src/b9-idle.js`): a sea battle, snakes and ladders and draughts besides the faces. Test: `w119.mjs`.
- **Odd things** happen in the waiting room and between cards (`src/b10-odd.js`). They're meant to be a surprise, so don't describe them to the family. Test: `w122.mjs`.
- **The tree's lit to the top** (`art/treetop.py`, already run; it won't run twice).
- **Singalong**: 24 old favourites besides the ten carols (`art/carols/songs2.py`, made with `make_songs.py`). Every one is out of copyright, tune and words. Nothing newer can go in, as the game holds the tune note by note on a public page.
- **Two Valleys shouts** (`art/valleys.py`, same speech maker as the others: Kokoro TTS, Apache 2.0).

