# Task: the Keeper's Journal and the Keeper's daily request (your copy: work/journal)

Two pieces that give the home day more to do and more to read. Read first: DESIGN_120_DAYS.md, scripts/game/game.gd (how a day runs, the action
bar, dialogs, saving), scripts/ui/hud.gd and ui.gd (the look of panels), scripts/g.gd (state, saves, creatures, pets), scripts/explore/levels.gd
(NOTES, RELICS, DEFS), scripts/game/nights.gd, scripts/game/director.gd (night statistics).

## The Journal: `scripts/game/journal.gd`, `class_name Journal`
A beautiful parchment book that opens from a "Journal" button on the home action bar by day and with the J key, at home and out on a trip (time
must stand still while it is open; Esc, J or a button closes it). Two facing pages, brass corners, ribbon tabs down the side or along the top, pages that turn
with a small animation. Sections:
- Notes: every lore note in Levels.NOTES, by island, in the order that tells the story. Found ones can be read in full in a handwritten-feeling
  layout; missing ones show as a torn stub saying which island it is on, without giving away the text. A "new" mark until read.
- Relics: the five relics with picture, what each one does, and for missing ones a hint that helps the player find it.
- Creatures: the sea creatures met so far, each with its picture, how many were sent back to the sea in this game, how it behaves and what works
  against it. Every statement must be true in the code (check armour, speed, flying, shells, how bells, lamps and harpoons treat it).
  Unmet ones are dark shapes with "?". Count kills per kind in the saved state.
- Pets and fish: which are found, what each does, where the others may be.
- Islands: each trip island with its picture, how much of it has been found (done out of total), which day it opens.
- Nights: the nights lived through with their names, what the weather was, Light lost, best defence; tonight; later ones hidden.
Make adding another section easy: a list of {id, title, icon, build: Callable}. A public `Journal.open(game, section := "")` and
`Journal.unread() -> int` (shown as a small badge on the button).

## The Keeper's request: `scripts/game/requests.gd`, `class_name Requests`
Each morning (from day 2, not on boss day) the Keeper asks for one small thing that suits the day: pick from at least 16 different requests,
each only when it can really be done that day. Mix them: catch a fish; explore a named island; light the day-mark there; bring home sea glass;
find a note; build or upgrade a kind of defence; change a tower on a pad; put a defence beside a lantern; and for the night: lose no more than N Light,
hit three creatures with one flare, relight a snuffed lantern, sink ten crabs, let nothing past the bend. Each one has a line in the Keeper's
own warm, dry voice, a clear goal with progress (1/3), and a fair reward (25 to 70 brass, or 1 sea glass, or 2 Light), better for harder ones.
No two days in a row the same. It is chosen from the day number and state, so a reload gives the same one. Show it as a small brass-edged card
on the home screen that fits with the Tide and Tonight panels and stays out of the way at night (a slim line is enough then); a short happy
moment when it is done: the Keeper cheers, a sound that exists, the reward flies into the bar. Finished requests are counted in the state and shown in
the journal. It must survive saving, loading, "back to dawn" after a lost night, and starting over.

## Rules
- Keep almost everything in your two files. In game.gd, hud.gd, g.gd, director.gd and expedition.gd add only the few lines that call them, because
  other people are changing those files too. List these lines in your report.
- New state keys get defaults in G's new-game state AND are filled in when an older save is loaded.
- Old behaviour must not change otherwise. Run `XDG_DATA_HOME=<your own folder> godot --headless --path . -- --test-flows > log 2>&1` (it must end the way it does
  before your change; run it once before you start) and write your own headless check `scripts/test/daycheck_journal.gd` that drives both features
  through real game calls: open every section with nothing found and with everything found, complete at least eight different requests by
  really doing them, save and load in between, lose a night and go back to dawn.
- Take real pictures of every section (empty, half full, full), the request card by day and by night, and the moment it completes, at 1600x900 and at
  1280x720. Nothing may overlap, be cut off, or be too small to read. scripts/test/shooter.gd can press buttons (`press=Text`) and call methods (`call=`).
Files you own: scripts/game/journal.gd, scripts/game/requests.gd, scripts/test/daycheck_journal.gd (plus the connecting lines).
