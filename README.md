# 👑 King Harkinian Desktop Pet

> *"Mah boi, this desktop pet is what all true Linux users strive for!"*

---

<img src="./king-harkinian-desktop-pet-social-preview.png" alt="King Harkinian" width="640" />

---

A gloriously low-effort GTK desktop pet that plops the King himself right onto your Linux desktop. He roams around, squishes, spins, bounces, shakes, and randomly yells his iconic CD-i voice lines at you when you least expect it. Just like real royalty. 👑
You also have to feed him with the food dispensed from the iconic Dinner Machine! Bro, if you haven't watched the iconic <a href="https://www.youtube.com/watch?v=5k6lu1ynsBk" target="_blank">"The King gets a Dinner Machine"</a> by Nin10Guy, then go fucking watch it, you uncultured swine!

> [!WARNING]
> **This is built and tested for Linux Mint 22, Cinnamon, on an X11 session.** The King uses X11-style window management for his more invasive nonsense, and desktop-icon targeting reads Nemo's saved icon positions. Other Linux distributions, desktop environments, file managers, and Wayland sessions are **not tested or officially supported**. Maybe he'll work there; maybe he'll get lost, ignore your icons, or throw a royal tantrum. Imake no promises outside the kingdom I actually tested this piece of shit lol.

---

## 📣 BIG FUCKING NEWS

For you gremlins who can't install this version, I also made a browser version on my website, <a href="https://that1dutchguy1.github.io/thatonedutchguys-shit-ass-toybox/index.html" target="_blank">That One Dutch Guy's Shit Ass Toybox</a>!
It only lacks Aggressive Mode, but it's pretty much mostly the same as this version! 

---

## 🔽 DOWNLOAD

