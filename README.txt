TIDELIGHT - Chapter 1: The Lone Light (days 1-20)
====================================================

How to run
----------
Unzip the whole folder, then double-click Tidelight.exe.
Day 1 starts with a short story cutscene (click or press Space to skip).
Windows may warn about an unknown publisher the first time: click "More info" then "Run anyway".
Needs a graphics card that supports Vulkan, DirectX 12 or OpenGL 3.3 (almost any PC from the last 10 years).

How to play
-----------
Day:
  - The island is 3D, built from your design boards. Unexplored parts are under sea mist and open up
    as you survive nights: Tidal Flats (day 3), East Sea (day 5), West Causeway (day 10).
  - Click a glowing pad to build a defence. The Keeper walks out and builds it.
    The gold ring shows how far a defence on that pad reaches.
  - Every pad takes any defence.
  - Click a built defence to upgrade it or sell it. Sell one to put a different defence on its pad.
  - Boat Trip (once a day): sail to an island and walk around it yourself. There are five: the Quiet Reef,
    the Wreck Shallows, Gull Rocks, the Sunken Garden and the Drowned Light. New ones cost a Chart.
    Search, dig, light old lanterns, read notes, open chests and befriend creatures. The tide turns
    while you are there, and you need to sail home before dark. Go back to an island you know and something
    new is going on: a buried trail, a crab running off with sea glass, a lost seal pup, lanterns in the wind.
  - Old Wen the trader ties up at the dock on days 6, 9, 12, 15, 17 and 19. Click her barge, or press Old Wen.
    She sells for sea glass and brass: things that last (a bigger oil tank, a flare rack, flags, flowers and
    lights for the island), helps for one night, and charts, bait and rumours. She also swaps glass and brass.
  - The Keeper asks for something each day. Do it for a reward.
  - The Journal keeps everything you have found.
  - Fishing (3 casts a day): stop the needle in the glowing band. Two hits out of three lands the catch.
  - Every morning the tide leaves a few things on the shore: crates, casks, glass floats, lost lanterns, and
    bottles with letters in them. Click one and the girl runs to fetch it. The letters are kept in the Journal.
  - Click the wildlife with a gold sparkle on the rocks to gather brass and sea glass. It comes back every day.
  - Buildings: Pet Station (day 3), Tide Pool (day 8), Lighthouse Lamp Room (day 15).
  - Check "The Tide" and "Tonight" panels on the left, then press Light the Lamps.

Night:
  - Creatures come up the South Road to the lighthouse. Each one that reaches it drains the Light.
  - The tide opens a second lane. From day 3, LOW tide lets them cross the Tidal Flats.
    From day 5, HIGH tide lets them wade in from the East Sea onto the dock.
    From day 10 the West Causeway is a third road, open every night.
  - The tide turns at midnight (before the last wave), so the side lane swaps. Anything still in the
    water when its side closes is dragged back out, hurt, and has to come again by the road.
  - The lighthouse beam sweeps the island and burns what it passes over.
  - Lantern Moths (from day 14) fly in over the sea. Only the Beacon Lamp and the Storm Watchtower can hit them.
  - Every night is different: fog, storms, crab runs, moths that put out lanterns, and a boss on night 20.
    If the boss reaches the lighthouse, the night is lost.
  - On nights 6, 10, 13, 15, 17 and 19 a creature with a name comes last of all. It is big and tough and drops sea glass.
  - Too easy or too hard? Menu, Settings, Nights: Gentle, Normal or Fierce.
  - Signal flare: press F, then click where it should land.
  - Click a dark lantern to send the girl to relight it.
  - You can still build and upgrade at night. Space changes the game speed.

Saving:
  - Saves from the old 2D version still load: you keep your day, pets and items, and any towers
    are refunded as brass so you can rebuild them on the new map.
  - The game saves every dawn. If the light goes out you can retry from that morning,
    load an older save point (last 3 dawns plus the chapter start), or restart the chapter.

Controls
--------
  Left click        select / build
  Right drag, WASD  move the camera
  Mouse wheel       zoom
  Space             night speed (x1, x2, x3)
  F                 aim a signal flare (night)
  J                 journal
  On an island      WASD or click to walk, E to use things, hold Q or right mouse to raise the lantern
  Esc               menu
  F12               screenshot (saved in %APPDATA%\Godot\app_userdata\Tidelight\screenshots)

If it runs slowly
----------------
The game lowers its picture quality by itself if your computer cannot keep up. You can also choose it:
Menu, Settings, Graphics ("Fastest" to "Best looking").

Using your own art
------------------
The world, buildings, defences, creatures and characters are 3D models made in Blender from your
designs. To change one, send a new design (ART_PROMPTS.txt has the prompts) and it gets rebuilt.
The 2D pictures (title, day cards, cutscenes, menus, portraits) can be swapped yourself: make a
folder called "art" next to Tidelight.exe with the same sub-folders as the list in ART_GUIDE.txt
(for example art\scenes\night_one.png). Any file you put there replaces the built-in one the
next time the game starts. No rebuild needed.
Music and sounds can be replaced the same way with an "audio" folder of .ogg files.
