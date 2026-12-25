# Work log

State: session under way since 25 Dec 02:28 UTC: two unbroken plays from day 1 to 120 run by themselves: read logs/long_a.log and logs/long_b.log in the scratch folder, then work from what they show

Polishing goes on in stretches until 1 January 2027, one after each time there is room to work. Any of them can be cut off in the middle, so:

## Every session
1. `tools/dev/session.sh check`. If the state line says "under way", the last stretch was cut off: find out what it was doing (the state line, the log below, the files that
   are not saved), see whether it left anything broken (does everything compile? half-made edits? does the test of that part pass?), mend that, and finish it before anything new.
   If the machine is a new one: clone the repository to /home/user/tidelight-repo, run `tools/setup.sh`, and read `docs/WORKING.md`.
2. `tools/dev/session.sh start "<what>"`. Then the first thing on the list that is not done. Look at the real game first (pictures, a play, a measurement), and put it higher or lower if it
   turns out to matter more or less than it says here. New faults that are found go on the list, the worst at the top.
3. One small piece at a time: make it, look at it in a picture (day and night, both sizes of writing if there is writing), run the tests of that part, then `session.sh done "<what>"`, which
   puts the code on GitHub. Never start something that cannot be put away in an hour. Nothing half-made is ever left in the project at the end of a piece.
4. When a few pieces are worth having: the whole suite (`tools/dev/suite.sh`, in the background, it goes on where it was cut off), `NOPUSH=1 tools/release.sh dry`, a look with `tools/dev/win.sh`,
   then `tools/release.sh "<what is new>"`, `tools/dev/live.sh`, and the Windows test (`tools/dev/ci.sh`). Only a build that has passed everything goes out: what people download always works.
   Put what is new at the top of PLAY/README.txt (it is written in the clone, README.txt).
5. `tools/dev/session.sh close "<what next>"`.

## What must stay true
- Space is used well: there is no limit on the size of the game, and nothing that makes it better is left out for its size. What is added is stored sensibly (nothing twice, nothing unused, sizes that
  suit how close it is seen), and `session.sh check` shows how much the build has grown since the last release, so that growth without a reason is noticed. GitHub itself takes no file over 100 MB: a pack
  that gets near that is split in two, as was done with the islands.
- Old saves load. Every pad takes any defence. The camera's angle does not change. Clean light is amber, corruption violet, people carry fire, the north is clear blue. No red and white on the lighthouse.
- Polish before new things: make better what is there. Something new only where a part is plainly missing something.
- No names, addresses or anything else about anybody in the files or the commits.

## The list, worst first
- [ ] **One unbroken play from day 1 to 120** (in stretches: `play.sh` with the save the last one ended on). Nobody has done it since the later defences, the evening-out of the nights and "word gets about" came. Problems, lost nights in a row, nights that cost nothing.
- [ ] **What a picture costs.** 628 pieces of cloud and 346 of plants are drawn one by one, and so are 188 small lights and glows. Drawn together they would cost a fraction. Measure with `--test-census` and `--test-perf` before and after; it has to look the same.
- [ ] **Every screen looked at again**, at 1280x720, 1600x900 and 1920x1080 and at both ends of the size of writing: writing on bright sea, pages that are nearly full (the page before the night), panels over each other, cut-off words.
- [ ] **The nineteen islands**, one or two at a time: the emptiest corners, repeated props, bare edges, water against the shore, each against its painting in art/scenes. Then their rooms.
- [ ] **Home, chapter by chapter**, by day, dusk and night: what still looks plain beside the paintings.
- [ ] **The great ones**: they cost nothing or everything. Each should press before it reaches the door, and say by what it does how to fight it.
- [ ] **Movement**: creatures at the bends and on the stairs, turning on the spot, getting stuck on each other; people and pets walking about by day; what happens when something is beaten.
- [ ] **Sound**: the three flares sound the same; what is new since (glass box, paint, feats, dark lanterns) borrows its sounds. Loudness and seams again.
- [ ] **The first ten days as somebody new**: is there always something to do, does each new thing come at a good moment, are there mornings with too many pages one after the other (also for an old save after an update)?
- [ ] **All the writing** read once from beginning to end: mistakes, things that are no longer true, the same thing said twice.
- [ ] **Random input** with new seeds on every chapter and island, and the controller through every page.
- [ ] **Size**: what is stored twice, sounds and pictures that could be stored better, models nobody sees up close.
- [ ] **Unused things and tidying**: dead code, warnings, old notes in docs/WORKING.md that are no longer true (what a frame costs, the size of the download).

## Done
<!-- log -->
- 25 Dec 02:30: The tools for working in stretches: tools/dev, this log