[Download King Harkinian Desktop Pet (ZIP)](https://github.com/That1DutchGuy1/King-Harkinian-Desktop-Pet/archive/refs/heads/main.zip)

---

## 🚨 REQUIREMENTS

Before you dare run this, make sure you have the necessary garbage installed:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-gdkpixbuf-2.0 gir1.2-appindicator3-0.1
```

**Optional (Aggressive Mode window management — install one of these):**

```bash
sudo apt install gir1.2-wnck-3.0
```

Or, if you'd rather use the fallback:

```bash
sudo apt install xdotool
```

Without either one, the King will still wander around and do his other nonsense, but **Aggressive Mode stays disabled**. Install both if you enjoy collecting packages; when Wnck is available, the script prefers it.

**Optional (but strongly recommended for better audio):**

```bash
pip install pygame
```

If you don't have `pygame`, the script falls back to `aplay` which ships with `alsa-utils` and is probably already on your machine. If you have neither, the King will roam your desktop in absolute silence like a cursed ghost. Your choice. 🤷🏻‍♂️

Desktop Shitting and Sponge Mode need no additional packages beyond the required GTK/GIO stack and the existing `pygame`/`aplay` audio backends. Aggressive Mode needs one of the optional window-management packages above. Don't go `pip install`-ing a sponge. That's not how sponges work.

---

## 📁 FILE STRUCTURE

All of these need to be sitting in the **same directory** together, or the King won't show up and you'll have only yourself to blame motherfucker:

```
king_harkinian_pet.py
King-Harkinian-CD-i.png
fist.png
Dinner.mp3
Mah-Boi.mp3
King-Harkinian-Laugh.mp3
This-Peace-Is-What-All-True-Warriors-Strive-For.mp3
scrub-all-the-floors-in-hyrule.mp3
duke-onkled-under-attack.mp3
enough.mp3
im-going-to-gamelon.mp3
hmm.mp3
piece-of-shit.mp3
triforce-of-courage.mp3
ship-sails.mp3
wonder-whats-for-dinner.mp3
you-saved-me.mp3
king-oah.mp3
king-hoa.mp3
eating.mp3
burp.mp3
hit.mp3
dinner-machine.png
pizza.png
panini.png
happy-meal.png
chicken-bucket.png
cheese.png
fish-and-chips.png
steak.png
strawberry-cake.png
salmon.png
hot-dog.png
french-fries.png
shit.png
Sponge.png
shit.mp3
sponge-scrub.mp3
```

The food images, dinner machine, and fist are optional — if they're not there, those features simply won't appear. The King will still roam your desktop like a normal unstable monarch.

Keep `shit.png`, `Sponge.png`, `shit.mp3`, and `sponge-scrub.mp3` beside the script for the desktop-pooping and Sponge Mode features. Missing image files disable their related visuals; missing sound files just make those moments quieter. The King will not be quieter emotionally.

Morshu's Shop draws its bomb, lamp-oil bottle, and rope from basic shapes, so no item sprites are needed. Its sounds are `Bombs.mp3`, `Lamp-Oil.mp3`, `Rope.mp3`, `glass-break.mp3`, and `burning.mp3` in `sounds/`. The recycle bin uses `sprites/Recycle-Bin.png`; without that image, the bin takes the day off.

The script will silently skip any MP3s it can't find, so you won't get an error if you're missing some. You'll just get a less unhinged experience, which is your loss honestly.

---

## 🎮️ HOW TO RUN

Open the **king-pet** folder, aka the main directory, in your terminal.
Then copy-paste this command and execute it:

```bash
python3 king_harkinian_pet.py
```

That's it. The King appears. You're welcome, bitch.

---

## 🕹️ CONTROLS

| Action | What it does |
|---|---|
| **Left-click** the King | Forces him to speak immediately. Rude, but effective. |
| **Right-click** the King | Kills him. He'll have something to say about it. |
| **Tray icon** (right-click) | Toggle visibility, make him speak, or quit |
| **Desktop Shitting** (tray menu, below Aggressive Mode) | Toggle the King's post-meal desktop mess on or off. It's on by default. Turning it off also hides SPONGE MODE. |
| **Left-click** the Dinner Machine | Picks a random food and sticks it to your cursor. You are now responsible for feeding the King. |
| **Left-click** to place food | Drops the food on the desktop. The King will handle the rest. He always handles dinner. |
| **Rapidly rub** the King | Tickles him. He will scream. Repeatedly. You monster. |
| **HIT MODE button** (bottom-left) | Replaces your cursor with a fist. You know what it's for. |
| **Swipe the fist** across the King | Sends him flying with actual physics. You asked for this. |
| **MORSHU'S SHOP button** (above SPONGE MODE) | Spawns a random bomb, lamp oil, or rope. Morshu accepts no returns. |
| **Right-click** a bomb | Lights its fuse. The clock is ticking, mah boi. |
| **Spacebar** while the King is tied up | Releases the rope, even if it is anchored. Freedom! |
| **Recycle Bin** (bottom-center) | Drop food or shop items onto its opaque pixels to delete them. His royal dumps are not accepted. |
| **SPONGE MODE button** (directly above HIT MODE) | Replaces your cursor with a sponge. Scrub desktop messes away. Finally, a productive use for your cursor. |

---

## 🛒 MORSHU'S SHOP

Click the blue **MORSHU'S SHOP** button above **SPONGE MODE** and one randomly chosen item appears: a bomb, a lamp-oil bottle, or a rope. Yes, the items are drawn from basic shapes. Morshu apparently spent the entire art budget on the merchandise sounds.

**Lamp oil:** Left-click to pick it up, then swing your cursor and release to throw. If the bottle breaks on the King, it covers him in oil. While he is oiled, **SPONGE MODE** can scrub it off with the same scrub sound. Try not to confuse the bottle with the sponge. They are not interchangeable.

**Rope:** Left-click to pick it up, then left-click the King to tie the rope to his head. Right-click anywhere to anchor the other end there and swing him around. Press **Spacebar** to let him go, anchored or not. The cursor stays free while he is hanging, so the rest of your desktop remains usable. If he swings hard enough, he yells *"OAH!"* more often. Even the rope has a volume policy.

**Bombs:** Left-click to pick one up. Right-click it to light the fuse, then make a throwing motion and release with the left button. When it explodes, nearby Kings get launched. If the King is already covered in lamp oil, the blast sets him on fire; he runs around yelling *"OAH!"* before turning into ash, then returns after five seconds. The fuse gets visibly shorter, so maybe do not admire it for too long.

The small **Recycle Bin** sits at the bottom-center of the screen. Drop food or shop items onto its opaque pixels and they disappear. The King is forbidden from doing his business on the bin; even this kingdom has zoning laws.

Closing the app clears the shop items and rope. Morshu's inventory does not survive the shutdown.

---

## 👑 ANIMATIONS

The King is a man of many talents! Here's what he gets up to:

* **Walk** — A dignified stroll across your desktop, facing whichever way he's actually going like a normal person
* **Bounce** — Squishes on impact like the royalty he is
* **Spin** — Absolutely unhinged 360° rotation
* **Squish** — Chaotic stretching in all directions
* **Shake** — Full-body trembling, probably excited about dinner
* **Zoom** — Grows and shrinks like he's having a moment
* **Tilt** — Slow, seasick rocking back and forth. He's on a ship. His ship sails in the morning. You know this.
* **Stomp** — Rapid vertical pounding like he found out Link failed to save Zelda *again*
* **Panic** — Frantic zigzag sprinting at double speed. Something has gone very wrong in Hyrule.
* **Nod** — Enthusiastic squash-and-stretch bobbing. He agrees with whatever you're doing. He doesn't, but he's being polite.
* **Moonwalk** — Slides backwards while facing forwards. The King has swag. Undeniable, inexplicable swag.
* **Vibrate** — Extremely fast tiny jitter, like he touched an electric fence or read the royal tax return
* **Warp** — Bad VHS tape energy. Corrupted video signal. Probably from a scratched CD-i disc, shocking.
* **Chalice** — Looms directly at you, growing larger, personally shoving the chalice in your face. You cannot escape the chalice.
* **Flatline** — Pancakes completely flat to the floor and creeps around like a condemned royal trying to escape under a door. Haunting.
* **Dizzy** — Figure-8 wobble like he got smacked with a frying pan. He has been smacked with a frying pan.
* **Creep** — Freezes completely still for a couple seconds, then SNAPS to a new location with no warning whatsoever. Low-budget horror movie. Do not look away.
* **Glitch** — Corrupted CD-i disc. Random scale and angle snaps with no interpolation. He is broken. We are all a little broken.
* **Royal Wave** — Shoots up tall and regal, then sways side to side like he's personally blessing the entire crowd. Barely moves because he's too busy being majestic. He is very busy. Do not disturb.
* **Teleport** — Squashes completely flat, vanishes, then POPS back into existence somewhere completely different on your screen with a springy overshoot. No physics justification. No explanation. King does what King wants.
* **Stretch** — Becomes an uncomfortably tall noodle — 2.6× his normal height and paper thin — ripples like a wet sock in the wind, then SNAPS back to normal with a rebound. Deeply unsettling. Deeply correct.
* **Helicopter** — Full 360° spin while drifting sideways at speed. He has ascended. He is airborne. He is done with the ground. This is his life now and he seems fine with it.
* **Hiccup** — Gentle idle sway interrupted by random sharp jolts at irregular intervals, like he had too much of whatever's in that chalice. Honestly, fair enough. Nobody blame him.
* **Microwave** — Slow, dignified rotation while gently pulsing in and out in size. DINNER. IS. BEING. PREPARED. Do not open the door until the beeping stops. 📡

He switches between these randomly. Twenty-four possible states of unhinged royalty. Watch him become a gaaaawd!

---

## 🎙️ VOICE LINES

Every ~5 seconds, there's a **55% chance** the King decides to open his mouth. The available clips are:

* *"Dinner!"* — he's hungry!
* *"Mah boi!"* — you're his boi now, motherfucker.
* *"OAHAHAHAHAHAHAHAAA!!"* — he's probably laughing at you.
* *"This peace is what all true warriors strive for!"* — he thinks that... but Link doesn't.
* *"Scrub all the floors in Hyrule!"* — used to be Duke Onkled's punishment. Now it's yours.
* *"Duke Onkled is under attack by the evil forces!"* — urgent news delivery, zero context provided
* *"Enough!"* — he's had it. With what? Everything. All of it.
* *"I'm going to Gamelon!"* — he is going. He has decided. There is nothing you can do.
* *"Hmm."* — profound. Weighty. He is thinking about dinner.
* *"Piece of shit!"* — yeah, he's talking about you, dickhead.
* *"The Triforce of Courage!"* — he says this with the energy of a man who has never held the Triforce of Courage
* *"My ship sails in the morning!"* — it does. It always does. He says this at 3pm.
* *"I wonder what's for dinner?"* — an eternal question. A philosophical inquiry. He already knows. It's dinner.
* *"You saved me!"* — said with genuine surprise, as if he didn't hire you specifically for this.
* *"OAH!"* — he is feeling very indignant, angry, or something else because of whatever you did.
* *"HOA!* — the excited version of OAH. Only food makes him this excited.

Voice lines will not overlap. The King has dignity. Barely, but still. The script only loads clips that are actually present on disk, so it won't crash just because you forgot to download `piece-of-shit.mp3`. Good for you.

And when you try to kill him? He gets the last word. `king-oah.mp3` plays in full before the program exits, whether you right-click him, use the tray menu, or hit `Ctrl+C` in the terminal. You can't silence royalty. 👑

---

## 🍕 THE DINNER MACHINE

The King is hungry. He is always hungry. That is his entire personality and you will respect it.

In the bottom-right corner of your screen, you'll find the **Dinner Machine** — a mysterious appliance of unknown origin that dispenses food directly onto your desktop. Left-click it and a random meal will attach itself to your cursor like a cursed gift. You are now the delivery guy. Congratulations on your new job.

**Left-click anywhere on the desktop** to drop the food. Don't place it on top of the King — he's not ready yet and he will simply refuse, because royalty has standards about plating.

Once the food is placed, the following chain of events will occur whether you want them to or not:

1. **The King notices.** He plays a sound clip. He is very pleased.
2. **He spins on the spot** to face the food — a full 360° rotation of pure regal anticipation.
3. **He runs toward it** at approximately the speed of a man who has been told it's dinnertime. He wobbles. He stomps. He leans. It's undignified and perfect.
4. **He eats it.** Chomping squish animation, food wobbling in protest, full eating sound effects. The meal doesn't stand a chance.
5. **He burps.** Loudly. With his whole body. The King shudders with satisfaction.
6. **He gets fatter** with every piece of food you feed him.
7. **He resumes his normal behaviour**, presumably thinking about his next meal.

The food choices are:

1. **Pizza**
2. **Panini**
3. **Happy Meal**
4. **Chicken bucket**
5. **Cheesecake**
6. **Ice cream cone**
7. **Taco**
8. **Burger**
9. **Spaghetti**
10. **Fish & Chips**
11. **Steak**
12. **Strawberry cake**
13. **Grilled salmon**
14. **Hot dog**
15. **French fries**

Want to add your own? Drop any 512×512 PNG into the script folder, add the filename to the `FOOD_IMAGES` list in `king_harkinian_pet.py`, assign a fat point value, and the King will devour it without complaint. He is not picky. He never was. He wonders what's for dinner and the answer is: whatever you give him.

**The King always faces the food correctly.** If the food is to his left, he mirrors to face left. If it's to his right, he faces right. He has spatial awareness. More than you, probably. 👑

The Dinner Machine disappears when Hit Mode is active, because you can't punch a king AND feed him at the same time. Choose your priorities.

When **Desktop Shitting** is enabled in the tray menu (on by default), the King may wait 10–30 seconds after eating, perform a dramatic royal squat, yell *"OAH!"* three times, and leave a mess on your desktop. The stain starts at 128×128 and scales up with his fatness to a maximum of 1.8×. Turn it off to stop pending or in-progress defecation and hide the **SPONGE MODE** button; existing messes remain. When enabled, **SPONGE MODE** above HIT MODE attaches a 128×128 `Sponge.png` to your cursor; every opaque sponge pixel can scrub every opaque mess pixel beneath it, so the whole sponge actually does its damn job. Wipe it over the mess repeatedly to clean it up. The scrub sound only plays while the moving sponge is actually rubbing opaque parts of the mess. He has outsourced cleanup to you. Naturally.

---

## 😂 TICKLING

The King is ticklish. Of course he's ticklish. He's a soft man who wonders what's for dinner. You found the one thing he cannot handle with dignity, and now you're going to use it against him, you absolute menace.

**Rapidly rub your cursor back and forth across his sprite** — left, right, left, right, fast — and he will lose his composure entirely. The faster and more sustained the rubbing, the more unhinged he becomes. He screams. He squirms. His whole body writhes in alternating lean-squish-jitter that gets wilder the longer you keep going.

The tickle scream (`king-oah.mp3`) fires immediately the moment he breaks, then keeps spamming every ~18 frames for as long as you keep rubbing him. If he was mid-sentence when you started — mid voice-line, talking about dinner or peace or warriors — **it gets cut off immediately.** The tickle takes priority. As it should. Royalty or not, nobody can hold a speech while being tickled.

Stop rubbing and he'll collect himself with a damped dignity-restoration wobble before going back to his normal business. He will pretend this never happened. It did happen. You both know it.

---

## 👊 HIT MODE

You've fed the King. You've tickled the King. You've listened to him yell about dinner fourteen times. At some point, you start to wonder: what if I just... hit him?

Good news. There's a button for that.

The **red HIT MODE button** lives in the **bottom-left corner** of your screen. Click it. Your cursor disappears and is replaced by a **fist** that always points directly at the King no matter where you move it. He knows it's coming. He cannot escape.

**Swipe the fist across the King** — fast — and you'll launch him across the screen with actual physics. He goes airborne. He spins. He bounces off the floor and walls, losing energy each time, squishing flat on impact and snapping back. He careens around your desktop like a royal pinball until gravity finally defeats him and he skids to a stop. Then he stands up, absolutely seething, and yells *"Piece of shit!"* at you. At you. The person who just did that to him.

A few notes on the physics, because this was clearly thought about:

- **The harder you swipe, the faster he flies.** Speed is mapped to launch velocity. Gentle flick = gentle tumble. Full-speed drag across the screen = he becomes a projectile.
- **You can hit him while he's already airborne.** Each additional swipe adds to his existing velocity, so rapid combos fling him harder and harder until he's absolutely bouncing off everything.
- **He can also be hit mid-sulk**, during the recovery animation. He was in the middle of being furious and you interrupted him with more violence. Incredible. He's airborne again immediately, you fucking lunatic.
- **The fist rotates to always aim at him** — it points in his direction no matter where you position it, like a weapon with opinions.
- **Click-through fist** — the fist window is transparent to clicks everywhere except motion tracking, so you can still hit the Stop button to turn off Hit Mode without fighting through an invisible overlay like an idiot.
- **The fist hides itself** when you hover over the Stop button so you can actually click it. Thoughtful. Considerate. Violence with UX polish.
- **Hit sounds play with a cooldown** so rapid swipes don't stack into an audio catastrophe. A few overlapping `hit.mp3` clips are fine. An infinite pile of them is not. The script knows this. The script has limits. You don't, apparently.

When you're done assaulting the King and click **STOP HIT**, he snaps back to normal roaming immediately, dignity somehow still technically intact. The Dinner Machine reappears. You can feed him again if you feel like making up for what you just did.

---

## 💩 Desktop Shitting

Yep, the King can literally take a fucking dump on your desktop now. Because apparently being a wandering monarch who yells about dinner wasn't enough.

**Desktop Shitting** is a separate tray-menu toggle, directly below Aggressive Mode. It's on by default. Once the King finishes eating and burping, he schedules one dramatic dump for a random 10–30 seconds later. He squats, yells "OAH!" three times, then drops `shit.png` beneath himself while `shit.mp3` plays. The stain starts at 128×128 and grows with the King's fatness, up to 1.8× that size. Even his crap has a growth plan.

He won't start the routine while he's being flung through the air or recovering from a Hit Mode beating. If eating enough food makes him explode, the pending dump gets cancelled; after he respawns, he needs to eat again before he can schedule another. His bowels may be royal, but they do not survive death.

Turn **Desktop Shitting** off in the tray menu to cancel a pending or in-progress routine. Existing stains stay on your desktop, because turning off the feature is not a magical poop-delete spell. The **SPONGE MODE** button also disappears until Desktop Shitting is enabled again.

---

## 🧽 Sponge Mode

The King has left a mess. Congratulations: you're now the janitor.

Click **SPONGE MODE**, the yellow-green button above **HIT MODE**, and `Sponge.png` attaches to your cursor. Move the whole sponge over the stain to scrub it away gradually. Proper alpha testing checks the opaque parts of the sponge against the remaining opaque mess, so transparent corners don't count as cleaning. Keep moving across the stain; hovering like a damp statue won't do a damn thing.

`sponge-scrub.mp3` plays only while the sponge is moving over opaque stain pixels, and cuts off when you stop or move away. The King also cannot be tickled while Sponge Mode is active. He's already made you clean up his shit; do you really need to torment him during the paperwork?

The button is available only while Desktop Shitting is enabled and the sponge image is present. Turning Desktop Shitting off hides the button and exits Sponge Mode.

---

## ☠️ Aggressive Mode

Toggle **Aggressive Mode** from the tray menu if you want the King to stop peacefully roaming and start acting like an entitled little bastard. This feature needs the optional window-management support (`gir1.2-wnck-3.0` or `xdotool`); without either one, the menu option stays disabled.

Every so often, he may choose a visible, ordinary window, march toward its estimated close button, and kick it shut. The button position is approximate, not blessed by a divine window-coordinate oracle. If you drag the target window away while he's approaching, he'll get indignant; keep doing it and he'll throw a tantrum. You were warned. The King does not appreciate being messed with while he is trying to mess with you.

---

## 🥾 Desktop-Icon Kicking

As an extra Aggressive Mode stunt, the King can very rarely target a launchable `.desktop` shortcut on your desktop—but only if Nemo has saved a position for it. He walks to the nearest clear side, faces the icon, stares for three seconds while `hmm.mp3` plays, then kicks it and launches the shortcut's actual target. After a victorious laugh, he resumes roaming like this was a normal thing to do.

He won't start an icon kick while a fullscreen or maximized window is detected; if one appears during the routine, he aborts before launching the shortcut. Aggressive Mode is built and tested for Linux Mint 22 Cinnamon on X11; other desktop environments and Wayland sessions are untested, so don't act surprised if the King gets confused outside his kingdom.


## 🚀 AUTOSTART (Optional)

Want the King to bless your desktop every single time you log in? Of course you do.

1. Edit `king-harkinian-autostart.desktop` and replace `YOUR_USERNAME` with your actual username:

```ini
Exec=python3 /home/YOUR_USERNAME/king_harkinian_pet.py
Icon=/home/YOUR_USERNAME/Documents/King-Harkinian-Desktop-Pet/king-pet/King-Harkinian-CD-i.png
```

2. Drop it in your autostart folder:

```bash
cp king-harkinian-autostart.desktop ~/.config/autostart/
```

The King will now report for duty every login. You asked for this, idiot. 👍🏻

---

## 🖥️ ADD A DESKTOP SHORTCUT (Optional)

If you want to launch the King from your application menu or desktop:

```bash
cp king-harkinian-pet.desktop ~/Desktop/
chmod +x ~/Desktop/king-harkinian-pet.desktop
```

Update the `Exec` path inside the file to match wherever you actually put the script.
Update the `Icon` path inside the file to wherever you left the King so that you can have a proper lil icon for his shortcut.
I use the Documents folder myself, but you can change it to wherever the hell you want it to be.

---

## ☢️ FUN TIP

You can add the (`king-harkinian-pet.desktop`) file to (`.local/share/applications/`) to add it to your applications menu and pin it to your panel! \
If you attached the icon file correctly, then the King will show up inside your panel too, always judging you from there.

---

## 🐛 FIXES & CHANGES

### What's new in this update, you impatient person:

**Aggressive Mode** — The King now occasionally picks a visible, ordinary window, stomps over to its approximate close button, and kicks it shut. If you keep dragging the window away from him, he gets indignant, then throws a full royal tantrum. Maybe stop teasing him. Or don't. You clearly have issues.

**Desktop-icon kicking** — While Aggressive Mode is on, he may also pick a desktop shortcut with a saved Nemo icon position, slowly march to the nearest clear side, stare at it for three seconds while playing `hmm.mp3`, then boot it and launch whatever it points to. He faces the icon, mirrors the kick correctly, laughs, and resumes roaming. Shortcuts with "harkinian" in their displayed name or filename get a tiny 1.5× nudge in the random selection, because the King has a suspiciously high opinion of himself. This happens every so often, not every five seconds, you impatient little gremlin.

**Desktop Shitting toggle** — Added a separate tray-menu switch, on by default, because apparently the King needed a bowel policy. After eating, he can wait 10–30 seconds, perform a dramatic squat, yell OAH three times, and leave a 128×128 mess. Turn the feature off and he stops pending or in-progress shitting; the Sponge Mode button disappears. Existing messes stay put. You made this mess. Technically, he did.

**Sponge Mode** — The sponge cursor now lets you scrub the opaque pixels off the desktop mess bit by bit. The scrub sound only plays while the moving sponge is actually rubbing the mess. Turn Desktop Shitting off and the sponge button vanishes too. And no, you can't tickle the King while Sponge Mode is active. He's busy being subjected to your janitorial regime.

**Morshu's Shop** — Added a blue button that dispenses a hand-drawn bomb, lamp-oil bottle, or rope. Swing the bottle at the King to oil him, scrub him clean with the sponge, tie him up and anchor the rope wherever you like, or light a bomb and fling it. Oil plus bomb equals a burning, screaming King and, eventually, one small pile of ash. There's also a recycle bin at the bottom-center, because even chaos needs cleanup.

**Tickling** — Rapidly rub the King back and forth to make him squirm, scream, and interrupt whatever he was saying. Stop rubbing and he'll wobble himself back to dignity. He will deny everything.

**HIT MODE** — Replaced the cursor with a fist and added swipe-based hits, knockback, bouncing, spinning, combo scoring, and an indignant recovery. The fist points at the King, because even violence deserves basic navigation.

**Hit counter** — The script now tracks your score for keeping the King in the air by consecutive hits to him! Kinda mean, but fun for sure. Just not for him.

**More food** — Added fish & chips, cheese, steak, and a big ass strawberry cake! It's Dinner Mania here now!

**New food eating animation** — The King now eats a lot messier, with food particles coming from the food when he eats! Damn, what a filthy pig.

**New animations** — The King now has six new animations! Royal Wave, Teleport, Stretch, Helicopter, Hiccup, and Microwave! Watch him become a gawd!!

**Fat point system** — With every piece of food eaten from the Dinner Machine, he gets fatter, until eventually exploding! Don't worry, he will come back... eventually.

---

## 💬 Q & A

> **Q: Does this work on Windows or Mac?** \
> **A:** No. GTK desktop pets are a Linux thing. Get a real operating system. 😁

> **Q: Which distros is this compatible with?** \
> **A:** Linux Mint 22 with Cinnamon on X11 is the tested setup. Everything else is untested and unsupported. The King has not been sent on tour.

> **Q: Why is Aggressive Mode trying to kick my windows closed?** \
> **A:** That's because the King hates any windowed windows in this mode, idiot! 😂

> **Q: Why did the King kick my desktop shortcut and launch the app?** \
> **A:** Well, he is a very entitled monarch, you know? 

> **Q: Can I stop the King from shitting on my desktop?** \
> **A:** Yeah, you can, but why would you want to?

> **Q: Why is the Sponge Mode button gone?** \
> **A:** Bruh, do I really have to say it? YOU DISABLED DESKTOP SHITTING! That's why it's gone! 🙄

> **Q: Why can't I tickle him while I'm using the sponge?** \
> **A:** Isn't it obvious enough? 🙄

> **Q: Why are the animations looking so badly?** \
> **A:** Bruh, you never seen the CD-i Zelda cutscenes? They're intentionally like this, you fucking uncultured shit.

> **Q: The King isn't making any sounds!** \
> **A:** Install `pygame` or check if `aplay` is on your system. Also check that the MP3 files are in the same folder as the script. The King cannot speak if you don't give him his voice lines, dickwad.

> **Q: Can I add my own voice lines?** \
> **A:** Yep! Drop any MP3 file into the script folder and add the filename to the `VOICE_LINES` list in `king_harkinian_pet.py`. The King will add it to his repertoire immediately. 🎙️

> **Q: Why does he face left sometimes?** \
> **A:** Because he's walking left, genius. He mirrors automatically depending on which direction he's moving. The spin, shake, vibrate, stomp, moonwalk, flatline, creep, and glitch animations are exempt from mirroring because they either don't travel, look stupid flipped, or are already chaotic enough that nobody's checking. The King has standards. Variable standards, but standards.

> **Q: Why is he moonwalking in the wrong direction??** \
> **A:** He's not. That IS the moonwalk. He faces one way and slides the other. That's the whole bit. Michael Jackson invented it, the King borrowed it, and now it's on your desktop. You're welcome.

> **Q: He just froze completely still and it's been like 5 seconds, is he broken?** \
> **A:** That's the creep animation. He's about to snap to a new location with zero warning. Stop staring at him. That's what he wants.

> **Q: I get a bunch of pygame warnings in the terminal!** \ 
> **A:** You don't anymore. The script suppresses pygame's startup spam automatically. You're welcome.

> **Q: Why is there a vending machine on the bottom right of my screen?** \
> **A:** Bro, that's the Dinner Machine, you idiot! Yes, it nabbed a random vending machine PNG from Google Images. So fucking what?

> **Q: I tickled him while he was talking and he just stopped mid-sentence.** \
> **A:** Yes. That's intentional. That's the bit. He was talking about dinner, probably. You decided to rub him. He cannot do both. The tickle wins. The tickle always wins.

> **Q: The fist is invisible!** \
> **A:** Oh, then you're either a complete dumbass and forgot to put it in place, or you're hovering over the fucking button, idiot.

> **Q: I punched him while he was already flying and he went way faster.** \
> **A:** Yes. That's how momentum works. That's how the code works. Rapid combos stack. You can fling him so hard he's basically teleporting between walls. You could also just not do that. But here we are.

> **Q: Why is he getting bigger?** \
> **A:** That's because you keep feeding him, bozo!

> **Q: Why is there blood on the bottom of my screen?** \
> **A:** That's his blood, idiot. He probably exploded from eating too much food.

> **Q: This is stupid.** \
> **A:** Correct. 🙃

---

## 🛠️ TESTED ON

* **Linux Mint 22 Cinnamon on X11** — the tested setup
* Other distros, desktop environments, file managers, and Wayland sessions are untested and unsupported. The King has not granted them royal certification.

---

(Note: This download includes a free desktop background made by super fabulous yours truly, That One Dutch Guy!)

---

> *"Enough! My ship sails in the morning!"* 👑🍷