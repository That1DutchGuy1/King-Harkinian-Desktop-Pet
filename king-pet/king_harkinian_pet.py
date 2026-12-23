#!/usr/bin/env python3
"""
King Harkinian Desktop Pet
- Made by That One Dutch Guy
- Works on Linux Mint 22 Cinnamon X11, but I haven't tested on any other distros. 
- Roams your desktop with low-quality funny animations
- Plays random voice lines via pygame or aplay
- Toggle on/off with the tray icon or right-click
- Requires: python3-gi, gir1.2-gtk-3.0, gir1.2-gdkpixbuf-2.0
- Optional (better audio): python3-pygame   OR   aplay (from alsa-utils, usually pre-installed)
- Optional (Aggressive Mode): python3-wnck  OR  xdotool (for window management)
"""

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")

try:
    gi.require_version("AppIndicator3", "0.1")
    HAS_INDICATOR = True
except Exception:
    HAS_INDICATOR = False

from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, Gio
import math
import random
import os
import subprocess
import threading
import sys
import time

# ── Optional wnck for Aggressive Mode window detection ───────────────────────
try:
    gi.require_version("Wnck", "3.0")
    from gi.repository import Wnck
    HAS_WNCK = True
except Exception:
    HAS_WNCK = False

# Fallback: check for xdotool (used when wnck is unavailable)
def _has_xdotool():
    try:
        subprocess.run(["xdotool", "--version"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except FileNotFoundError:
        return False

HAS_XDOTOOL = not HAS_WNCK and _has_xdotool()

# ── Audio backend (pygame preferred, falls back to aplay) ─────────────────────
try:
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")  # suppresses "Hello from pygame"
    os.environ.setdefault("PYGAME_DETECT_AVX2", "1")          # suppresses AVX2 RuntimeWarning
    import pygame
    pygame.mixer.init()
    AUDIO = "pygame"
except Exception:
    AUDIO = "aplay"   # aplay ships with alsa-utils on every Ubuntu/Mint install

# ── Paths ─────────────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SPRITES_DIR = os.path.join(SCRIPT_DIR, "sprites")
SOUNDS_DIR = os.path.join(SCRIPT_DIR, "sounds")
MISC_DIR = os.path.join(SCRIPT_DIR, "misc")
PNG_PATH = os.path.join(SPRITES_DIR, "King-Harkinian-CD-i.png")
GRAND_DINNER_PNG = os.path.join(MISC_DIR, "King Harkinian's GRAND DINNER.png")

VOICE_LINES = [
    "Dinner.mp3",
    "Mah-Boi.mp3",
    "King-Harkinian-Laugh.mp3",
    "This-Peace-Is-What-All-True-Warriors-Strive-For.mp3",
    "scrub-all-the-floors-in-hyrule.mp3",
    "duke-onkled-under-attack.mp3",
    "enough.mp3",
    "im-going-to-gamelon.mp3",
    "hmm.mp3",
    "piece-of-shit.mp3",
    "triforce-of-courage.mp3",
    "ship-sails.mp3",
    "wonder-whats-for-dinner.mp3",
    "you-saved-me.mp3",
]
# Keep only voice lines that actually exist in the sounds folder
VOICE_LINES = [os.path.join(SOUNDS_DIR, f) for f in VOICE_LINES
               if os.path.isfile(os.path.join(SOUNDS_DIR, f))]

GOODBYE_CLIP      = os.path.join(SOUNDS_DIR, "king-oah.mp3")
FOOD_EXCITED_CLIP = os.path.join(SOUNDS_DIR, "king-hoa.mp3")
EATING_SFX   = os.path.join(SOUNDS_DIR, "eating.mp3")
BURP_SFX     = os.path.join(SOUNDS_DIR, "burp.mp3")
HIT_SFX      = os.path.join(SOUNDS_DIR, "hit.mp3")
FIST_PNG     = os.path.join(SPRITES_DIR, "fist.png")
PIECE_SFX    = os.path.join(SOUNDS_DIR, "piece-of-shit.mp3")
EXPLODE_SFX  = os.path.join(SOUNDS_DIR, "explode.mp3")
ENOUGH_SFX   = os.path.join(SOUNDS_DIR, "enough.mp3")
LAUGH_SFX    = os.path.join(SOUNDS_DIR, "King-Harkinian-Laugh.mp3")
HMM_SFX      = os.path.join(SOUNDS_DIR, "hmm.mp3")
SHIT_PNG     = os.path.join(SPRITES_DIR, "shit.png")
SPONGE_PNG   = os.path.join(SPRITES_DIR, "Sponge.png")
SHIT_SFX     = os.path.join(SOUNDS_DIR, "shit.mp3")
SPONGE_SCRUB_SFX = os.path.join(SOUNDS_DIR, "sponge-scrub.mp3")
SHOP_BOMBS_SFX = os.path.join(SOUNDS_DIR, "Bombs.mp3")
SHOP_LAMP_OIL_SFX = os.path.join(SOUNDS_DIR, "Lamp-Oil.mp3")
SHOP_ROPE_SFX = os.path.join(SOUNDS_DIR, "Rope.mp3")
SHOP_GLASS_BREAK_SFX = os.path.join(SOUNDS_DIR, "glass-break.mp3")
SHOP_BURNING_SFX = os.path.join(SOUNDS_DIR, "burning.mp3")

DINNER_MACHINE_PNG = os.path.join(SPRITES_DIR, "dinner-machine.png")
RECYCLE_BIN_PNG = os.path.join(SPRITES_DIR, "Recycle-Bin.png")

# Each entry: (image_path, fat_points)
# strawberry-cake has the most fat points; spaghetti the least.
# 20× the strawberry-cake fat points triggers the King's explode sequence.
FOOD_CATALOG = [
    ("pizza.png",          8),   # classic fat slice
    ("panini.png",         5),   # pressed but not *that* bad
    ("happy-meal.png",     6),   # tiny but salty
    ("chicken-bucket.png", 10),  # whole bucket of fried chicken
    ("cheesecake.png",     12),  # rich and creamy
    ("ice-cream-cone.png", 7),   # cold comfort food
    ("taco.png",           5),   # portable and greasy
    ("burger.png",         9),   # double-patty royale
    ("spaghetti.png",      3),   # SPAGHET
    ("fish-and-chips.png", 8),   # battered and fried
    ("steak.png",          11),  # prime cut bloat
    ("cheese.png",         7),   # dairy density
    ("salmon.png",          2),  # grilled and lean — practically a diet food
    ("hot-dog.png",         6),  # classic, lol
    ("french-fries.png",    4),  # salty and crunchy
    ("strawberry-cake.png",15),  # THE MOST FATTENING ITEM — the big one
]

STRAWBERRY_CAKE_FAT = 15                        # base fat points for the cake
FAT_EXPLODE_THRESHOLD = STRAWBERRY_CAKE_FAT * 20  # 300 — explode at this total

# Build runtime list: only keep entries whose image file actually exists
FOOD_CATALOG = [(os.path.join(SPRITES_DIR, name), pts)
                for name, pts in FOOD_CATALOG
                if os.path.isfile(os.path.join(SPRITES_DIR, name))]

# Legacy flat list for any code that just needs paths
FOOD_IMAGES = [path for path, _ in FOOD_CATALOG]

# Quick lookup: path → fat points
FOOD_FAT_POINTS = {path: pts for path, pts in FOOD_CATALOG}

FOOD_DISPLAY_SIZE = 180  # food shown at 180×180 when placed/dragged
DINNER_MACHINE_SIZE = 200  # dinner machine display size

BASE_W, BASE_H = 268, 230
SPEED    = 3
TICK_MS  = 16        # ~60 fps

# How often the King might speak: check every N ticks, probability P
VOICE_CHECK_EVERY = 300   # ~5 seconds at 60 fps
VOICE_CHANCE      = 0.55  # 55 % chance when the timer fires


class KingPet:
    def __init__(self):
        self.base_pixbuf = GdkPixbuf.Pixbuf.new_from_file(PNG_PATH)

        # ── Alpha map for hit-testing ─────────────────────────────────────────
        # Build a flat bytearray of alpha values (one byte per pixel) so we can
        # quickly check whether the cursor is over an opaque part of the sprite
        # rather than the transparent bounding-box corners.
        #   Layout: alpha[y * sprite_w + x]  (matches pixbuf row order)
        self._alpha_w   = self.base_pixbuf.get_width()    # 268
        self._alpha_h   = self.base_pixbuf.get_height()   # 230
        self._alpha_map = self._build_alpha_map(self.base_pixbuf)
        self._ALPHA_THRESHOLD = 30   # pixels below this are "transparent"

        # Scaled-pixbuf cache — updated only when size changes, not every frame
        self._scaled_pixbuf = self.base_pixbuf
        self._cached_img_w  = -1   # sentinel: force first rescale
        self._cached_img_h  = -1

        # Current render geometry (set by _render, read by _on_draw)
        self._cur_img_w    = BASE_W
        self._cur_img_h    = BASE_H
        self._cur_canvas_w = BASE_W
        self._cur_canvas_h = BASE_H
        self._cur_pivot_x  = BASE_W / 2
        self._cur_pivot_y  = BASE_H * 0.23
        self._die_alpha    = 1.0
        self._last_window_size = (BASE_W, BASE_H)
        self._last_window_position = None

        # ── Window ────────────────────────────────────────────────────────────
        self.win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.win.set_decorated(False)
        self.win.set_app_paintable(True)
        self.win.set_keep_above(True)
        # Normal windows are clamped to Cinnamon's workarea above its panel.
        self.win.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self.win.set_skip_taskbar_hint(True)
        self.win.set_skip_pager_hint(True)
        self.win.set_accept_focus(False)

        screen = self.win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.win.set_visual(visual)

        self.win.connect("draw", self._on_draw)
        self.win.connect("destroy", self._clear_shop_items)
        self.win.connect("destroy", Gtk.main_quit)
        self.win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK |
                            Gdk.EventMask.POINTER_MOTION_MASK |
                            Gdk.EventMask.KEY_PRESS_MASK)
        self.win.connect("button-press-event", self._on_click)
        self.win.connect("motion-notify-event", self._on_king_motion)
        self.win.connect("key-press-event", self._on_key_press)

        self.image_widget = Gtk.DrawingArea()
        self.win.add(self.image_widget)

        # ── Desktop size ──────────────────────────────────────────────────────
        disp    = Gdk.Display.get_default()
        monitor = disp.get_monitor(0)
        geo     = monitor.get_geometry()
        self._monitor_x = geo.x
        self._monitor_y = geo.y
        self.desk_w = geo.width
        self.desk_h = geo.height

        # ── Animation state ───────────────────────────────────────────────────
        self.x  = float(random.randint(0, self.desk_w - BASE_W))
        self.y  = float(random.randint(0, self.desk_h - BASE_H))
        self.vx = SPEED * random.choice([-1, 1])
        self.vy = SPEED * random.choice([-1, 1])

        self.tick         = 0
        self.anim         = "walk"
        self.anim_timer   = 0
        self.squish_x     = 1.0
        self.squish_y     = 1.0
        self.angle        = 0.0
        self.bounce_phase = 0.0
        self.facing       = 1   # +1 = right (default), -1 = left

        # Per-animation scratch state
        self._creep_frozen  = 0    # ticks remaining in freeze phase
        self._glitch_sx     = 1.0  # locked random values for current glitch frame
        self._glitch_sy     = 1.0
        self._glitch_ang    = 0.0
        self._glitch_next   = 0    # tick when we next re-roll the glitch

        # -- Death animation state
        self._dying     = False
        self._die_tick  = 0

        # ── Audio state ───────────────────────────────────────────────────────
        self._audio_playing  = False   # guard: don't overlap clips
        self._voice_counter  = VOICE_CHECK_EVERY  # count down to first check
        self._voice_channel  = None    # pygame Channel for current voice line (pygame only)
        self._voice_proc     = None    # subprocess.Popen for current voice line (aplay only)

        # ── Tickle state ──────────────────────────────────────────────────────
        self._tickle_active      = False   # currently being tickled?
        self._tickle_recovery    = False   # playing the "stop tickle" wind-down?
        self._tickle_tick        = 0       # frame counter within tickle anim
        self._tickle_recovery_t  = 0       # frame counter within recovery anim
        # Cursor velocity tracking for swipe detection
        self._last_cursor_x      = -9999.0
        self._last_cursor_y      = -9999.0
        self._cursor_vx_prev     = 0.0     # previous frame cursor Δx
        self._cursor_reversals   = 0       # how many direction flips recently
        self._reversal_decay     = 0       # ticks since last reversal (cool-down)
        self._saved_anim_tickle  = "walk"
        self._saved_vx_tickle    = SPEED
        self._saved_vy_tickle    = SPEED
        # Configurable thresholds
        self._TICKLE_MIN_SPEED   = 18      # px/tick cursor must move to count
        self._TICKLE_REV_NEEDED  = 4       # reversals within window to trigger
        self._REVERSAL_WINDOW    = 20      # ticks a reversal stays "fresh"
        self._TICKLE_STOP_TICKS  = 30      # ticks of no-reversal before stop

        # ── Hit Mode state ────────────────────────────────────────────────────
        self._hit_mode           = False   # Is Hit Mode currently active?
        self._fist_pixbuf        = None    # Loaded fist image
        self._fist_win           = None    # Transparent overlay window for fist
        self._fist_x             = 0.0    # Current fist centre x (screen)
        self._fist_y             = 0.0    # Current fist centre y (screen)
        self._fist_angle         = 0.0    # Current rotation angle (degrees)
        self._fist_prev_x        = 0.0    # Previous cursor x for swipe detection
        self._fist_prev_y        = 0.0    # Previous cursor y for swipe detection
        self._fist_cursor_vx     = 0.0    # Running cursor velocity x
        self._fist_cursor_vy     = 0.0    # Running cursor velocity y
        self._hit_active         = False   # King currently flying from a hit
        self._hit_tick           = 0
        self._hit_vx             = 0.0    # Physics velocity x at moment of hit
        self._hit_vy             = 0.0    # Physics velocity y at moment of hit
        self._hit_angular_v      = 0.0    # Spin speed from hit
        self._hit_sound_cooldown = 0       # ticks remaining before hit.mp3 can play again
        self._HIT_SOUND_COOLDOWN = 14      # ~230ms minimum between hit sounds (~3 overlaps max at 60fps)
        self._oh_sound_cooldown  = 0       # ticks remaining before king-oah can play again (hit mode only)
        self._OH_SOUND_COOLDOWN  = 22      # ~370ms minimum between oh sounds in hit mode
        self._hit_recovering     = False  # Playing the indignant recovery anim
        self._hit_recover_tick   = 0
        self._HIT_RECOVER_TICKS  = 44    # ~700ms at 60fps
        self._FIST_SIZE          = 96     # Display size of the fist cursor
        self._HIT_SWIPE_SPEED    = 20     # px/tick minimum to register a hit
        self._fist_alpha_w       = 1
        self._fist_alpha_h       = 1
        self._fist_alpha_map     = None
        self._FIST_ALPHA_THR     = 30

        # ── Food / Dinner Machine state ───────────────────────────────────────
        self._food_dragging    = False   # food currently bound to cursor?
        self._food_pixbuf      = None    # pixbuf of food being dragged / placed
        self._food_alpha_map   = None
        self._food_placed      = False   # food has been placed on desktop
        self._food_x           = 0.0    # placed food top-left x
        self._food_y           = 0.0    # placed food top-left y
        self._eating           = False   # King is in eat sequence?
        self._eat_phase        = ""      # "run" | "eat" | "burp"
        self._eat_tick         = 0
        self._eat_target_x     = 0.0    # x the King runs toward
        self._eat_target_y     = 0.0
        self._eat_food_devour  = 0      # wobble tick for food while being eaten
        self._saved_anim       = "walk" # restore after eating
        self._saved_vx         = SPEED
        self._saved_vy         = SPEED
        self._food_alpha       = 1.0    # opacity of food window (fades out when eaten)
        self._food_scale       = 1.0    # shrink scale during eating (1.0 → 0.0)

        # ── Desktop mess / Sponge Mode state ──────────────────────────────────
        self._shitting_enabled    = True
        self._defecation_due_at   = None
        self._defecation_pending  = False
        self._defecating          = False
        self._defecation_tick     = 0
        self._defecation_saved_anim = "walk"
        self._defecation_saved_vx = SPEED
        self._defecation_saved_vy = SPEED
        self._defecation_saved_facing = 1
        self._DEFECATION_TICKS    = 96
        self._DEFECATION_OAH_INTERVAL = 30
        self._POOP_SIZE           = 128
        self._poop_stains         = []
        self._sponge_mode         = False
        self._sponge_pixbuf       = None
        self._sponge_alpha_map    = None
        self._SPONGE_SIZE         = 128
        self._SPONGE_ALPHA_THR    = 30
        self._SPONGE_ALPHA_STEP   = 32
        self._SPONGE_STAMP_TICKS  = 6
        self._sponge_stamp_tick   = 0
        self._sponge_prev_x       = None
        self._sponge_prev_y       = None
        self._sponge_scrub_channel = None
        self._sponge_scrub_sound   = None
        self._sponge_scrub_proc    = None
        self._shop_oil_scrub_ticks = 0

        # ── Morshu's Shop state ───────────────────────────────────────────────
        self._shop_items = []
        self._shop_rope = None
        self._shop_oiled = False
        self._shop_burn_sound = None
        self._shop_burn_channel = None
        self._shop_burn_proc = None
        self._shop_ash = None
        self._shop_blasts = []
        self._shop_rope_oah_cooldown = 0
        self._shop_btn_hover = False
        self._shop_burning = False
        self._shop_fire_tick = 0
        self._shop_fire_oah_cooldown = 0
        self._shop_fire_vx = 0.0
        self._shop_fire_vy = 0.0
        self._food_bin_angry = False
        self._food_bin_angry_tick = 0
        self._food_bin_angry_x = 0.0
        self._food_bin_angry_y = 0.0
        self._RECYCLE_BIN_SIZE = 96
        self._recycle_bin_win = None
        self._recycle_bin_pixbuf = None
        self._recycle_bin_alpha = None
        self._recycle_bin_x = 0
        self._recycle_bin_y = 0
        self._x11_lib = None
        self._x11_display = None
        self._x11_root = 0
        self._space_keycode = 0
        self._space_was_down = False
        self._right_button_was_down = False

        # ── Fat / Explode state ───────────────────────────────────────────────
        self._fat_points        = 0      # accumulated fat points across all meals
        self._fat_scale         = 1.0    # visual size multiplier from fatness (1.0 → up to ~1.8)
        self._explode_armed     = False  # True only while a genuine explode is pending/active
        self._exploding         = False  # King is in the explode sequence
        self._explode_tick      = 0
        self._explode_hidden    = False  # True during the 5-second disappear window
        self._explode_hide_t    = 0      # ticks elapsed while hidden
        self._EXPLODE_HIDE_TICKS = 300   # 5 seconds @ 60fps
        self._explode_walk_in   = False  # True while King is walking in from edge
        self._explode_walk_tick = 0      # tick counter within walk-in phase
        self._explode_walk_side = 1      # +1 = from right edge, -1 = from left edge
        self._explode_recovery  = False  # True during piece-of-shit recovery after walk-in
        self._explode_recover_t = 0

        # ── Combo score state ─────────────────────────────────────────────────
        # Score only counts hits while ALREADY airborne (2nd punch onward).
        # _combo_score   : current airborne hit count (resets when new combo starts)
        # _combo_locked  : score from the last completed combo, shown until next one
        # _combo_visible : True when the counter window should be displayed
        # _combo_airborne: True once the King has been hit at least once this flight
        #                  (so the very first launch doesn't score)
        self._combo_score    = 0
        self._combo_locked   = None   # None = never scored yet, int = last score
        self._combo_visible  = False
        self._combo_airborne = False  # flips True on first hit, scores from 2nd onward

        # ── Aggressive Mode state ─────────────────────────────────────────────
        # The King periodically picks a closeable windowed window, marches to
        # its X button, yells "Enough!", kicks it shut with hit.mp3, then
        # laughs victoriously.
        self._aggressive_mode       = False   # toggled from tray menu (off by default)
        self._aggr_state            = "idle"  # "idle"|"walk"|"kick"|"laugh"
        self._aggr_tick             = 0       # frame counter within current phase
        self._aggr_target_x         = 0.0    # screen X of window X-button
        self._aggr_target_y         = 0.0    # screen Y of window X-button
        self._aggr_window_id        = None   # xid / wnck window being executed
        self._aggr_cooldown         = 0      # ticks before next hunt (set to ~15 s on start/finish)
        self._AGGR_COOLDOWN_TICKS   = 900    # 15 seconds at 60 fps
        self._aggr_saved_anim       = "walk"
        self._aggr_saved_vx         = SPEED
        self._aggr_saved_vy         = SPEED
        self._aggr_saved_facing     = 1
        # Kick sub-phases: "approach" → "windup" → "boot" → "recover"
        self._aggr_kick_phase       = "approach"
        self._aggr_kick_tick        = 0
        self._AGGR_WINDUP_TICKS     = 18    # king leans back
        self._AGGR_BOOT_TICKS       = 10    # the actual boot
        self._AGGR_RECOVER_TICKS    = 14    # settling

        # Window-moved interruption state
        # Tracks the last known position of the target's X button so we notice
        # if the window is dragged while the King is marching toward it.
        self._aggr_last_btn_x       = 0.0   # btn_x we saw last tick
        self._aggr_last_btn_y       = 0.0   # btn_y we saw last tick
        self._aggr_move_threshold   = 12    # px the button must travel to count as moved

        # Indignation sub-state: played when the target window moves mid-walk
        # _aggr_state becomes "indignant" for _AGGR_INDIGNANT_TICKS frames,
        # then returns to "walk" toward the (updated) button position.
        self._aggr_indignant_tick   = 0
        self._AGGR_INDIGNANT_TICKS  = 38    # ~630 ms at 60 fps

        # Tantrum tracking: how many times has the window moved "recently"?
        # Each move increments the counter; it decays over time.
        # When it exceeds _AGGR_TANTRUM_THRESHOLD the King throws a tantrum.
        self._aggr_move_events      = 0     # recent move-event count
        self._aggr_move_decay       = 0     # ticks until next decay tick
        self._AGGR_MOVE_DECAY_TICKS = 90    # one decay every ~1.5 s
        self._AGGR_TANTRUM_THRESHOLD= 4     # move-events before tantrum starts
        self._aggr_tantrum_active   = False # currently in tantrum mode?
        self._aggr_tantrum_tick     = 0     # frame counter within tantrum
        # Tantrum spam: king-oah every 400 ms = every 25 ticks at 60 fps
        self._AGGR_TANTRUM_OAH_INTERVAL = 25
        self._AGGR_LAUGH_TICKS      = 150   # ~2.5 s of gloating

        # Desktop-icon kick state. The randomized delay is measured in ticks
        # and counts down while Aggressive Mode is active.
        self._aggr_icon_cooldown    = random.randint(3600, 7200)
        self._aggr_icon_path        = None
        self._aggr_icon_x           = 0.0
        self._aggr_icon_y           = 0.0
        self._aggr_icon_king_x      = 0.0
        self._aggr_icon_king_y      = 0.0
        self._aggr_icon_side        = 1
        self._aggr_icon_phase       = "walk"
        self._aggr_icon_tick        = 0
        self._AGGR_ICON_STARE_TICKS = 180   # 3 seconds at 60 fps
        self._AGGR_ICON_WALK_SPEED  = 2.2
        self._AGGR_ICON_ITEM_W      = 96
        self._AGGR_ICON_ITEM_H      = 100
        self._AGGR_ICON_GAP         = 8

        # ── Food particle system ──────────────────────────────────────────────
        # Each particle: [x, y, vx, vy, size, r, g, b, a, age, max_age, rot, rot_v]
        self._food_particles   = []
        self._particle_win     = None   # fullscreen transparent overlay

        # ── Blood system (explosion only) ─────────────────────────────────────
        # Drops: [x, y, vx, vy, size, a, rot, rot_v]  — flying phase
        # Splatters: [x, y, size, a, age, max_age, seed]  — landed, fades over 10 s
        self._blood_drops      = []
        self._blood_splatters  = []
        _BLOOD_SPLATTER_TICKS  = 600   # 10 s @ 60 fps
        self._BLOOD_SPLATTER_TICKS = _BLOOD_SPLATTER_TICKS

        self._pick_new_behaviour()
        self._build_tray()
        self._build_dinner_machine()
        self._build_food_window()
        self._build_particle_window()
        self._build_hit_mode_button()
        self._build_sponge_mode_button()
        self._build_morshu_shop_button()
        self._build_fist_window()
        self._build_sponge_window()
        self.sponge_btn_win.set_sensitive(self._sponge_pixbuf is not None)
        self.sponge_btn_win.set_visible(
            self._shitting_enabled and self._sponge_pixbuf is not None)
        self._build_score_window()
        self._build_recycle_bin_window()
        self._init_spacebar_tracking()

        self.win.resize(BASE_W, BASE_H)
        self.win.move(int(self.x), int(self.y))
        self._last_window_position = (int(self.x), int(self.y))
        self.win.show_all()

        # Announce arrival — play Mah-Boi once immediately on launch
        mah_boi = os.path.join(SOUNDS_DIR, "Mah-Boi.mp3")
        if os.path.isfile(mah_boi):
            self._play_voice(mah_boi)

        GLib.timeout_add(TICK_MS, self._tick)

    # ── Audio ──────────────────────────────────────────────────────────────────
    def _play_voice(self, path):
        """Fire-and-forget audio in a daemon thread so GTK isn't blocked.

        Only voice lines go through this path; SFX use _play_sfx_nonblocking /
        _play_sfx_blocking.
        """
        if self._audio_playing or not path:
            return
        self._audio_playing = True

        def _worker():
            try:
                if AUDIO == "pygame":
                    sound = pygame.mixer.Sound(path)
                    ch = sound.play()
                    self._voice_channel = ch
                    import time
                    while ch.get_busy():
                        time.sleep(0.05)
                    self._voice_channel = None
                else:
                    proc = subprocess.Popen(["aplay", path],
                                            stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL)
                    self._voice_proc = proc
                    proc.wait()
                    self._voice_proc = None
            finally:
                self._audio_playing = False

        t = threading.Thread(target=_worker, daemon=True)
        t.start()

    def _stop_voice(self):
        """Immediately cut off any currently-playing voice line."""
        if AUDIO == "pygame":
            ch = self._voice_channel
            if ch is not None:
                ch.stop()
                self._voice_channel = None
        else:
            proc = self._voice_proc
            if proc is not None:
                proc.terminate()
                self._voice_proc = None
        self._audio_playing = False

    def _start_goodbye(self):
        """Fire king-oah.mp3 immediately at the start of the death animation."""
        path = GOODBYE_CLIP
        if not os.path.isfile(path):
            return
        if AUDIO == "pygame":
            try:
                sound = pygame.mixer.Sound(path)
                sound.play()
            except Exception:
                pass
        else:
            subprocess.Popen(["aplay", path],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)

    def _play_goodbye(self):
        """Wait for the goodbye clip to finish, then quit."""
        import time
        if AUDIO == "pygame":
            while pygame.mixer.get_busy():
                time.sleep(0.05)
        # aplay was Popen'd; it runs to completion on its own
        Gtk.main_quit()

    # ── Dinner Machine ────────────────────────────────────────────────────────
    def _build_dinner_machine(self):
        """Create the always-on-top dinner machine window anchored bottom-right."""
        if not os.path.isfile(DINNER_MACHINE_PNG):
            self.dm_win = None
            return

        self.dm_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(
            DINNER_MACHINE_PNG, DINNER_MACHINE_SIZE, DINNER_MACHINE_SIZE)

        self.dm_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self.dm_win.set_decorated(False)
        self.dm_win.set_app_paintable(True)
        self.dm_win.set_keep_above(True)
        self.dm_win.set_skip_taskbar_hint(True)
        self.dm_win.set_skip_pager_hint(True)
        self.dm_win.set_accept_focus(False)

        screen = self.dm_win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.dm_win.set_visual(visual)

        self.dm_win.connect("draw", self._draw_dinner_machine)
        self.dm_win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.dm_win.connect("button-press-event", self._on_dinner_machine_click)

        self.dm_win.resize(DINNER_MACHINE_SIZE, DINNER_MACHINE_SIZE)
        # Place 40px from right, 60px from bottom (avoids taskbar)
        dm_x = self.desk_w - DINNER_MACHINE_SIZE - 40
        dm_y = self.desk_h - DINNER_MACHINE_SIZE - 60
        self.dm_win.move(dm_x, dm_y)
        self.dm_win.show_all()

    def _draw_dinner_machine(self, widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)   # CLEAR
        cr.paint()
        cr.set_operator(2)   # OVER
        Gdk.cairo_set_source_pixbuf(cr, self.dm_pixbuf, 0, 0)
        cr.paint()
        return False

    def _on_dinner_machine_click(self, widget, event):
        """Left-click on the machine → pick a random food and bind it to cursor."""
        if event.button != 1:
            return
        if self._food_dragging or self._food_placed or self._eating:
            return  # already mid-sequence
        if not FOOD_IMAGES:
            return

        food_path = random.choice(FOOD_IMAGES)
        self._current_food_path = food_path   # remember for fat-point lookup
        self.dm_win.get_window().set_cursor(
            Gdk.Cursor.new_for_display(Gdk.Display.get_default(), Gdk.CursorType.BLANK_CURSOR))
        self._food_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(
            food_path, FOOD_DISPLAY_SIZE, FOOD_DISPLAY_SIZE)
        self._food_alpha_map = self._build_alpha_map(self._food_pixbuf)
        self._food_dragging = True
        self._food_drag_x = int(event.x_root) - FOOD_DISPLAY_SIZE // 2
        self._food_drag_y = int(event.y_root) - FOOD_DISPLAY_SIZE // 2
        self.food_win.move(self._food_drag_x, self._food_drag_y)
        self.food_win.show_all()

    # ── Food drag window ──────────────────────────────────────────────────────
    def _build_food_window(self):
        """Transparent window that follows the cursor while dragging food."""
        self.food_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self.food_win.set_decorated(False)
        self.food_win.set_app_paintable(True)
        self.food_win.set_keep_above(True)
        self.food_win.set_skip_taskbar_hint(True)
        self.food_win.set_skip_pager_hint(True)
        self.food_win.set_accept_focus(False)

        screen = self.food_win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.food_win.set_visual(visual)

        self.food_win.connect("draw", self._draw_food_window)
        self.food_win.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK |
            Gdk.EventMask.POINTER_MOTION_MASK)
        self.food_win.connect("button-press-event", self._on_food_click)
        self.food_win.connect("motion-notify-event", self._on_food_motion)

        self._food_canvas_size = FOOD_DISPLAY_SIZE
        self.food_win.resize(FOOD_DISPLAY_SIZE, FOOD_DISPLAY_SIZE)
        # Don't show yet — shown when dragging starts

    def _draw_food_window(self, widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)
        if self._food_pixbuf:
            # Wobble + shrink animation while being eaten
            if self._eating and self._eat_phase == "eat":
                t = self._eat_food_devour
                # Wobble on top of the overall shrink scale
                wobble_sx = 1.0 + 0.18 * math.sin(t * 0.8)
                wobble_sy = 1.0 - 0.18 * math.sin(t * 0.8)
                ang = 15 * math.sin(t * 0.6)
                scale = self._food_scale   # shrinks 1.0 → 0.0 as King eats
                # Canvas is sized to the diagonal (see _tick_eat_sequence), so
                # anchor transforms around the canvas centre, not the image corner
                cx = self._food_canvas_size / 2
                cy = self._food_canvas_size / 2
                cr.translate(cx, cy)
                cr.rotate(math.radians(ang))
                cr.scale(wobble_sx * scale, wobble_sy * scale)
                # Draw image centred on the canvas centre
                cr.translate(-FOOD_DISPLAY_SIZE / 2, -FOOD_DISPLAY_SIZE / 2)
            else:
                # Static (placed / dragging) — image fills the window exactly
                cr.translate(self._food_canvas_size / 2 - FOOD_DISPLAY_SIZE / 2,
                             self._food_canvas_size / 2 - FOOD_DISPLAY_SIZE / 2)
            Gdk.cairo_set_source_pixbuf(cr, self._food_pixbuf, 0, 0)
            cr.paint_with_alpha(self._food_alpha)
        return False

    # ── Particle window ───────────────────────────────────────────────────────
    def _build_particle_window(self):
        """Fullscreen transparent overlay that draws all food particles."""
        self._particle_win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self._particle_win.set_decorated(False)
        self._particle_win.set_app_paintable(True)
        self._particle_win.set_keep_above(True)
        self._particle_win.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self._particle_win.set_skip_taskbar_hint(True)
        self._particle_win.set_skip_pager_hint(True)
        self._particle_win.set_accept_focus(False)

        screen = self._particle_win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self._particle_win.set_visual(visual)

        self._particle_win.connect("draw", self._draw_particles)
        self._particle_win.resize(self.desk_w, self.desk_h)
        self._particle_win.move(0, 0)

        # Make fully click-through so it never steals input
        self._particle_win.connect("realize", self._make_particle_click_through)
        # Don't show yet — shown only when particles are active

    def _make_particle_click_through(self, widget):
        self._set_window_click_through(widget, True)

    def _draw_particles(self, widget, cr):
        """Draw all live particles onto the fullscreen overlay."""
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)   # CLEAR
        cr.paint()
        cr.set_operator(2)   # OVER

        for blast_x, blast_y, age, duration in self._shop_blasts:
            progress = age / duration
            alpha = 1.0 - progress
            radius = 18 + progress * 76
            cr.set_source_rgba(0.20, 0.15, 0.10, alpha * 0.45)
            cr.arc(blast_x, blast_y, radius, 0, 2 * math.pi)
            cr.fill()
            cr.set_source_rgba(1.0, 0.22, 0.02, alpha * 0.86)
            cr.arc(blast_x, blast_y, radius * 0.68, 0, 2 * math.pi)
            cr.fill()
            cr.set_source_rgba(1.0, 0.74, 0.08, alpha)
            cr.arc(blast_x, blast_y, radius * 0.39, 0, 2 * math.pi)
            cr.fill()
            cr.set_source_rgba(1.0, 0.96, 0.66, alpha * 0.95)
            cr.arc(blast_x, blast_y, radius * 0.17, 0, 2 * math.pi)
            cr.fill()

        for p in self._food_particles:
            px, py, vx, vy, size, r, g, b, a, age, max_age, rot, rot_v = p
            if a <= 0:
                continue
            cr.save()
            cr.translate(px, py)
            cr.rotate(math.radians(rot))
            # Draw a chunky little square pixel-chunk
            half = size / 2
            cr.set_source_rgba(r, g, b, a)
            cr.rectangle(-half, -half, size, size)
            cr.fill()
            # Tiny dark outline for the "pixel chunk" look
            cr.set_source_rgba(r * 0.5, g * 0.5, b * 0.5, a * 0.6)
            cr.set_line_width(1.0)
            cr.rectangle(-half, -half, size, size)
            cr.stroke()
            cr.restore()

        # ── Blood drops (flying) ──────────────────────────────────────────────
        for d in self._blood_drops:
            bx, by, vx, vy, size, a, rot, rot_v = d
            if a <= 0:
                continue
            cr.save()
            cr.translate(bx, by)
            cr.rotate(math.radians(rot))
            # Teardrop: elongated ellipse with a pointed tail in the direction of travel
            speed = math.hypot(vx, vy)
            stretch = min(2.6, 1.0 + speed / 14.0)
            rx = size * 0.45
            ry = size * 0.45 * stretch
            # Main drop — deep crimson
            cr.scale(rx, ry)
            cr.arc(0, 0, 1.0, 0, 2 * math.pi)
            cr.restore()   # restore before set_source so scale doesn't affect colour
            cr.save()
            cr.translate(bx, by)
            cr.rotate(math.radians(rot))
            cr.scale(rx, ry)
            cr.arc(0, 0, 1.0, 0, 2 * math.pi)
            cr.set_source_rgba(0.72, 0.04, 0.04, a)
            cr.fill()
            # Bright highlight — tiny ellipse offset toward 10-o'clock
            cr.arc(-0.28, -0.28, 0.22, 0, 2 * math.pi)
            cr.set_source_rgba(1.0, 0.35, 0.35, a * 0.55)
            cr.fill()
            cr.restore()

        # ── Blood splatters (landed, persistent) ──────────────────────────────
        for s in self._blood_splatters:
            sx, sy, size, a, age, max_age, seed = s
            if a <= 0:
                continue
            rng = random.Random(seed)   # deterministic per-splatter shape

            # Central pool — flattened ellipse hugging the floor
            cr.save()
            cr.translate(sx, sy)
            cr.scale(1.0, 0.38)   # squash vertically — it's on a floor
            cr.arc(0, 0, size * 0.5, 0, 2 * math.pi)
            cr.set_source_rgba(0.55, 0.02, 0.02, a)
            cr.fill()
            cr.restore()

            # Darker core
            cr.save()
            cr.translate(sx, sy)
            cr.scale(1.0, 0.38)
            cr.arc(0, 0, size * 0.28, 0, 2 * math.pi)
            cr.set_source_rgba(0.30, 0.0, 0.0, a)
            cr.fill()
            cr.restore()

            # Spatter arms — 5-9 irregular blobs radiating outward
            n_arms = rng.randint(5, 9)
            for i in range(n_arms):
                arm_angle  = rng.uniform(0, 2 * math.pi)
                arm_dist   = rng.uniform(size * 0.45, size * 1.05)
                blob_r     = rng.uniform(size * 0.07, size * 0.22)
                blobx      = sx + math.cos(arm_angle) * arm_dist
                bloby      = sy + math.sin(arm_angle) * arm_dist * 0.38
                cr.save()
                cr.translate(blobx, bloby)
                cr.scale(1.0, 0.38)
                cr.arc(0, 0, blob_r, 0, 2 * math.pi)
                cr.set_source_rgba(0.60, 0.03, 0.03, a * rng.uniform(0.7, 1.0))
                cr.fill()
                cr.restore()

                # Thin streak connecting arm blob to pool
                cr.save()
                cr.set_source_rgba(0.55, 0.02, 0.02, a * 0.55)
                cr.set_line_width(max(1.0, blob_r * 0.6))
                cr.move_to(sx, sy)
                cr.line_to(blobx, bloby)
                cr.stroke()
                cr.restore()

            # Tiny satellite droplets
            n_dots = rng.randint(4, 8)
            for _ in range(n_dots):
                dot_angle = rng.uniform(0, 2 * math.pi)
                dot_dist  = rng.uniform(size * 0.9, size * 1.6)
                dot_r     = rng.uniform(size * 0.03, size * 0.09)
                dotx      = sx + math.cos(dot_angle) * dot_dist
                doty      = sy + math.sin(dot_angle) * dot_dist * 0.38
                cr.save()
                cr.translate(dotx, doty)
                cr.scale(1.0, 0.38)
                cr.arc(0, 0, dot_r, 0, 2 * math.pi)
                cr.set_source_rgba(0.65, 0.05, 0.05, a * rng.uniform(0.5, 0.9))
                cr.fill()
                cr.restore()

        if self._shop_rope is not None:
            rope = self._shop_rope
            end_x, end_y = rope["anchor"] or (rope["x"], rope["y"])
            king_x, king_y = self._shop_rope_head_position()
            cr.set_source_rgba(0.48, 0.27, 0.12, 0.96)
            cr.set_line_width(5)
            cr.set_line_cap(1)
            cr.move_to(end_x, end_y)
            cr.curve_to((end_x + king_x) / 2, end_y + 20,
                        (end_x + king_x) / 2, king_y - 20, king_x, king_y)
            cr.stroke()
            cr.set_source_rgba(0.78, 0.58, 0.32, 0.9)
            cr.set_line_width(1.5)
            cr.move_to(end_x, end_y)
            cr.line_to(king_x, king_y)
            cr.stroke()

        if self._shop_ash is not None:
            ash_x, ash_y = self._shop_ash
            cr.set_source_rgba(0.19, 0.18, 0.17, 0.88)
            cr.save()
            cr.translate(ash_x, ash_y)
            cr.scale(1.0, 0.38)
            cr.arc(0, 0, 34, 0, 2 * math.pi)
            cr.fill()
            cr.restore()
            cr.set_source_rgba(0.38, 0.36, 0.33, 0.75)
            for ash_dx, ash_dy, ash_size in (
                    (-24, -5, 8), (-12, -11, 10), (3, -13, 9),
                    (18, -8, 11), (27, -2, 7), (0, -5, 12)):
                cr.arc(ash_x + ash_dx, ash_y + ash_dy,
                       ash_size, 0, 2 * math.pi)
                cr.fill()

        return False

    def _spawn_food_particles(self, count=35):
        """Sample opaque pixels from the food pixbuf and launch them as particles."""
        pb = self._food_pixbuf
        if pb is None:
            return

        # Build pixel data at display size
        scaled = pb.scale_simple(FOOD_DISPLAY_SIZE, FOOD_DISPLAY_SIZE,
                                 GdkPixbuf.InterpType.BILINEAR)
        has_alpha  = scaled.get_has_alpha()
        n_ch       = scaled.get_n_channels()
        rowstride  = scaled.get_rowstride()
        raw        = scaled.get_pixels()
        w          = scaled.get_width()
        h          = scaled.get_height()

        # Collect all opaque pixel positions + their colours
        opaque = []
        step = max(1, (w * h) // 800)   # sample at most ~800 candidates for speed
        for i in range(0, w * h, step):
            px_x = i % w
            px_y = i // w
            off  = px_y * rowstride + px_x * n_ch
            if has_alpha:
                alpha_val = raw[off + n_ch - 1]
                if alpha_val < 30:
                    continue
            r = raw[off]     / 255.0
            g = raw[off + 1] / 255.0
            b = raw[off + 2] / 255.0
            opaque.append((px_x, px_y, r, g, b))

        if not opaque:
            return

        # Food window's current screen position (centre of the food image)
        food_screen_x = int(self._food_x) + FOOD_DISPLAY_SIZE // 2
        food_screen_y = int(self._food_y) + FOOD_DISPLAY_SIZE // 2

        for _ in range(count):
            src_x, src_y, r, g, b = random.choice(opaque)
            # Map pixel coords to screen coords
            world_x = float(int(self._food_x) + src_x)
            world_y = float(int(self._food_y) + src_y)

            # Random outward velocity with a heavy upward bias (food flies!)
            angle   = random.uniform(-math.pi, math.pi)
            speed   = random.uniform(3, 14)
            vx      = math.cos(angle) * speed
            vy      = math.sin(angle) * speed - random.uniform(2, 8)  # upward kick

            size    = random.uniform(5, 16)   # chunky pixel chunks, very low-fi
            max_age = random.randint(35, 75)
            rot     = random.uniform(0, 360)
            rot_v   = random.uniform(-12, 12)

            self._food_particles.append(
                [world_x, world_y, vx, vy, size, r, g, b, 1.0, 0, max_age, rot, rot_v]
            )

    def _tick_particles(self):
        """Advance all particles: gravity, fade, cull dead ones."""
        GRAVITY = 0.55
        alive = []
        for p in self._food_particles:
            p[3] += GRAVITY      # vy += gravity
            p[0] += p[2]         # x  += vx
            p[1] += p[3]         # y  += vy
            p[2] *= 0.96         # drag on vx
            p[9]  += 1           # age++
            p[11] += p[12]       # rot += rot_v
            # Fade out over last 40% of life
            fade_start = p[10] * 0.6
            if p[9] > fade_start:
                p[8] = max(0.0, 1.0 - (p[9] - fade_start) / (p[10] - fade_start))
            if p[9] < p[10] and p[1] < self.desk_h + 50:
                alive.append(p)
        self._food_particles = alive

        # ── Blood drops ───────────────────────────────────────────────────────
        BLOOD_GRAVITY = 0.7
        still_flying = []
        for d in self._blood_drops:
            d[3] += BLOOD_GRAVITY   # vy += gravity
            d[0] += d[2]            # x  += vx
            d[1] += d[3]            # y  += vy
            d[2] *= 0.97            # gentle air drag on vx
            d[6] += d[7]            # rot += rot_v
            # Convert to splatter when it hits the screen floor (or goes off-screen)
            if d[1] >= self.desk_h - d[5] * 0.5:
                splat_size = d[4] * random.uniform(2.8, 4.5)  # splatters spread out
                seed       = random.randint(0, 0xFFFF)
                # [x, y, size, a, age, max_age, seed]
                self._blood_splatters.append(
                    [d[0], self.desk_h - 2, splat_size, 1.0, 0, self._BLOOD_SPLATTER_TICKS, seed]
                )
            elif d[0] > -60 and d[0] < self.desk_w + 60:
                still_flying.append(d)
        self._blood_drops = still_flying

        # ── Blood splatters — age and fade ────────────────────────────────────
        FADE_START_FRAC = 0.75   # solid for first 75 %, then fade over last 25 %
        alive_splatters = []
        for s in self._blood_splatters:
            s[4] += 1   # age++
            fade_start = s[5] * FADE_START_FRAC
            if s[4] > fade_start:
                s[3] = max(0.0, 1.0 - (s[4] - fade_start) / (s[5] - fade_start))
            if s[4] < s[5]:
                alive_splatters.append(s)
        self._blood_splatters = alive_splatters

        self._shop_blasts = [
            [x, y, age + 1, duration]
            for x, y, age, duration in self._shop_blasts
            if age + 1 < duration
        ]
        any_active = bool(alive or still_flying or alive_splatters)
        any_active = (any_active or bool(self._shop_blasts)
                      or self._shop_ash is not None
                      or self._shop_rope is not None)
        if any_active:
            if not self._particle_win.get_visible():
                self._particle_win.show_all()
                self._set_window_click_through(self._particle_win, True)
            self._particle_win.queue_draw()
        else:
            self._particle_win.hide()

    def _on_food_motion(self, widget, event):
        if self._food_dragging:
            self._food_drag_x = int(event.x_root) - FOOD_DISPLAY_SIZE // 2
            self._food_drag_y = int(event.y_root) - FOOD_DISPLAY_SIZE // 2
            self.food_win.move(self._food_drag_x, self._food_drag_y)

    def _on_food_click(self, widget, event):
        """Left-click while dragging → place food if not on the King."""
        if event.button != 1 or not self._food_dragging or self._defecating:
            return
        fx = int(event.x_root) - FOOD_DISPLAY_SIZE // 2
        fy = int(event.y_root) - FOOD_DISPLAY_SIZE // 2
        if self._food_overlaps_recycle_bin(fx, fy):
            self._discard_dragged_food()
            return True
        # Collision check with King
        king_rect = (int(self.x), int(self.y), BASE_W, BASE_H)
        food_rect = (fx, fy, FOOD_DISPLAY_SIZE, FOOD_DISPLAY_SIZE)
        if self._rects_overlap(king_rect, food_rect):
            return  # Can't place on the King

        # Place the food
        self._food_dragging = False
        self._food_placed   = True
        self._food_x        = float(fx)
        self._food_y        = float(fy)
        self._food_alpha    = 1.0
        self.food_win.move(fx, fy)
        self.food_win.queue_draw()
        # Restore cursor
        if self.dm_win:
            self.dm_win.get_window().set_cursor(None)

        # Start the King's eat sequence
        self._start_eat_sequence()
        return True

    def _discard_dragged_food(self):
        self._food_dragging = False
        self._food_placed = False
        self._food_pixbuf = None
        self._food_alpha_map = None
        self.food_win.hide()
        if self.dm_win and self.dm_win.get_window():
            self.dm_win.get_window().set_cursor(None)
        self._start_food_bin_angry()

    def _start_food_bin_angry(self):
        if self._dying or self._exploding or self._shop_burning:
            return
        self._food_bin_angry = True
        self._food_bin_angry_tick = 0
        self._food_bin_angry_x = self.x
        self._food_bin_angry_y = self.y
        self._stop_voice()
        self._play_sfx_nonblocking(PIECE_SFX)

    def _tick_food_bin_angry(self):
        tick = self._food_bin_angry_tick
        self._food_bin_angry_tick += 1
        wobble = math.sin(tick * 1.25)
        if self._shop_rope is None:
            self.x = self._food_bin_angry_x + 7 * wobble
            self.y = self._food_bin_angry_y - abs(wobble) * 5
            self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))
            self.y = max(0.0, min(float(self.desk_h - BASE_H), self.y))
        self.angle = 24 * wobble + 8 * math.sin(tick * 2.4)
        self.squish_x = self._fat_scale * (1 + 0.12 * abs(wobble))
        self.squish_y = self._fat_scale * (1 - 0.16 * abs(wobble))
        if self._food_bin_angry_tick >= self._FOOD_BIN_ANGRY_TICKS:
            self._food_bin_angry = False
            self.x = self._food_bin_angry_x
            self.y = self._food_bin_angry_y
            self.angle = 0.0
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale

    @staticmethod
    def _rects_overlap(r1, r2):
        x1, y1, w1, h1 = r1
        x2, y2, w2, h2 = r2
        return not (x1 + w1 <= x2 or x2 + w2 <= x1 or
                    y1 + h1 <= y2 or y2 + h2 <= y1)

    # ── Eat sequence ──────────────────────────────────────────────────────────
    def _start_eat_sequence(self):
        """king-hoa.mp3, King flips toward food, runs to it, eats, burps."""
        self._eating = True
        self._eat_phase = "run"
        self._eat_tick  = 0
        self._eat_food_devour = 0
        self._food_alpha = 1.0
        self._food_scale = 1.0
        self._food_particles = []   # clear any leftover particles

        # Save current behaviour
        self._saved_anim = self.anim
        self._saved_vx   = self.vx
        self._saved_vy   = self.vy

        # Cut off any voice line so the excited HOA can be heard clearly
        self._stop_voice()
        # Play king-hoa (non-blocking, doesn't block other audio)
        self._play_sfx_nonblocking(FOOD_EXCITED_CLIP)

        # Determine which side of the food to run to
        food_cx = self._food_x + FOOD_DISPLAY_SIZE / 2
        king_cx = self.x + BASE_W / 2
        if king_cx < food_cx:
            # King is left of food → run to left side, face right
            self._eat_target_x = self._food_x - BASE_W + 20
            self.facing = 1
        else:
            # King is right of food → run to right side, face left
            self._eat_target_x = self._food_x + FOOD_DISPLAY_SIZE - 20
            self.facing = -1
        self._eat_target_y = self._food_y + FOOD_DISPLAY_SIZE / 2 - BASE_H / 2

        # Clamp target to desktop
        self._eat_target_x = max(0.0, min(float(self.desk_w - BASE_W), self._eat_target_x))
        self._eat_target_y = max(0.0, min(float(self.desk_h - BASE_H), self._eat_target_y))

    def _play_sfx_nonblocking(self, path):
        """Play a sound effect without blocking the audio_playing guard."""
        if not path or not os.path.isfile(path):
            return
        def _worker():
            try:
                if AUDIO == "pygame":
                    sound = pygame.mixer.Sound(path)
                    sound.play()
                else:
                    subprocess.Popen(["aplay", path],
                                     stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
            except Exception:
                pass
        threading.Thread(target=_worker, daemon=True).start()

    def _play_sfx_blocking(self, path, done_cb):
        """Play a sound effect and call done_cb (via GLib.idle_add) when done."""
        if not path or not os.path.isfile(path):
            GLib.idle_add(done_cb)
            return
        def _worker():
            try:
                if AUDIO == "pygame":
                    sound = pygame.mixer.Sound(path)
                    ch = sound.play()
                    import time
                    while ch.get_busy():
                        time.sleep(0.05)
                else:
                    subprocess.run(["aplay", path],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
            except Exception:
                pass
            GLib.idle_add(done_cb)
        threading.Thread(target=_worker, daemon=True).start()

    def _tick_eat_sequence(self):
        """Called from _tick when self._eating is True."""
        t = self._eat_tick
        self._eat_tick += 1

        if self._eat_phase == "run":
            # Flip animation for first 15 ticks (spin in place)
            if t < 15:
                self.angle    = (t / 15.0) * 360 * (1 if self.facing == 1 else -1)
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
                return

            # Then run toward the food target
            self.angle = 0.0
            dx = self._eat_target_x - self.x
            dy = self._eat_target_y - self.y
            dist = math.hypot(dx, dy)

            if dist > 6:
                RUN_SPEED = 9
                ratio = RUN_SPEED / dist
                self.x += dx * ratio
                self.y += dy * ratio
                # Funny run animation — rapid stomp squish (fat scale preserved)
                run_t = t - 15
                self.squish_x = (1.0 + 0.3 * math.sin(run_t * 0.7)) * self._fat_scale
                self.squish_y = (1.0 - 0.3 * math.sin(run_t * 0.7)) * self._fat_scale
                self.angle    = 10 * math.sin(run_t * 0.9)
            else:
                # Arrived at food
                self.x = self._eat_target_x
                self.y = self._eat_target_y
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
                self.angle    = 0.0
                self._eat_phase = "eat"
                self._eat_tick  = 0
                self._eat_food_devour = 0
                # Expand food window to diagonal so rotation never clips corners
                diag = math.ceil(math.hypot(FOOD_DISPLAY_SIZE, FOOD_DISPLAY_SIZE))
                self._food_canvas_size = diag
                # Recentre window so the food image stays in the same visual spot
                offset = (diag - FOOD_DISPLAY_SIZE) // 2
                self.food_win.resize(diag, diag)
                self.food_win.move(int(self._food_x) - offset,
                                   int(self._food_y) - offset)
                # Start eating sound (blocking; triggers burp on finish)
                self._play_sfx_blocking(EATING_SFX, self._on_eating_done)

        elif self._eat_phase == "eat":
            self._eat_food_devour += 1
            # King chomping animation — rapid open-close squish (fat scale preserved)
            self.squish_x = (1.0 + 0.25 * math.sin(t * 1.1)) * self._fat_scale
            self.squish_y = (1.0 - 0.25 * math.sin(t * 1.1)) * self._fat_scale
            self.angle    = 5 * math.sin(t * 0.8)

            # Food gradually shrinks as it gets eaten — driven by eating SFX duration.
            # We don't know the clip length, so we just tick the scale down ourselves;
            # _on_eating_done fires when the clip ends and overrides to 0.
            shrink_rate = 0.012   # ~83 ticks to fully disappear at 60fps ≈ 1.4 s
            self._food_scale = max(0.0, self._food_scale - shrink_rate)

            # Spray a small burst of particles on each chomp peak (~every 6 ticks)
            chomp_phase = t % 6
            if chomp_phase == 0 and self._food_scale > 0.05:
                # Burst size scales with remaining food so it tapers off naturally
                burst = max(2, int(8 * self._food_scale))
                self._spawn_food_particles(count=burst)

            self.food_win.queue_draw()

        elif self._eat_phase == "burp":
            # King shudders with satisfaction
            if t < 30:
                self.squish_x = (1.0 + 0.4 * math.sin(t * 0.5)) * self._fat_scale
                self.squish_y = (1.0 - 0.2 * math.sin(t * 0.5)) * self._fat_scale
                self.angle    = 15 * math.sin(t * 0.4)
            else:
                # All done — restore normal behaviour
                self.squish_x   = self._fat_scale
                self.squish_y   = self._fat_scale
                self.angle      = 0.0
                self._eating    = False
                self._food_placed = False
                self._food_pixbuf = None
                self.food_win.hide()
                self.anim = self._saved_anim
                self.vx   = self._saved_vx
                self.vy   = self._saved_vy
                self._pick_new_behaviour()

    def _on_eating_done(self):
        """Callback when eating.mp3 finishes — explode remaining food into particles, play burp."""
        # Force scale to zero and fire a big final explosion of whatever's left
        self._food_scale = 0.0
        if self._food_pixbuf is not None:
            remaining = max(5, int(25 * max(0.0, self._food_scale)))
            self._spawn_food_particles(count=remaining + 15)  # always a satisfying final pop

        # Accumulate fat points for this meal
        fat_pts = FOOD_FAT_POINTS.get(getattr(self, "_current_food_path", ""), 5)
        self._fat_points += fat_pts
        # Recompute visual fat scale: maps 0..threshold to 1.0..1.8
        ratio = min(1.0, self._fat_points / FAT_EXPLODE_THRESHOLD)
        self._fat_scale = 1.0 + 0.8 * ratio

        # Hide the food window now — particles carry the visual from here
        self._food_canvas_size = FOOD_DISPLAY_SIZE
        self.food_win.resize(FOOD_DISPLAY_SIZE, FOOD_DISPLAY_SIZE)
        self.food_win.hide()

        self._eat_phase = "burp"
        self._eat_tick  = 0
        self._play_sfx_blocking(BURP_SFX, self._on_burp_done)
        return False  # GLib.idle_add must return False

    def _on_burp_done(self):
        """Called when burp finishes; check if King has eaten enough to explode."""
        if self._shitting_enabled:
            self._defecation_due_at = time.monotonic() + random.uniform(10.0, 30.0)
            self._defecation_pending = True
        if self._fat_points >= FAT_EXPLODE_THRESHOLD and not self._explode_armed:
            self._explode_armed = True
            self._start_explode_sequence()
        return False

    def _clear_defecation_state(self):
        """Cancel pending or active defecation without removing existing stains."""
        if self._defecating:
            self.anim = self._defecation_saved_anim
            self.vx = self._defecation_saved_vx
            self.vy = self._defecation_saved_vy
            self.facing = self._defecation_saved_facing
            self.angle = 0.0
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
        self._defecation_pending = False
        self._defecation_due_at = None
        self._defecating = False
        self._defecation_tick = 0

    def _start_defecation(self):
        """Begin the King's short, dramatic desktop defecation animation."""
        if not self._shitting_enabled:
            self._defecation_pending = False
            self._defecation_due_at = None
            return False
        if not os.path.isfile(SHIT_PNG):
            print(f"Cannot spawn desktop mess; missing image: {SHIT_PNG}",
                  file=sys.stderr)
            self._defecation_pending = False
            self._defecation_due_at = None
            return False
        if self._rect_overlaps_recycle_bin(
                self.x, self.y, BASE_W, BASE_H):
            self._defecation_pending = True
            self._defecation_due_at = time.monotonic() + 2.0
            return False

        self._defecating = True
        self._defecation_pending = False
        self._defecation_due_at = None
        self._defecation_tick = 0
        self._defecation_saved_anim = self.anim
        self._defecation_saved_vx = self.vx
        self._defecation_saved_vy = self.vy
        self._defecation_saved_facing = self.facing
        self._stop_voice()
        return True

    def _tick_defecation(self):
        """Play three dramatic OAHs, then leave a small desktop stain."""
        t = self._defecation_tick
        self._defecation_tick += 1
        if t in (0, self._DEFECATION_OAH_INTERVAL,
                 self._DEFECATION_OAH_INTERVAL * 2):
            self._play_sfx_nonblocking(GOODBYE_CLIP)

        squat = 0.5 + 0.5 * math.sin(t * 0.35)
        self.squish_x = (1.0 + 0.16 * squat) * self._fat_scale
        self.squish_y = (1.0 - 0.28 * squat) * self._fat_scale
        self.angle = self.facing * (7 + 5 * math.sin(t * 0.22))
        if t >= self._DEFECATION_TICKS:
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self.angle = 0.0
            self._spawn_poop_stain()
            self._play_sfx_nonblocking(SHIT_SFX)
            self._defecating = False
            self.anim = self._defecation_saved_anim
            self.vx = self._defecation_saved_vx
            self.vy = self._defecation_saved_vy
            self.facing = self._defecation_saved_facing

    def _spawn_poop_stain(self):
        """Create a fat-scaled transparent stain beneath the King."""
        size = int(round(self._POOP_SIZE * min(self._fat_scale, 1.8)))
        source = GdkPixbuf.Pixbuf.new_from_file(SHIT_PNG)
        pixbuf = source.scale_simple(
            size, size, GdkPixbuf.InterpType.BILINEAR)
        pixels = bytearray(pixbuf.get_pixels())
        alpha_map = self._build_alpha_map(pixbuf)
        stain = {
            "size": size,
            "pixels": pixels,
            "alpha": alpha_map,
            "pixbuf": pixbuf,
            "remaining": sum(1 for alpha in alpha_map
                             if alpha > self._SPONGE_ALPHA_THR),
            "x": max(0, min(self.desk_w - size,
                            int(self.x + (BASE_W * self._fat_scale
                                         - size) / 2))),
            "y": max(0, min(self.desk_h - size,
                            int(self.y + BASE_H * self._fat_scale
                                - size / 2))),
        }
        if self._alpha_map_overlaps_recycle_bin(
                stain["x"], stain["y"], size, size, alpha_map):
            return
        win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        win.set_decorated(False)
        win.set_app_paintable(True)
        win.set_keep_below(True)
        win.set_skip_taskbar_hint(True)
        win.set_skip_pager_hint(True)
        win.set_accept_focus(False)
        visual = win.get_screen().get_rgba_visual()
        if visual:
            win.set_visual(visual)
        stain["win"] = win
        win.connect("draw", self._draw_poop_stain, stain)
        win.connect("realize", self._make_fist_click_through)
        win.resize(size, size)
        win.move(stain["x"], stain["y"])
        win.show_all()
        gdk_win = win.get_window()
        king_window = self.win.get_window()
        self._poop_stains.append(stain)
        if gdk_win and king_window:
            gdk_win.restack(king_window, False)

    def _draw_poop_stain(self, widget, cr, stain):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)
        Gdk.cairo_set_source_pixbuf(cr, stain["pixbuf"], 0, 0)
        cr.paint()
        return False

    # ── Explode sequence ─────────────────────────────────────────────────────
    # Tick-based phases — NO GLib timers inside the sequence itself, everything
    # is driven purely by _explode_tick so nothing can race or double-fire.
    #
    # _EXPL_OAH_TICK   = 0    → play OAH immediately on tick 0
    # _EXPL_SWELL_END  = 36   → OAH ends at ~600ms (36 ticks); swelling starts
    # _EXPL_BOOM_TICK  = 234  → 36 + 198 ticks (3300ms) → explode.mp3 + vanish
    # hidden phase     = 300 ticks (5 s) counted by _explode_hide_t
    # walk-in / recovery driven by position / _explode_recover_t

    _EXPL_SWELL_END = 36    # ticks of OAH before swelling jiggle starts
    _EXPL_BOOM_TICK = 234   # tick at which King vanishes + explode.mp3 plays

    def _start_explode_sequence(self):
        """King has hit the fat threshold — begin the explode sequence."""
        # Guard: stale GLib timeout may call this after state was already reset
        if not self._explode_armed or self._exploding:
            return False
        self._exploding        = True
        self._explode_tick     = 0
        self._explode_hidden   = False
        self._explode_walk_in  = False
        self._explode_recovery = False
        self._shop_oiled = False
        if self._shop_rope is not None:
            self._remove_shop_item(self._shop_rope)
        self._clear_defecation_state()
        # Interrupt any other active state
        self._eating         = False
        self._hit_active     = False
        self._hit_recovering = False
        self._tickle_active  = False
        self._tickle_recovery = False
        return False

    def _tick_explode(self):
        """Called from _tick when self._exploding is True."""
        t = self._explode_tick
        self._explode_tick += 1

        # ── Tick 0: play OAH ─────────────────────────────────────────────────
        if t == 0:
            self._play_sfx_nonblocking(GOODBYE_CLIP)

        # ── Ticks 0-35: hold current fat pose while OAH plays ────────────────
        if t < self._EXPL_SWELL_END:
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self.angle    = 0.0

        # ── Ticks 36-233: goofy swelling jiggle ─────────────────────────────
        elif t < self._EXPL_BOOM_TICK:
            swell_t = t - self._EXPL_SWELL_END
            swell_dur = self._EXPL_BOOM_TICK - self._EXPL_SWELL_END  # 198
            swell = self._fat_scale + 0.6 * (swell_t / swell_dur)
            self.squish_x = swell + 0.35 * math.sin(swell_t * 1.1)
            self.squish_y = swell - 0.35 * math.sin(swell_t * 1.1)
            self.angle    = 25 * math.sin(swell_t * 0.9)
            self.x += 8 * math.sin(swell_t * 2.7)
            self.y += 6 * math.sin(swell_t * 2.1)
            self.x = max(0.0, min(float(self.desk_w - BASE_W * self.squish_x), self.x))
            self.y = max(0.0, min(float(self.desk_h - BASE_H * self.squish_y), self.y))

        # ── Tick 234: BOOM — play explode.mp3, spawn particles, vanish ───────
        elif t == self._EXPL_BOOM_TICK:
            self._play_sfx_nonblocking(EXPLODE_SFX)
            self._spawn_king_explosion_particles()
            self._spawn_blood_explosion()
            self._die_alpha      = 0.0
            self.squish_x        = 0.01
            self.squish_y        = 0.01
            self.angle           = 0.0
            self._explode_hidden = True
            self._explode_hide_t = 0
            # Reset fat state right here so nothing downstream can re-trigger
            self._fat_points    = 0
            self._fat_scale     = 1.0
            self._explode_armed = False

        # ── Hidden phase: invisible for 5 seconds ────────────────────────────
        elif self._explode_hidden:
            self._explode_hide_t += 1
            if self._explode_hide_t >= self._EXPLODE_HIDE_TICKS:
                self._explode_hidden    = False
                self._explode_walk_in   = True
                self._explode_walk_tick = 0
                self._shop_ash = None
                self._explode_walk_side = random.choice([-1, 1])
                if self._explode_walk_side == 1:
                    self.x      = float(-BASE_W - 20)
                    self.facing = 1
                else:
                    self.x      = float(self.desk_w + 20)
                    self.facing = -1
                self.y          = float(self.desk_h - BASE_H - 10)
                self._die_alpha = 1.0
                self.squish_x   = 1.0
                self.squish_y   = 1.0
                self.angle      = 0.0

        # ── Walk-in phase ─────────────────────────────────────────────────────
        elif self._explode_walk_in:
            self._explode_walk_tick += 1
            wt = self._explode_walk_tick
            WALK_SPEED = 4
            if self._explode_walk_side == 1:
                self.x += WALK_SPEED
                done = (self.x >= 80)
            else:
                self.x -= WALK_SPEED
                done = (self.x <= self.desk_w - BASE_W - 80)
            self.squish_x   = 1.0 + 0.06 * math.sin(wt * 0.35)
            self.squish_y   = 1.0 - 0.06 * math.sin(wt * 0.35)
            self.angle      = 8 * math.sin(wt * 0.45)
            self._die_alpha = 1.0
            if done:
                self._explode_walk_in   = False
                self._explode_recovery  = True
                self._explode_recover_t = 0
                self.squish_x = 1.0
                self.squish_y = 1.0
                self.angle    = 0.0
                self._play_sfx_nonblocking(PIECE_SFX)

        # ── Recovery: hit-recovery animation, yelling piece-of-shit ──────────
        elif self._explode_recovery:
            t2 = self._explode_recover_t
            self._explode_recover_t += 1
            p = t2 / self._HIT_RECOVER_TICKS
            if p < 0.25:
                lp = p / 0.25
                self.angle    = 18 * math.sin(lp * math.pi * 5) * (1.0 - lp)
                self.squish_x = 1.0 + 0.30 * math.sin(lp * math.pi * 6)
                self.squish_y = 1.0 - 0.20 * math.sin(lp * math.pi * 6)
            elif p < 0.65:
                lp = (p - 0.25) / 0.40
                scale = 1.0 + 0.35 * math.sin(lp * math.pi)
                self.squish_x = scale + 0.12 * math.sin(lp * math.pi * 7)
                self.squish_y = scale - 0.08 * math.sin(lp * math.pi * 7)
                self.angle    = 20 * math.sin(lp * math.pi * 4)
            else:
                lp = (p - 0.65) / 0.35
                damp = (1.0 - lp) ** 2
                self.angle    = 15 * math.sin(lp * math.pi * 3) * damp
                self.squish_x = 1.0 + 0.10 * math.cos(lp * math.pi * 4) * damp
                self.squish_y = 1.0 - 0.10 * math.cos(lp * math.pi * 4) * damp
            if t2 >= self._HIT_RECOVER_TICKS:
                self.squish_x          = 1.0
                self.squish_y          = 1.0
                self.angle             = 0.0
                self._die_alpha        = 1.0
                self._exploding        = False
                self._explode_recovery = False
                self._clear_defecation_state()
                self.anim = self._saved_anim
                self.vx   = self._saved_vx
                self.vy   = self._saved_vy
                self._pick_new_behaviour()

    def _spawn_king_explosion_particles(self):
        """Spawn a huge burst of particles centred on the King for the explosion."""
        centre_x = self.x + BASE_W / 2
        centre_y = self.y + BASE_H / 2
        # Use the King's sprite colours — orange/yellow/brown palette
        colours = [
            (1.0, 0.55, 0.0),  # orange
            (1.0, 0.85, 0.1),  # yellow
            (0.8, 0.3,  0.0),  # dark orange
            (0.9, 0.9,  0.9),  # white flash
            (1.0, 0.1,  0.1),  # red
        ]
        for _ in range(120):
            r, g, b = random.choice(colours)
            angle   = random.uniform(-math.pi, math.pi)
            speed   = random.uniform(5, 30)
            vx      = math.cos(angle) * speed
            vy      = math.sin(angle) * speed - random.uniform(3, 12)
            size    = random.uniform(8, 28)
            max_age = random.randint(40, 90)
            rot     = random.uniform(0, 360)
            rot_v   = random.uniform(-18, 18)
            self._food_particles.append(
                [centre_x, centre_y, vx, vy, size, r, g, b, 1.0, 0, max_age, rot, rot_v]
            )

    def _spawn_blood_explosion(self):
        """Spawn blood drops flying outward from the King's centre.

        Each drop is a dark-red teardrop that obeys gravity, lands on the
        screen floor (or any y >= desk_h - 2), and converts into a splatter
        mark that persists for 10 seconds before fading away.
        """
        centre_x = self.x + BASE_W / 2
        centre_y = self.y + BASE_H / 2

        for _ in range(90):
            angle = random.uniform(-math.pi, math.pi)
            speed = random.uniform(4, 26)
            vx    = math.cos(angle) * speed
            # Strong upward bias so drops arc nicely before falling
            vy    = math.sin(angle) * speed - random.uniform(6, 18)
            size  = random.uniform(7, 22)
            rot   = random.uniform(0, 360)
            rot_v = random.uniform(-14, 14)
            # [x, y, vx, vy, size, a, rot, rot_v]
            self._blood_drops.append(
                [centre_x, centre_y, vx, vy, size, 1.0, rot, rot_v]
            )

    # ── Combo score window ────────────────────────────────────────────────────
    def _build_score_window(self):
        """Top-left transparent overlay that shows the airborne combo counter."""
        self._score_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self._score_win.set_decorated(False)
        self._score_win.set_app_paintable(True)
        self._score_win.set_keep_above(True)
        self._score_win.set_skip_taskbar_hint(True)
        self._score_win.set_skip_pager_hint(True)
        self._score_win.set_accept_focus(False)

        screen = self._score_win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self._score_win.set_visual(visual)

        self._score_win.connect("draw", self._draw_score_window)

        # Fixed size — big enough for 3-digit scores + label
        self._SCORE_W = 220
        self._SCORE_H = 110
        self._score_win.resize(self._SCORE_W, self._SCORE_H)
        self._score_win.move(30, 30)   # top-left with a bit of breathing room

        # Make click-through so it never interferes with the fist
        self._score_win.connect("realize", self._make_score_click_through)
        # Hidden by default

    def _make_score_click_through(self, widget):
        self._set_window_click_through(widget, True)

    def _draw_score_window(self, widget, cr):
        w = self._SCORE_W
        h = self._SCORE_H

        # Clear
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)

        # Determine what to display
        if self._combo_visible and self._combo_score > 0:
            # Live counter — pulsing gold border
            score_text  = str(self._combo_score)
            label_text  = "COMBO HIT!"
            pulse       = 0.5 + 0.5 * math.sin(self.tick * 0.35)
            bg_alpha    = 0.82
            border_r, border_g, border_b = 1.0, 0.85 - 0.15 * pulse, 0.0
            text_r, text_g, text_b       = 1.0, 1.0, 0.1 + 0.3 * pulse
        elif self._combo_locked is not None and not self._combo_visible:
            # Locked score after landing — dimmer, static
            score_text  = str(self._combo_locked)
            label_text  = "FINAL COMBO"
            pulse       = 0.0
            bg_alpha    = 0.65
            border_r, border_g, border_b = 0.7, 0.7, 0.7
            text_r, text_g, text_b       = 0.9, 0.9, 0.9
        else:
            return   # nothing to draw

        r = 14  # corner radius for rounded rect

        # Background — dark translucent panel
        cr.set_source_rgba(0.05, 0.05, 0.05, bg_alpha)
        cr.arc(r,     r,     r, math.pi,       3 * math.pi / 2)
        cr.arc(w - r, r,     r, 3 * math.pi / 2, 0)
        cr.arc(w - r, h - r, r, 0,              math.pi / 2)
        cr.arc(r,     h - r, r, math.pi / 2,   math.pi)
        cr.close_path()
        cr.fill()

        # Border
        cr.set_source_rgba(border_r, border_g, border_b, 0.95)
        cr.set_line_width(3)
        cr.arc(r,     r,     r, math.pi,       3 * math.pi / 2)
        cr.arc(w - r, r,     r, 3 * math.pi / 2, 0)
        cr.arc(w - r, h - r, r, 0,              math.pi / 2)
        cr.arc(r,     h - r, r, math.pi / 2,   math.pi)
        cr.close_path()
        cr.stroke()

        # Label (small, top)
        cr.select_font_face("Sans", 0, 1)
        cr.set_font_size(15)
        cr.set_source_rgba(border_r, border_g, border_b, 0.95)
        ext = cr.text_extents(label_text)
        cr.move_to((w - ext.width) / 2 - ext.x_bearing, 28)
        cr.show_text(label_text)

        # Score number (big, centred)
        cr.set_font_size(58)
        cr.set_source_rgba(text_r, text_g, text_b, 1.0)
        ext = cr.text_extents(score_text)
        cr.move_to((w - ext.width) / 2 - ext.x_bearing,
                   28 + 8 + ext.height)
        cr.show_text(score_text)

        return False

    def _show_score(self):
        if not self._score_win.get_visible():
            self._score_win.show_all()
        self._score_win.queue_draw()

    def _hide_score(self):
        self._score_win.hide()

    # ── Hit Mode ──────────────────────────────────────────────────────────────
    def _build_hit_mode_button(self):
        """Create a red 'Hit Mode' button on the opposite side from the Dinner Machine."""
        self.hit_btn_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self.hit_btn_win.set_decorated(False)
        self.hit_btn_win.set_app_paintable(True)
        self.hit_btn_win.set_keep_above(True)
        self.hit_btn_win.set_skip_taskbar_hint(True)
        self.hit_btn_win.set_skip_pager_hint(True)
        self.hit_btn_win.set_accept_focus(False)

        screen = self.hit_btn_win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.hit_btn_win.set_visual(visual)

        self.hit_btn_win.connect("draw", self._draw_hit_button)
        self.hit_btn_win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK |
                                     Gdk.EventMask.ENTER_NOTIFY_MASK |
                                     Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.hit_btn_win.connect("button-press-event", self._on_hit_button_click)
        self.hit_btn_win.connect("enter-notify-event", self._on_hit_button_enter)
        self.hit_btn_win.connect("leave-notify-event", self._on_hit_button_leave)

        self._hit_btn_hover = False
        self._HIT_BTN_W = 130
        self._HIT_BTN_H = 50

        # Place on the LEFT side bottom (opposite the dinner machine which is bottom-right)
        btn_x = 40
        btn_y = self.desk_h - self._HIT_BTN_H - 60
        self.hit_btn_win.resize(self._HIT_BTN_W, self._HIT_BTN_H)
        self.hit_btn_win.move(btn_x, btn_y)
        self.hit_btn_win.show_all()

    def _draw_hit_button(self, widget, cr):
        w = self._HIT_BTN_W
        h = self._HIT_BTN_H
        r = 10  # corner radius

        # Clear
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)

        # Rounded rect fill
        if self._hit_mode:
            # Active: dark red / pulsing
            pulse = 0.5 + 0.5 * math.sin(self.tick * 0.18)
            cr.set_source_rgba(0.7 + 0.2 * pulse, 0.0, 0.0, 0.95)
        elif self._hit_btn_hover:
            cr.set_source_rgba(0.9, 0.1, 0.1, 0.95)
        else:
            cr.set_source_rgba(0.75, 0.05, 0.05, 0.90)

        cr.arc(r, r, r, math.pi, 3 * math.pi / 2)
        cr.arc(w - r, r, r, 3 * math.pi / 2, 0)
        cr.arc(w - r, h - r, r, 0, math.pi / 2)
        cr.arc(r, h - r, r, math.pi / 2, math.pi)
        cr.close_path()
        cr.fill()

        # Border
        cr.set_source_rgba(1.0, 0.3, 0.3, 1.0)
        cr.set_line_width(2)
        cr.arc(r, r, r, math.pi, 3 * math.pi / 2)
        cr.arc(w - r, r, r, 3 * math.pi / 2, 0)
        cr.arc(w - r, h - r, r, 0, math.pi / 2)
        cr.arc(r, h - r, r, math.pi / 2, math.pi)
        cr.close_path()
        cr.stroke()

        # Text
        cr.set_source_rgba(1.0, 1.0, 1.0, 1.0)
        cr.select_font_face("Sans", 0, 1)  # bold
        cr.set_font_size(14)
        label = "HIT MODE" if not self._hit_mode else "STOP HIT"
        extents = cr.text_extents(label)
        tx = (w - extents.width) / 2 - extents.x_bearing
        ty = (h - extents.height) / 2 - extents.y_bearing
        cr.move_to(tx, ty)
        cr.show_text(label)
        return False

    def _on_hit_button_enter(self, widget, event):
        self._hit_btn_hover = True
        self.hit_btn_win.queue_draw()

    def _on_hit_button_leave(self, widget, event):
        self._hit_btn_hover = False
        self.hit_btn_win.queue_draw()

    def _on_hit_button_click(self, widget, event):
        if event.button != 1:
            return
        self._toggle_hit_mode()

    def _build_sponge_mode_button(self):
        self.sponge_btn_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self.sponge_btn_win.set_decorated(False)
        self.sponge_btn_win.set_app_paintable(True)
        self.sponge_btn_win.set_keep_above(True)
        self.sponge_btn_win.set_skip_taskbar_hint(True)
        self.sponge_btn_win.set_skip_pager_hint(True)
        self.sponge_btn_win.set_accept_focus(False)
        visual = self.sponge_btn_win.get_screen().get_rgba_visual()
        if visual:
            self.sponge_btn_win.set_visual(visual)
        self.sponge_btn_win.connect("draw", self._draw_sponge_button)
        self.sponge_btn_win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK |
                                       Gdk.EventMask.ENTER_NOTIFY_MASK |
                                       Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.sponge_btn_win.connect("button-press-event",
                                    self._on_sponge_button_click)
        self.sponge_btn_win.connect("enter-notify-event",
                                    self._on_sponge_button_enter)
        self.sponge_btn_win.connect("leave-notify-event",
                                    self._on_sponge_button_leave)
        self._sponge_btn_hover = False
        self.sponge_btn_win.resize(self._HIT_BTN_W, self._HIT_BTN_H)
        hit_btn_y = self.desk_h - self._HIT_BTN_H - 60
        self.sponge_btn_win.move(40, hit_btn_y - self._HIT_BTN_H - 10)
        self.sponge_btn_win.show_all()

    def _draw_sponge_button(self, widget, cr):
        w, h, radius = self._HIT_BTN_W, self._HIT_BTN_H, 10
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)

        if self._sponge_mode:
            pulse = 0.5 + 0.5 * math.sin(self.tick * 0.18)
            cr.set_source_rgba(0.18, 0.48 + 0.24 * pulse, 0.12, 0.96)
        elif self._sponge_btn_hover:
            cr.set_source_rgba(0.38, 0.72, 0.24, 0.96)
        else:
            cr.set_source_rgba(0.22, 0.56, 0.14, 0.92)
        cr.arc(radius, radius, radius, math.pi, 3 * math.pi / 2)
        cr.arc(w - radius, radius, radius, 3 * math.pi / 2, 0)
        cr.arc(w - radius, h - radius, radius, 0, math.pi / 2)
        cr.arc(radius, h - radius, radius, math.pi / 2, math.pi)
        cr.close_path()
        cr.fill()

        cr.set_source_rgba(0.75, 1.0, 0.55, 1.0)
        cr.set_line_width(2)
        cr.arc(radius, radius, radius, math.pi, 3 * math.pi / 2)
        cr.arc(w - radius, radius, radius, 3 * math.pi / 2, 0)
        cr.arc(w - radius, h - radius, radius, 0, math.pi / 2)
        cr.arc(radius, h - radius, radius, math.pi / 2, math.pi)
        cr.close_path()
        cr.stroke()

        cr.set_source_rgba(1, 1, 1, 1)
        cr.select_font_face("Sans", 0, 1)
        cr.set_font_size(14)
        label = "STOP SPONGE" if self._sponge_mode else "SPONGE MODE"
        extents = cr.text_extents(label)
        cr.move_to((w - extents.width) / 2 - extents.x_bearing,
                   (h - extents.height) / 2 - extents.y_bearing)
        cr.show_text(label)
        return False

    def _on_sponge_button_enter(self, widget, event):
        self._sponge_btn_hover = True
        self.sponge_btn_win.queue_draw()

    def _on_sponge_button_leave(self, widget, event):
        self._sponge_btn_hover = False
        self.sponge_btn_win.queue_draw()

    def _on_sponge_button_click(self, widget, event):
        if event.button == 1:
            self._toggle_sponge_mode()

    # ── Morshu's Shop ─────────────────────────────────────────────────────────
    _SHOP_ITEM_SIZE = 68
    _SHOP_HEAD_PIVOT = 0.23
    _SHOP_ROPE_MIN_LENGTH = 360.0
    _SHOP_ROPE_OAH_SPEED_THRESHOLD = 2.0
    _SHOP_ROPE_FAST_OAH_INTERVAL = 30
    _SHOP_ROPE_SLOW_OAH_INTERVAL = 180
    _SHOP_FIRE_TICKS = 150
    _SHOP_FIRE_OAH_INTERVAL = 22
    _SHOP_OIL_SCRUB_TICKS = 24
    _FOOD_BIN_ANGRY_TICKS = 54

    def _build_morshu_shop_button(self):
        self.shop_btn_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self.shop_btn_win.set_decorated(False)
        self.shop_btn_win.set_app_paintable(True)
        self.shop_btn_win.set_keep_above(True)
        self.shop_btn_win.set_skip_taskbar_hint(True)
        self.shop_btn_win.set_skip_pager_hint(True)
        self.shop_btn_win.set_accept_focus(False)
        visual = self.shop_btn_win.get_screen().get_rgba_visual()
        if visual:
            self.shop_btn_win.set_visual(visual)
        self.shop_btn_win.connect("draw", self._draw_morshu_shop_button)
        self.shop_btn_win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK |
                                     Gdk.EventMask.ENTER_NOTIFY_MASK |
                                     Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.shop_btn_win.connect("button-press-event",
                                  self._on_morshu_shop_click)
        self.shop_btn_win.connect("enter-notify-event",
                                  self._on_morshu_shop_enter)
        self.shop_btn_win.connect("leave-notify-event",
                                  self._on_morshu_shop_leave)
        self.shop_btn_win.resize(self._HIT_BTN_W, self._HIT_BTN_H)
        self.shop_btn_win.move(
            40, self.desk_h - 3 * self._HIT_BTN_H - 80)
        self.shop_btn_win.show_all()

    def _draw_morshu_shop_button(self, widget, cr):
        w, h, radius = self._HIT_BTN_W, self._HIT_BTN_H, 10
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)
        if self._shop_btn_hover:
            cr.set_source_rgba(0.15, 0.53, 0.95, 0.98)
        else:
            cr.set_source_rgba(0.06, 0.34, 0.78, 0.95)
        cr.arc(radius, radius, radius, math.pi, 3 * math.pi / 2)
        cr.arc(w - radius, radius, radius, 3 * math.pi / 2, 0)
        cr.arc(w - radius, h - radius, radius, 0, math.pi / 2)
        cr.arc(radius, h - radius, radius, math.pi / 2, math.pi)
        cr.close_path()
        cr.fill()
        cr.set_source_rgba(0.55, 0.78, 1.0, 1.0)
        cr.set_line_width(2)
        cr.arc(radius, radius, radius, math.pi, 3 * math.pi / 2)
        cr.arc(w - radius, radius, radius, 3 * math.pi / 2, 0)
        cr.arc(w - radius, h - radius, radius, 0, math.pi / 2)
        cr.arc(radius, h - radius, radius, math.pi / 2, math.pi)
        cr.close_path()
        cr.stroke()
        cr.set_source_rgba(1, 1, 1, 1)
        cr.select_font_face("Sans", 0, 1)
        cr.set_font_size(12)
        label = "MORSHU'S SHOP"
        extents = cr.text_extents(label)
        cr.move_to((w - extents.width) / 2 - extents.x_bearing,
                   (h - extents.height) / 2 - extents.y_bearing)
        cr.show_text(label)
        return False

    def _on_morshu_shop_enter(self, widget, event):
        self._shop_btn_hover = True
        self.shop_btn_win.queue_draw()

    def _on_morshu_shop_leave(self, widget, event):
        self._shop_btn_hover = False
        self.shop_btn_win.queue_draw()

    def _on_morshu_shop_click(self, widget, event):
        if event.button != 1:
            return
        kind = random.choice(("lamp_oil", "rope", "bomb"))
        sound = {
            "lamp_oil": SHOP_LAMP_OIL_SFX,
            "rope": SHOP_ROPE_SFX,
            "bomb": SHOP_BOMBS_SFX,
        }[kind]
        item_size = self._SHOP_ITEM_SIZE
        shop_x, shop_y = self.shop_btn_win.get_position()
        spawn_x = float(shop_x + self._HIT_BTN_W / 2)
        spawn_y = float(max(item_size / 2, shop_y - item_size / 2 - 8))
        item = {
            "kind": kind,
            "x": spawn_x,
            "y": spawn_y,
            "prev_x": spawn_x,
            "prev_y": spawn_y,
            "vx": 0.0,
            "vy": 0.0,
            "state": "ground",
            "fuse": False,
            "fuse_ticks": 0,
            "last_x": float(event.x_root),
            "last_y": float(event.y_root),
            "mouse_down": False,
            "pickup_pressed": False,
            "moved_pressed": False,
            "king_tied": False,
            "anchor": None,
            "rope_length": 0.0,
            "rope_vx": 0.0,
            "rope_vy": 0.0,
        }
        self._build_shop_item_window(item)
        self._shop_items.append(item)
        item["window"].show_all()
        self._move_shop_item_window(item)
        self._raise_shop_item_window(item)
        self._play_sfx_nonblocking(sound)

    def _build_shop_item_window(self, item):
        win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        win.set_decorated(False)
        win.set_app_paintable(True)
        win.set_keep_above(True)
        win.set_type_hint(Gdk.WindowTypeHint.DOCK)
        win.set_skip_taskbar_hint(True)
        win.set_skip_pager_hint(True)
        win.set_accept_focus(False)
        visual = win.get_screen().get_rgba_visual()
        if visual:
            win.set_visual(visual)
        win.connect("draw", self._draw_shop_item, item)
        win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK |
                       Gdk.EventMask.BUTTON_RELEASE_MASK |
                       Gdk.EventMask.POINTER_MOTION_MASK)
        win.connect("button-press-event", self._on_shop_item_press, item)
        win.connect("button-release-event", self._on_shop_item_release, item)
        win.connect("motion-notify-event", self._on_shop_item_motion, item)
        win.resize(self._SHOP_ITEM_SIZE, self._SHOP_ITEM_SIZE)
        item["window"] = win
        self._move_shop_item_window(item)

    def _move_shop_item_window(self, item):
        size = self._SHOP_ITEM_SIZE
        window = item["window"]
        window.move(int(item["x"] - size / 2),
                    int(item["y"] - size / 2))
        window.queue_draw()

    def _raise_shop_item_window(self, item):
        gdk_window = item["window"].get_window()
        if gdk_window is not None:
            gdk_window.raise_()

    def _draw_shop_item(self, widget, cr, item):
        size = self._SHOP_ITEM_SIZE
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)
        cr.save()
        cr.translate(size / 2, size / 2)
        cr.set_line_width(2)

        if item["kind"] == "lamp_oil":
            cr.set_source_rgba(0.34, 0.20, 0.07, 1)
            cr.rectangle(-9, -23, 18, 10)
            cr.fill()
            cr.set_source_rgba(0.55, 0.32, 0.10, 0.94)
            cr.move_to(-9, -14)
            cr.curve_to(-20, -6, -17, 16, -10, 21)
            cr.curve_to(-5, 26, 5, 26, 10, 21)
            cr.curve_to(17, 16, 20, -6, 9, -14)
            cr.close_path()
            cr.fill_preserve()
            cr.set_source_rgba(0.83, 0.59, 0.22, 1)
            cr.stroke()
            cr.set_source_rgba(0.98, 0.79, 0.36, 0.9)
            cr.rectangle(-6, -6, 12, 12)
            cr.fill()
            cr.set_source_rgba(0.96, 0.81, 0.55, 0.8)
            cr.set_line_width(2)
            cr.move_to(-8, -8)
            cr.line_to(-11, 9)
            cr.stroke()
            cr.set_source_rgba(0.30, 0.18, 0.08, 1)
            cr.rectangle(-11, -26, 22, 5)
            cr.fill()
        elif item["kind"] == "rope":
            cr.set_source_rgba(0.36, 0.18, 0.07, 1)
            cr.arc(0, 0, 22, 0, 2 * math.pi)
            cr.fill()
            cr.set_source_rgba(0.78, 0.55, 0.29, 1)
            cr.set_line_width(5)
            cr.arc(0, 0, 17, 0, 2 * math.pi)
            cr.stroke()
            cr.set_source_rgba(0.89, 0.70, 0.42, 1)
            cr.set_line_width(3)
            cr.arc(0, 0, 10, 0, 2 * math.pi)
            cr.stroke()
            cr.move_to(11, 13)
            cr.curve_to(19, 19, 18, 26, 25, 27)
            cr.stroke()
            cr.set_source_rgba(0.95, 0.77, 0.49, 1)
            cr.arc(0, 0, 17, 0.4, 1.0)
            cr.stroke()
        else:
            cr.set_source_rgba(0.14, 0.14, 0.16, 1)
            cr.arc(0, 3, 20, 0, 2 * math.pi)
            cr.fill_preserve()
            cr.set_source_rgba(0.48, 0.48, 0.51, 1)
            cr.stroke()
            cr.set_source_rgba(0.82, 0.12, 0.08, 1)
            cr.rectangle(-8, -21, 16, 8)
            cr.fill()
            fuse_length = (max(0.0, min(1.0, item["fuse_ticks"] / 180.0))
                           if item["fuse"] else 1.0)
            fuse_x = 8 * fuse_length
            fuse_y = -21 - 8 * fuse_length
            cr.set_source_rgba(0.78, 0.62, 0.29, 1)
            cr.set_line_width(3)
            cr.move_to(0, -21)
            cr.line_to(fuse_x, fuse_y)
            cr.stroke()
            if item["fuse"] and self.tick % 12 < 8:
                cr.set_source_rgba(1.0, 0.55, 0.06, 1)
                cr.arc(fuse_x, fuse_y, 5, 0, 2 * math.pi)
                cr.fill()
                cr.set_source_rgba(1.0, 0.9, 0.2, 1)
                cr.arc(fuse_x, fuse_y, 2, 0, 2 * math.pi)
                cr.fill()

        cr.restore()
        return False

    def _on_shop_item_press(self, widget, event, item):
        self._raise_shop_item_window(item)
        if event.button == 3:
            if item["kind"] == "bomb":
                item["fuse"] = True
                item["fuse_ticks"] = 180
                item["window"].queue_draw()
            elif item["kind"] == "rope" and item["king_tied"]:
                self._anchor_shop_rope(item, event.x_root, event.y_root)
            return True

        if event.button != 1:
            return True
        if item["state"] == "held" and item["kind"] == "rope":
            if (self._shop_rope is None
                    and self._cursor_on_sprite(int(event.x_root),
                                               int(event.y_root))):
                item["king_tied"] = True
                item["state"] = "rope"
                item["anchor"] = None
                item["x"] = float(event.x_root)
                item["y"] = float(event.y_root)
                head_x, head_y = self._shop_rope_head_position()
                item["rope_length"] = max(
                    self._SHOP_ROPE_MIN_LENGTH,
                    math.hypot(head_x - item["x"], head_y - item["y"]))
                item["rope_vx"] = self.vx
                item["rope_vy"] = self.vy
                self._shop_rope_oah_cooldown = 0
                self._shop_rope = item
                self._set_window_click_through(self.win, True)
                self._set_window_click_through(item["window"], True)
                self._release_shop_pointer_grab()
                self._move_shop_item_window(item)
            return True

        if (item["state"] == "ground"
                or (item["kind"] == "lamp_oil"
                    and item["state"] == "flight")):
            item["state"] = "held"
            item["mouse_down"] = True
            item["pickup_pressed"] = True
            item["moved_pressed"] = False
            item["x"] = float(event.x_root)
            item["y"] = float(event.y_root)
            item["prev_x"] = item["x"]
            item["prev_y"] = item["y"]
            item["last_x"] = float(event.x_root)
            item["last_y"] = float(event.y_root)
            item["vx"] = 0.0
            item["vy"] = 0.0
            self._move_shop_item_window(item)
        elif item["state"] == "held":
            item["mouse_down"] = True
            item["pickup_pressed"] = False
            item["moved_pressed"] = False
        return True

    def _on_shop_item_release(self, widget, event, item):
        if event.button != 1 or item["state"] != "held" or not item["mouse_down"]:
            return True
        item["mouse_down"] = False
        if item["pickup_pressed"] and not item["moved_pressed"]:
            item["pickup_pressed"] = False
            return True
        item["pickup_pressed"] = False
        item["moved_pressed"] = False
        if item["kind"] == "rope" and item["king_tied"]:
            return True
        if self._shop_item_overlaps_recycle_bin(item):
            self._remove_shop_item(item)
            return True
        speed = math.hypot(item["vx"], item["vy"])
        if item["kind"] == "bomb" and item["fuse"]:
            item["state"] = "flight"
        elif item["kind"] == "lamp_oil" and speed >= 4:
            item["state"] = "flight"
        else:
            item["state"] = "ground"
            item["vx"] = 0.0
            item["vy"] = 0.0
        self._move_shop_item_window(item)
        return True

    def _on_shop_item_motion(self, widget, event, item):
        if (item["state"] == "held"
                or (item["kind"] == "rope" and item["king_tied"]
                    and item["anchor"] is None)):
            x, y = float(event.x_root), float(event.y_root)
            dx, dy = x - item["last_x"], y - item["last_y"]
            if item["mouse_down"] and math.hypot(dx, dy) > 4:
                item["moved_pressed"] = True
            item["prev_x"], item["prev_y"] = item["x"], item["y"]
            item["vx"] = item["vx"] * 0.45 + dx * 0.55
            item["vy"] = item["vy"] * 0.45 + dy * 0.55
            item["x"], item["y"] = x, y
            item["last_x"], item["last_y"] = x, y
            self._move_shop_item_window(item)
        return True

    def _anchor_shop_rope(self, item, x, y):
        if item["anchor"] is not None:
            return False
        anchor = (float(x), float(y))
        item["anchor"] = anchor
        item["x"], item["y"] = anchor
        item["last_x"], item["last_y"] = anchor
        self._move_shop_item_window(item)
        self._set_window_click_through(item["window"], True)
        self._release_shop_pointer_grab()
        self._clear_hit_combo()
        return True

    def _tick_shop_items(self):
        if not self._shop_items and not self._shop_blasts:
            return
        if any(item["state"] == "held" or (
                item["kind"] == "rope" and item["king_tied"]
                and item["anchor"] is None)
                for item in self._shop_items):
            disp = Gdk.Display.get_default()
            pointer = disp.get_default_seat().get_pointer()
            _, pointer_x, pointer_y = pointer.get_position()
        else:
            pointer_x = pointer_y = 0

        for item in list(self._shop_items):
            if item["state"] == "held" or (
                    item["kind"] == "rope" and item["king_tied"]
                    and item["anchor"] is None):
                x, y = float(pointer_x), float(pointer_y)
                dx, dy = x - item["last_x"], y - item["last_y"]
                if item["mouse_down"] and math.hypot(dx, dy) > 4:
                    item["moved_pressed"] = True
                if dx or dy:
                    item["vx"] = item["vx"] * 0.45 + dx * 0.55
                    item["vy"] = item["vy"] * 0.45 + dy * 0.55
                else:
                    item["vx"] *= 0.65
                    item["vy"] *= 0.65
                item["prev_x"], item["prev_y"] = item["x"], item["y"]
                item["x"], item["y"] = x, y
                item["last_x"], item["last_y"] = x, y
                self._move_shop_item_window(item)
            elif item["state"] == "flight":
                item["prev_x"], item["prev_y"] = item["x"], item["y"]
                item["vy"] += 0.42
                item["x"] += item["vx"]
                item["y"] += item["vy"]
                item["vx"] *= 0.985
                if item["y"] >= self.desk_h - self._SHOP_ITEM_SIZE / 2:
                    item["y"] = self.desk_h - self._SHOP_ITEM_SIZE / 2
                    item["vy"] = -abs(item["vy"]) * 0.48
                    item["vx"] *= 0.78
                    if (item["kind"] == "lamp_oil"
                            and abs(item["vy"]) < 1.0
                            and abs(item["vx"]) < 0.8):
                        item["state"] = "ground"
                        item["vx"] = item["vy"] = 0.0
                if item["x"] < 0 or item["x"] > self.desk_w:
                    item["vx"] *= -0.7
                    item["x"] = max(0, min(self.desk_w, item["x"]))
                self._move_shop_item_window(item)
                if self._shop_item_overlaps_recycle_bin(item):
                    self._remove_shop_item(item)
                    continue
                if item["kind"] == "lamp_oil" and self._shop_item_hits_king(item):
                    self._play_sfx_nonblocking(SHOP_GLASS_BREAK_SFX)
                    self._spawn_shop_glass_break_effect(item["x"], item["y"])
                    self._shop_oiled = True
                    self._shop_oil_scrub_ticks = 0
                    self._remove_shop_item(item)
                    continue

            if (item["state"] == "ground"
                    and self._shop_item_overlaps_recycle_bin(item)):
                self._remove_shop_item(item)
                continue

            if item["kind"] == "bomb" and item["fuse"]:
                item["fuse_ticks"] -= 1
                if (item["fuse_ticks"] <= 0
                        or (item["state"] == "flight"
                            and self._shop_item_hits_king(item))):
                    self._explode_shop_bomb(item)
                    continue
                item["window"].queue_draw()

        if self._shop_rope is not None or self._shop_ash is not None:
            self._particle_win.show_all()
            self._particle_win.queue_draw()

    def _shop_item_hits_king(self, item):
        if self._explode_hidden or self._shop_burning or self._dying:
            return False
        start_x, start_y = item["prev_x"], item["prev_y"]
        distance = math.hypot(item["x"] - start_x, item["y"] - start_y)
        steps = max(1, int(math.ceil(distance / 12)))
        return any(
            self._cursor_on_sprite(
                int(start_x + (item["x"] - start_x) * step / steps),
                int(start_y + (item["y"] - start_y) * step / steps))
            for step in range(steps + 1))

    def _explode_shop_bomb(self, item):
        x, y = item["x"], item["y"]
        self._spawn_shop_bomb_effect(x, y)
        self._play_sfx_nonblocking(EXPLODE_SFX)
        king_x = self.x + BASE_W / 2
        king_y = self.y + BASE_H / 2
        held_bomb_hits_king = (
            item["state"] == "held" and self._shop_item_hits_king(item))
        if (math.hypot(king_x - x, king_y - y) <= 125
                or held_bomb_hits_king):
            if self._shop_oiled:
                self._shop_burn_king()
            elif not self._exploding and not self._shop_burning and not self._dying:
                self._trigger_hit(item["vx"] * 1.5,
                                  min(-18.0, item["vy"] * 1.2),
                                  max(35.0, math.hypot(item["vx"], item["vy"]) * 1.5))
        self._remove_shop_item(item)

    def _spawn_shop_bomb_effect(self, x, y):
        self._shop_blasts.append([x, y, 0, 24])
        colors = ((1.0, 0.20, 0.02), (1.0, 0.52, 0.03),
                  (1.0, 0.82, 0.12), (0.42, 0.38, 0.34))
        for _ in range(38):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 14)
            r, g, b = random.choice(colors)
            size = random.uniform(5, 15)
            lifetime = random.randint(20, 42)
            self._food_particles.append([
                x, y, math.cos(angle) * speed, math.sin(angle) * speed,
                size, r, g, b, 1.0, 0, lifetime,
                random.uniform(0, 360), random.uniform(-12, 12)])

    def _spawn_shop_glass_break_effect(self, x, y):
        for _ in range(28):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 11)
            size = random.uniform(3, 8)
            self._food_particles.append([
                x, y, math.cos(angle) * speed, math.sin(angle) * speed - 2,
                size, random.uniform(0.65, 0.95), random.uniform(0.78, 1.0),
                random.uniform(0.85, 1.0), 1.0, 0,
                random.randint(18, 34), random.uniform(0, 360),
                random.uniform(-15, 15)])

    def _shop_burn_king(self):
        if self._shop_burning or self._exploding or self._dying:
            return
        self._shop_oiled = False
        self._shop_oil_scrub_ticks = 0
        if self._shop_rope is not None:
            self._remove_shop_item(self._shop_rope)
        self._shop_burning = True
        self._shop_fire_tick = 0
        self._shop_fire_oah_cooldown = 0
        self._shop_fire_vx = random.choice((-1, 1)) * random.uniform(7, 11)
        self._shop_fire_vy = random.choice((-1, 1)) * random.uniform(5, 9)
        self._stop_voice()
        self._start_shop_burn_audio()
        self._saved_anim = self.anim
        self._saved_vx = self.vx
        self._saved_vy = self.vy
        self._particle_win.show_all()
        self._particle_win.queue_draw()
        self._explode_armed = False
        self._exploding = False
        self._explode_hidden = False
        self._explode_walk_in = False
        self._explode_recovery = False
        self._fat_points = 0
        self._fat_scale = 1.0
        self._die_alpha = 1.0
        self.squish_x = self._fat_scale
        self.squish_y = self._fat_scale
        self.angle = 0.0
        self._hit_active = False
        self._hit_recovering = False
        self._eating = False
        self._food_placed = False
        self._food_dragging = False
        self._food_bin_angry = False
        self._food_pixbuf = None
        self._food_alpha_map = None
        self.food_win.hide()
        if self.dm_win.get_window():
            self.dm_win.get_window().set_cursor(None)
        self._tickle_active = False
        self._tickle_recovery = False
        self._clear_defecation_state()

    def _tick_shop_burning(self):
        self._shop_fire_tick += 1
        tick = self._shop_fire_tick
        self._shop_fire_oah_cooldown = max(
            0, self._shop_fire_oah_cooldown - 1)
        if self._shop_fire_oah_cooldown == 0:
            self._play_sfx_nonblocking(GOODBYE_CLIP)
            self._shop_fire_oah_cooldown = self._SHOP_FIRE_OAH_INTERVAL

        if tick % 18 == 0:
            self._shop_fire_vx = max(
                -14.0, min(14.0, self._shop_fire_vx
                           + random.uniform(-8, 8)))
            self._shop_fire_vy = max(
                -11.0, min(11.0, self._shop_fire_vy
                           + random.uniform(-7, 7)))
        self.x += self._shop_fire_vx
        self.y += self._shop_fire_vy + 3 * math.sin(tick * 0.55)
        if self.x <= 0 or self.x + BASE_W >= self.desk_w:
            self._shop_fire_vx *= -1
            self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))
        if self.y <= 0 or self.y + BASE_H >= self.desk_h:
            self._shop_fire_vy *= -1
            self.y = max(0.0, min(float(self.desk_h - BASE_H), self.y))
        self.facing = 1 if self._shop_fire_vx >= 0 else -1
        self.angle = 12 * math.sin(tick * 0.45) + 7 * math.sin(tick * 0.9)
        self.squish_x = 1.0 + 0.11 * math.sin(tick * 0.72)
        self.squish_y = 1.0 - 0.10 * math.sin(tick * 0.72)

        if tick % 3 == 0:
            cx = self.x + BASE_W / 2
            cy = self.y + BASE_H * 0.65
            for _ in range(5):
                px = cx + random.uniform(-BASE_W * 0.42, BASE_W * 0.42)
                py = cy + random.uniform(-BASE_H * 0.35, BASE_H * 0.35)
                r, g, b = random.choice(((1.0, 0.2, 0.01),
                                         (1.0, 0.52, 0.02),
                                         (1.0, 0.83, 0.08)))
                self._food_particles.append([
                    px, py, random.uniform(-2, 2), random.uniform(-7, -2),
                    random.uniform(5, 11), r, g, b, 1.0, 0,
                    random.randint(12, 24), random.uniform(0, 360),
                    random.uniform(-8, 8)])

        self._particle_win.queue_draw()
        if tick >= self._SHOP_FIRE_TICKS:
            self._stop_shop_burn_audio()
            ash_x = self.x + BASE_W / 2
            ash_y = min(float(self.desk_h - 5), self.y + BASE_H)
            self._shop_burning = False
            self._shop_ash = (ash_x, ash_y)
            self._exploding = True
            self._explode_tick = self._EXPL_BOOM_TICK + 1
            self._explode_hidden = True
            self._explode_hide_t = 0
            self._explode_walk_in = False
            self._explode_recovery = False
            self._die_alpha = 0.0
            self.squish_x = 0.01
            self.squish_y = 0.01
            self.angle = 0.0

    def _start_shop_burn_audio(self):
        self._stop_shop_burn_audio()
        if not os.path.isfile(SHOP_BURNING_SFX):
            print(f"Burning audio unavailable; missing file: {SHOP_BURNING_SFX}",
                  file=sys.stderr)
            return
        if AUDIO == "pygame":
            try:
                sound = pygame.mixer.Sound(SHOP_BURNING_SFX)
                channel = sound.play()
            except pygame.error as exc:
                print(f"Could not play burning audio: {exc}", file=sys.stderr)
                return
            if channel is None:
                print("Could not play burning audio: no mixer channel available.",
                      file=sys.stderr)
                return
            self._shop_burn_sound = sound
            self._shop_burn_channel = channel
        else:
            try:
                self._shop_burn_proc = subprocess.Popen(
                    ["aplay", SHOP_BURNING_SFX],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL)
            except OSError as exc:
                print(f"Could not play burning audio: {exc}", file=sys.stderr)

    def _stop_shop_burn_audio(self):
        if self._shop_burn_channel is not None:
            self._shop_burn_channel.stop()
            self._shop_burn_channel = None
        self._shop_burn_sound = None
        proc = self._shop_burn_proc
        if proc is not None:
            if proc.poll() is None:
                try:
                    proc.terminate()
                except ProcessLookupError:
                    pass
            self._shop_burn_proc = None

    def _remove_shop_item(self, item):
        if item in self._shop_items:
            self._shop_items.remove(item)
        if self._shop_rope is item:
            self._shop_rope = None
            self._shop_rope_oah_cooldown = 0
            self._set_window_click_through(self.win, False)
            self._particle_win.queue_draw()
            if not (self._food_particles or self._blood_drops
                    or self._blood_splatters or self._shop_ash
                    or self._shop_blasts):
                self._particle_win.hide()
        item["window"].destroy()

    def _release_shop_rope(self, item):
        self.angle = 0.0
        self.squish_x = self._fat_scale
        self.squish_y = self._fat_scale
        self._remove_shop_item(item)

    def _shop_rope_head_position(self):
        return (self.x + BASE_W * abs(self.squish_x) / 2,
                self.y + BASE_H * abs(self.squish_y) * self._SHOP_HEAD_PIVOT)

    def _shop_rope_canvas_size(self):
        max_img_w = max(
            10, math.ceil(BASE_W * abs(self._fat_scale) * 1.05))
        max_img_h = max(
            10, math.ceil(BASE_H * abs(self._fat_scale) * 1.07))
        pivot_x = max_img_w / 2
        pivot_y = max_img_h * self._SHOP_HEAD_PIVOT
        corner_radius = max(
            math.hypot(x, y)
            for x, y in ((-pivot_x, -pivot_y),
                         (max_img_w - pivot_x, -pivot_y),
                         (max_img_w - pivot_x, max_img_h - pivot_y),
                         (-pivot_x, max_img_h - pivot_y))
        )
        return 2 * (math.ceil(corner_radius) + 8)

    def _shop_rope_sprite_bounds(self, img_w, img_h):
        pivot_x = img_w / 2
        pivot_y = img_h * self._SHOP_HEAD_PIVOT
        radians = math.radians(self.angle)
        cosine, sine = math.cos(radians), math.sin(radians)
        rotated_corners = [
            (x * cosine - y * sine, x * sine + y * cosine)
            for x, y in ((-pivot_x, -pivot_y),
                         (img_w - pivot_x, -pivot_y),
                         (img_w - pivot_x, img_h - pivot_y),
                         (-pivot_x, img_h - pivot_y))
        ]
        return (
            math.floor(min(point[0] for point in rotated_corners)),
            math.floor(min(point[1] for point in rotated_corners)),
            math.ceil(max(point[0] for point in rotated_corners)),
            math.ceil(max(point[1] for point in rotated_corners)),
        )

    def _tick_shop_rope(self):
        rope = self._shop_rope
        if rope is None:
            return
        previous_x, previous_y = self.x, self.y
        rope["rope_vy"] += 0.48
        self.x += rope["rope_vx"]
        self.y += rope["rope_vy"]
        head_x, head_y = self._shop_rope_head_position()
        end_x, end_y = rope["anchor"] or (rope["x"], rope["y"])
        swing_angle = math.degrees(math.atan2(head_x - end_x,
                                              head_y - end_y))
        squirm = math.sin(self.tick * 0.55)
        self.angle = swing_angle + 6 * squirm
        self.squish_x = self._fat_scale * (1 + 0.05 * squirm)
        self.squish_y = self._fat_scale * (1 - 0.07 * squirm)
        self._constrain_shop_rope()
        head_x, head_y = self._shop_rope_head_position()
        swing_angle = math.degrees(math.atan2(head_x - end_x,
                                              head_y - end_y))
        self.angle = swing_angle + 6 * squirm
        self._constrain_shop_rope_viewport()
        self._shop_rope_oah_cooldown = max(
            0, self._shop_rope_oah_cooldown - 1)
        swing_speed = math.hypot(self.x - previous_x, self.y - previous_y)
        if self._shop_rope_oah_cooldown == 0:
            self._play_sfx_nonblocking(GOODBYE_CLIP)
            self._shop_rope_oah_cooldown = (
                self._SHOP_ROPE_FAST_OAH_INTERVAL
                if swing_speed >= self._SHOP_ROPE_OAH_SPEED_THRESHOLD
                else self._SHOP_ROPE_SLOW_OAH_INTERVAL)

    def _constrain_shop_rope(self):
        rope = self._shop_rope
        if rope is None:
            return
        king_x, king_y = self._shop_rope_head_position()
        end_x, end_y = rope["anchor"] or (rope["x"], rope["y"])
        dx, dy = king_x - end_x, king_y - end_y
        distance = math.hypot(dx, dy)
        if distance < 0.001:
            return
        nx, ny = dx / distance, dy / distance
        self.x = (end_x + nx * rope["rope_length"]
                  - BASE_W * abs(self.squish_x) / 2)
        self.y = (end_y + ny * rope["rope_length"]
                  - BASE_H * abs(self.squish_y) * self._SHOP_HEAD_PIVOT)
        if self._hit_active:
            radial_velocity = self._hit_vx * nx + self._hit_vy * ny
            self._hit_vx -= radial_velocity * nx
            self._hit_vy -= radial_velocity * ny
        else:
            radial_velocity = rope["rope_vx"] * nx + rope["rope_vy"] * ny
            rope["rope_vx"] -= radial_velocity * nx
            rope["rope_vy"] -= radial_velocity * ny
        self._constrain_shop_rope_viewport()
        self._particle_win.queue_draw()

    def _constrain_shop_rope_viewport(self):
        img_w = max(10, int(BASE_W * abs(self.squish_x)))
        img_h = max(10, int(BASE_H * abs(self.squish_y)))
        min_x, min_y, max_x, max_y = self._shop_rope_sprite_bounds(
            img_w, img_h)
        pivot_x = img_w / 2
        pivot_y = img_h * self._SHOP_HEAD_PIVOT
        left, right = pivot_x + min_x, pivot_x + max_x
        top, bottom = pivot_y + min_y, pivot_y + max_y
        min_x, min_y = -left, -top
        max_x = max(min_x, float(self.desk_w) - right)
        max_y = max(min_y, float(self.desk_h) - bottom)
        self.x = max(min_x, min(max_x, self.x))
        self.y = max(min_y, min(max_y, self.y))

    def _clear_shop_items(self, *_):
        self._stop_shop_burn_audio()
        for item in self._shop_items:
            item["window"].destroy()
        self._shop_items.clear()
        self._shop_rope = None
        self._shop_oiled = False
        self._shop_oil_scrub_ticks = 0
        self._shop_ash = None
        self._shop_blasts.clear()
        self._shop_rope_oah_cooldown = 0
        self._shop_burning = False
        self._food_bin_angry = False
        self._food_dragging = False
        self._food_placed = False
        self._food_pixbuf = None
        self._food_alpha_map = None
        food_win = getattr(self, "food_win", None)
        if food_win is not None:
            food_win.hide()
        dm_win = getattr(self, "dm_win", None)
        if dm_win is not None and dm_win.get_window():
            dm_win.get_window().set_cursor(None)
        recycle_bin_win = getattr(self, "_recycle_bin_win", None)
        if recycle_bin_win is not None:
            recycle_bin_win.destroy()
            self._recycle_bin_win = None
        self._recycle_bin_alpha = None
        self._food_particles.clear()
        self._blood_drops.clear()
        self._blood_splatters.clear()
        particle_win = getattr(self, "_particle_win", None)
        if particle_win is not None:
            particle_win.hide()
        self._close_spacebar_tracking()

    def _init_spacebar_tracking(self):
        import ctypes
        import ctypes.util

        library_path = ctypes.util.find_library("X11")
        if library_path is None:
            print("Spacebar rope release unavailable: libX11 was not found.",
                  file=sys.stderr)
            return
        try:
            x11 = ctypes.CDLL(library_path)
        except OSError as exc:
            print(f"Spacebar rope release unavailable: {exc}", file=sys.stderr)
            return
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XOpenDisplay.restype = ctypes.c_void_p
        x11.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        x11.XKeysymToKeycode.restype = ctypes.c_uint
        x11.XQueryKeymap.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        x11.XQueryKeymap.restype = ctypes.c_int
        x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x11.XDefaultRootWindow.restype = ctypes.c_ulong
        x11.XQueryPointer.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_uint),
        ]
        x11.XQueryPointer.restype = ctypes.c_int
        x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
        display = x11.XOpenDisplay(None)
        if not display:
            print("Spacebar rope release unavailable: cannot open the X11 display.",
                  file=sys.stderr)
            return
        keycode = x11.XKeysymToKeycode(display, 0x20)
        if not keycode:
            x11.XCloseDisplay(display)
            print("Spacebar rope release unavailable: Space has no X11 keycode.",
                  file=sys.stderr)
            return
        root = x11.XDefaultRootWindow(display)
        if not root:
            x11.XCloseDisplay(display)
            print("Global rope anchoring unavailable: cannot get the X11 root window.",
                  file=sys.stderr)
            return
        self._x11_lib = x11
        self._x11_display = display
        self._x11_root = root
        self._space_keycode = keycode

    def _poll_spacebar_release(self):
        if self._x11_display is None:
            return
        import ctypes

        keymap = ctypes.create_string_buffer(32)
        self._x11_lib.XQueryKeymap(self._x11_display, keymap)
        code = self._space_keycode
        pressed = bool(keymap.raw[code // 8] & (1 << (code % 8)))
        if pressed and not self._space_was_down and self._shop_rope is not None:
            self._release_shop_rope(self._shop_rope)
        self._space_was_down = pressed

    def _poll_shop_rope_anchor(self):
        if self._x11_display is None or self._shop_rope is None:
            self._right_button_was_down = False
            return
        import ctypes

        root_return = ctypes.c_ulong()
        child_return = ctypes.c_ulong()
        root_x = ctypes.c_int()
        root_y = ctypes.c_int()
        window_x = ctypes.c_int()
        window_y = ctypes.c_int()
        mask = ctypes.c_uint()
        queried = self._x11_lib.XQueryPointer(
            self._x11_display, self._x11_root,
            ctypes.byref(root_return), ctypes.byref(child_return),
            ctypes.byref(root_x), ctypes.byref(root_y),
            ctypes.byref(window_x), ctypes.byref(window_y),
            ctypes.byref(mask))
        if not queried:
            self._right_button_was_down = False
            return
        pressed = bool(mask.value & (1 << 10))
        if (pressed and not self._right_button_was_down
                and self._shop_rope["anchor"] is None):
            self._anchor_shop_rope(
                self._shop_rope, root_x.value, root_y.value)
        self._right_button_was_down = pressed

    def _close_spacebar_tracking(self):
        if self._x11_display is not None:
            self._x11_lib.XCloseDisplay(self._x11_display)
            self._x11_display = None
        self._x11_root = 0
        self._space_was_down = False
        self._right_button_was_down = False

    def _on_key_press(self, widget, event):
        if event.keyval == Gdk.KEY_space and self._shop_rope is not None:
            self._release_shop_rope(self._shop_rope)
            return True
        return False

    def _build_recycle_bin_window(self):
        if not os.path.isfile(RECYCLE_BIN_PNG):
            print(f"Recycle Bin unavailable; missing image: {RECYCLE_BIN_PNG}",
                  file=sys.stderr)
            return
        size = self._RECYCLE_BIN_SIZE
        self._recycle_bin_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(
            RECYCLE_BIN_PNG, size, size)
        self._recycle_bin_alpha = self._build_alpha_map(
            self._recycle_bin_pixbuf)
        self._recycle_bin_x = self._monitor_x + (self.desk_w - size) // 2
        self._recycle_bin_y = self._monitor_y + self.desk_h - size - 24

        self._recycle_bin_win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self._recycle_bin_win.set_decorated(False)
        self._recycle_bin_win.set_app_paintable(True)
        self._recycle_bin_win.set_keep_above(True)
        self._recycle_bin_win.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self._recycle_bin_win.set_skip_taskbar_hint(True)
        self._recycle_bin_win.set_skip_pager_hint(True)
        self._recycle_bin_win.set_accept_focus(False)
        visual = self._recycle_bin_win.get_screen().get_rgba_visual()
        if visual:
            self._recycle_bin_win.set_visual(visual)
        self._recycle_bin_win.connect("draw", self._draw_recycle_bin)
        self._recycle_bin_win.connect(
            "realize", self._make_fist_click_through)
        self._recycle_bin_win.resize(size, size)
        self._recycle_bin_win.move(
            self._recycle_bin_x, self._recycle_bin_y)
        self._recycle_bin_win.show_all()

    def _draw_recycle_bin(self, widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)
        Gdk.cairo_set_source_pixbuf(cr, self._recycle_bin_pixbuf, 0, 0)
        cr.paint()
        return False

    def _point_over_recycle_bin(self, x, y):
        if self._recycle_bin_alpha is None:
            return False
        px = int(x) - self._recycle_bin_x
        py = int(y) - self._recycle_bin_y
        size = self._RECYCLE_BIN_SIZE
        return (0 <= px < size and 0 <= py < size
                and self._recycle_bin_alpha[py * size + px] > 30)

    def _alpha_map_overlaps_recycle_bin(self, x, y, width, height, alpha_map):
        if self._recycle_bin_alpha is None or alpha_map is None:
            return False
        left = max(int(x), self._recycle_bin_x)
        top = max(int(y), self._recycle_bin_y)
        right = min(int(x) + width,
                    self._recycle_bin_x + self._RECYCLE_BIN_SIZE)
        bottom = min(int(y) + height,
                     self._recycle_bin_y + self._RECYCLE_BIN_SIZE)
        if left >= right or top >= bottom:
            return False
        bin_size = self._RECYCLE_BIN_SIZE
        for screen_y in range(top, bottom):
            source_y = screen_y - int(y)
            bin_y = screen_y - self._recycle_bin_y
            for screen_x in range(left, right):
                source_x = screen_x - int(x)
                if alpha_map[source_y * width + source_x] <= 30:
                    continue
                bin_x = screen_x - self._recycle_bin_x
                if self._recycle_bin_alpha[bin_y * bin_size + bin_x] > 30:
                    return True
        return False

    def _food_overlaps_recycle_bin(self, x, y):
        if self._food_pixbuf is None:
            return False
        return self._alpha_map_overlaps_recycle_bin(
            x, y, self._food_pixbuf.get_width(),
            self._food_pixbuf.get_height(),
            self._food_alpha_map)

    def _shop_item_opaque_at(self, kind, x, y):
        center = self._SHOP_ITEM_SIZE / 2
        dx, dy = x - center, y - center
        if kind == "bomb":
            return (dx * dx + (dy - 3) ** 2 <= 20 ** 2
                    or 26 <= x <= 42 and 13 <= y <= 21
                    or math.hypot(x - 42, y - 5) <= 4)
        if kind == "rope":
            return (dx * dx + dy * dy <= 22 ** 2
                    or math.hypot(x - (45 + (y - 47)), y - 47) <= 4)
        body = ((dx / 19) ** 2 + ((dy - 6) / 20) ** 2 <= 1)
        neck = 23 <= x <= 45 and 8 <= y <= 21
        return body or neck

    def _shop_item_overlaps_recycle_bin(self, item):
        if self._recycle_bin_alpha is None:
            return False
        size = self._SHOP_ITEM_SIZE
        x = int(item["x"] - size / 2)
        y = int(item["y"] - size / 2)
        left = max(x, self._recycle_bin_x)
        top = max(y, self._recycle_bin_y)
        right = min(x + size,
                    self._recycle_bin_x + self._RECYCLE_BIN_SIZE)
        bottom = min(y + size,
                     self._recycle_bin_y + self._RECYCLE_BIN_SIZE)
        for screen_y in range(top, bottom):
            local_y = screen_y - y
            for screen_x in range(left, right):
                if (self._point_over_recycle_bin(screen_x, screen_y)
                        and self._shop_item_opaque_at(
                            item["kind"], screen_x - x, local_y)):
                    return True
        return False

    def _rect_overlaps_recycle_bin(self, x, y, width, height):
        if self._recycle_bin_alpha is None:
            return False
        left = max(int(x), self._recycle_bin_x)
        top = max(int(y), self._recycle_bin_y)
        right = min(int(x) + width,
                    self._recycle_bin_x + self._RECYCLE_BIN_SIZE)
        bottom = min(int(y) + height,
                     self._recycle_bin_y + self._RECYCLE_BIN_SIZE)
        for screen_y in range(top, bottom):
            for screen_x in range(left, right):
                if self._point_over_recycle_bin(screen_x, screen_y):
                    return True
        return False

    def _toggle_sponge_mode(self):
        if not self._sponge_mode and self._hit_mode:
            self._toggle_hit_mode()
        self._sponge_mode = not self._sponge_mode
        self._sponge_prev_x = None
        self._sponge_prev_y = None
        self._sponge_stamp_tick = 0
        if self._sponge_mode:
            if self._tickle_active or self._tickle_recovery:
                self._tickle_active = False
                self._tickle_recovery = False
                self.anim = self._saved_anim_tickle
                self.vx = self._saved_vx_tickle
                self.vy = self._saved_vy_tickle
                self.angle = 0.0
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
            self._last_cursor_x = -9999.0
            self._last_cursor_y = -9999.0
            self._cursor_vx_prev = 0.0
            self._cursor_reversals = 0
            self._reversal_decay = 0
            self._sponge_win.show_all()
        else:
            self._sponge_win.hide()
            self._stop_sponge_scrub()
        self.sponge_btn_win.queue_draw()

    def _build_sponge_window(self):
        if not os.path.isfile(SPONGE_PNG):
            print(f"Sponge Mode unavailable; missing image: {SPONGE_PNG}",
                  file=sys.stderr)
            self._sponge_win = Gtk.Window(type=Gtk.WindowType.POPUP)
            self._sponge_win.set_decorated(False)
            self._sponge_win.set_accept_focus(False)
            return

        source = GdkPixbuf.Pixbuf.new_from_file(SPONGE_PNG)
        self._sponge_pixbuf = source.scale_simple(
            self._SPONGE_SIZE, self._SPONGE_SIZE,
            GdkPixbuf.InterpType.BILINEAR)
        self._sponge_alpha_map = self._build_alpha_map(self._sponge_pixbuf)
        self._sponge_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self._sponge_win.set_decorated(False)
        self._sponge_win.set_app_paintable(True)
        self._sponge_win.set_keep_above(True)
        self._sponge_win.set_skip_taskbar_hint(True)
        self._sponge_win.set_skip_pager_hint(True)
        self._sponge_win.set_accept_focus(False)
        visual = self._sponge_win.get_screen().get_rgba_visual()
        if visual:
            self._sponge_win.set_visual(visual)
        self._sponge_win.connect("draw", self._draw_sponge_cursor)
        self._sponge_win.connect("realize", self._make_fist_click_through)
        self._sponge_win.resize(self._SPONGE_SIZE, self._SPONGE_SIZE)

    def _draw_sponge_cursor(self, widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)
        if self._sponge_pixbuf is not None:
            Gdk.cairo_set_source_pixbuf(cr, self._sponge_pixbuf, 0, 0)
            cr.paint()
        return False

    def _update_sponge_cursor(self, cx, cy):
        if not self._sponge_mode or self._sponge_alpha_map is None:
            self._stop_sponge_scrub()
            return

        if self._cursor_over_hit_button(cx, cy):
            self._sponge_win.hide()
            self._sponge_prev_x = cx
            self._sponge_prev_y = cy
            self._stop_sponge_scrub()
            return

        self._sponge_win.move(int(cx - self._SPONGE_SIZE / 2),
                              int(cy - self._SPONGE_SIZE / 2))
        if not self._sponge_win.get_visible():
            self._sponge_win.show_all()

        if self._sponge_prev_x is None or self._sponge_prev_y is None:
            self._sponge_prev_x = cx
            self._sponge_prev_y = cy
            return

        moving = math.hypot(cx - self._sponge_prev_x,
                            cy - self._sponge_prev_y) >= 2.0
        self._sponge_prev_x = cx
        self._sponge_prev_y = cy
        if moving:
            poop_scrubbed = self._scrub_poop_at_cursor(cx, cy)
            oil_scrubbed = self._scrub_oil_at_cursor(cx, cy)
            scrubbed = poop_scrubbed or oil_scrubbed
        else:
            scrubbed = False
        if scrubbed:
            self._start_sponge_scrub()
        else:
            self._stop_sponge_scrub()

    def _scrub_poop_at_cursor(self, cx, cy):
        if self._sponge_alpha_map is None:
            return False
        cursor_left = int(cx - self._SPONGE_SIZE / 2)
        cursor_top = int(cy - self._SPONGE_SIZE / 2)
        changed = False
        remaining_stains = []
        for stain in self._poop_stains:
            left = int(stain["x"])
            top = int(stain["y"])
            stain_size = int(stain["size"])
            min_x = max(0, left - cursor_left)
            max_x = min(self._SPONGE_SIZE,
                        left + stain_size - cursor_left)
            min_y = max(0, top - cursor_top)
            max_y = min(self._SPONGE_SIZE,
                        top + stain_size - cursor_top)
            stamp = self._sponge_stamp_tick % self._SPONGE_STAMP_TICKS == 0
            stain_changed = False
            for sponge_y in range(min_y, max_y):
                poop_y = cursor_top + sponge_y - top
                for sponge_x in range(min_x, max_x):
                    sponge_index = sponge_y * self._SPONGE_SIZE + sponge_x
                    if self._sponge_alpha_map[sponge_index] <= self._SPONGE_ALPHA_THR:
                        continue
                    poop_x = cursor_left + sponge_x - left
                    poop_index = poop_y * stain_size + poop_x
                    alpha = stain["alpha"][poop_index]
                    if alpha <= self._SPONGE_ALPHA_THR:
                        continue
                    changed = True
                    stain_changed = True
                    if stamp:
                        new_alpha = max(0, alpha - self._SPONGE_ALPHA_STEP)
                        stain["alpha"][poop_index] = new_alpha
                        pixel_index = (poop_y * stain_size + poop_x) * 4 + 3
                        stain["pixels"][pixel_index] = new_alpha
                        if new_alpha <= self._SPONGE_ALPHA_THR:
                            stain["remaining"] -= 1

            if stain["remaining"] <= 0:
                stain["win"].destroy()
                continue
            if stain_changed and stamp:
                stain["pixbuf"] = GdkPixbuf.Pixbuf.new_from_bytes(
                    GLib.Bytes.new(bytes(stain["pixels"])),
                    GdkPixbuf.Colorspace.RGB, True, 8,
                    stain_size, stain_size, stain_size * 4)
                stain["win"].queue_draw()
            remaining_stains.append(stain)

        self._poop_stains = remaining_stains
        if changed:
            self._sponge_stamp_tick += 1
        return changed

    def _scrub_oil_at_cursor(self, cx, cy):
        if not self._shop_oiled or self._sponge_alpha_map is None:
            self._shop_oil_scrub_ticks = 0
            return False
        cursor_left = int(cx - self._SPONGE_SIZE / 2)
        cursor_top = int(cy - self._SPONGE_SIZE / 2)
        king_left, king_top = int(self.x), int(self.y)
        king_w = max(1, int(BASE_W * abs(self.squish_x)))
        king_h = max(1, int(BASE_H * abs(self.squish_y)))
        left = max(0, king_left - cursor_left)
        right = min(self._SPONGE_SIZE,
                    king_left + king_w - cursor_left)
        top = max(0, king_top - cursor_top)
        bottom = min(self._SPONGE_SIZE,
                     king_top + king_h - cursor_top)
        if left >= right or top >= bottom:
            return False

        overlaps = False
        for sponge_y in range(top, bottom):
            sponge_index = sponge_y * self._SPONGE_SIZE + left
            king_y = cursor_top + sponge_y - king_top
            source_y = min(self._alpha_h - 1,
                           int(king_y * self._alpha_h / king_h))
            for sponge_x in range(left, right):
                if (self._sponge_alpha_map[sponge_index]
                        > self._SPONGE_ALPHA_THR):
                    king_x = cursor_left + sponge_x - king_left
                    if self.facing == -1:
                        king_x = king_w - 1 - king_x
                    source_x = min(self._alpha_w - 1,
                                   int(king_x * self._alpha_w / king_w))
                    if (self._alpha_map[source_y * self._alpha_w + source_x]
                            > self._ALPHA_THRESHOLD):
                        overlaps = True
                        break
                sponge_index += 1
            if overlaps:
                break

        if not overlaps:
            return False
        self._shop_oil_scrub_ticks += 1
        if self._shop_oil_scrub_ticks >= self._SHOP_OIL_SCRUB_TICKS:
            self._shop_oiled = False
            self._shop_oil_scrub_ticks = 0
        return True

    def _start_sponge_scrub(self):
        if AUDIO == "pygame":
            if self._sponge_scrub_channel is None or not self._sponge_scrub_channel.get_busy():
                try:
                    if self._sponge_scrub_sound is None:
                        self._sponge_scrub_sound = pygame.mixer.Sound(SPONGE_SCRUB_SFX)
                    self._sponge_scrub_channel = pygame.mixer.find_channel(True)
                    if self._sponge_scrub_channel:
                        self._sponge_scrub_channel.play(self._sponge_scrub_sound, loops=-1)
                except pygame.error as exc:
                    print(f"Could not play sponge scrub audio: {exc}", file=sys.stderr)
        elif self._sponge_scrub_proc is None or self._sponge_scrub_proc.poll() is not None:
            try:
                self._sponge_scrub_proc = subprocess.Popen(
                    ["aplay", SPONGE_SCRUB_SFX],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL)
            except OSError as exc:
                print(f"Could not play sponge scrub audio: {exc}", file=sys.stderr)

    def _stop_sponge_scrub(self):
        if self._sponge_scrub_channel is not None:
            self._sponge_scrub_channel.stop()
            self._sponge_scrub_channel = None
        proc = self._sponge_scrub_proc
        if proc is not None:
            if proc.poll() is None:
                proc.terminate()
            self._sponge_scrub_proc = None

    def _toggle_hit_mode(self):
        self._hit_mode = not self._hit_mode
        if self._hit_mode:
            if self._sponge_mode:
                self._toggle_sponge_mode()
            # Disable dinner machine visually (hide it)
            if self.dm_win:
                self.dm_win.hide()
            # Show fist window and attach fist to cursor
            self._fist_win.show_all()
            # Set blank cursor on the main King window and fist window
            blank = Gdk.Cursor.new_for_display(Gdk.Display.get_default(),
                                                Gdk.CursorType.BLANK_CURSOR)
            self.win.get_window().set_cursor(blank) if self.win.get_window() else None
            self._fist_win.get_window().set_cursor(blank) if self._fist_win.get_window() else None
            # Cancel any ongoing food drag/eat/tickle
            if self._food_dragging:
                self._food_dragging = False
                self.food_win.hide()
                if self.dm_win:
                    self.dm_win.get_window().set_cursor(None)
            # Reset swipe tracking
            self._fist_prev_x = -9999.0
            self._fist_prev_y = -9999.0
            self._fist_cursor_vx = 0.0
            self._fist_cursor_vy = 0.0
            self._hit_active = False
        else:
            # Re-enable dinner machine
            if self.dm_win:
                self.dm_win.show_all()
            self._fist_win.hide()
            # Hide score counter and wipe all combo state — hit mode is over
            self._combo_visible  = False
            self._combo_airborne = False
            self._combo_score    = 0
            self._combo_locked   = None
            self._hide_score()
            # Restore cursors
            self.win.get_window().set_cursor(None) if self.win.get_window() else None
            # End hit flying/recovery if active
            if self._hit_active or self._hit_recovering:
                self._hit_active     = False
                self._hit_recovering = False
                self.squish_x = 1.0
                self.squish_y = 1.0
                self.angle    = 0.0
                self.anim = self._saved_anim
                self.vx   = self._saved_vx
                self.vy   = self._saved_vy
                self._pick_new_behaviour()
        self.hit_btn_win.queue_draw()

    def _build_fist_window(self):
        """Build the fist cursor overlay window."""
        if not os.path.isfile(FIST_PNG):
            self._fist_win = Gtk.Window(type=Gtk.WindowType.POPUP)
            self._fist_win.set_decorated(False)
            self._fist_win.set_accept_focus(False)
            return

        self._fist_pixbuf_orig = GdkPixbuf.Pixbuf.new_from_file(FIST_PNG)
        self._fist_alpha_w = self._fist_pixbuf_orig.get_width()
        self._fist_alpha_h = self._fist_pixbuf_orig.get_height()
        self._fist_alpha_map = self._build_alpha_map(self._fist_pixbuf_orig)

        self._fist_win = Gtk.Window(type=Gtk.WindowType.POPUP)
        self._fist_win.set_decorated(False)
        self._fist_win.set_app_paintable(True)
        self._fist_win.set_keep_above(True)
        self._fist_win.set_skip_taskbar_hint(True)
        self._fist_win.set_skip_pager_hint(True)
        self._fist_win.set_accept_focus(False)

        screen = self._fist_win.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self._fist_win.set_visual(visual)

        self._fist_win.connect("draw", self._draw_fist_window)
        # Only track motion — NO button events so clicks pass through to
        # windows underneath (e.g. the Hit Mode stop button).
        self._fist_win.add_events(Gdk.EventMask.POINTER_MOTION_MASK)
        self._fist_win.connect("motion-notify-event", self._on_fist_motion)
        # Apply an empty input shape after realise so clicks pass through entirely.
        self._fist_win.connect("realize", self._make_fist_click_through)

        # Diagonal canvas for rotation
        diag = math.ceil(math.hypot(self._FIST_SIZE, self._FIST_SIZE))
        self._fist_canvas = diag
        self._fist_win.resize(diag, diag)
        # Don't show yet

    def _make_fist_click_through(self, widget):
        """Make the window pass input events through to the window below."""
        self._set_window_click_through(widget, True)

    def _set_window_click_through(self, widget, enabled):
        gdk_win = widget.get_window()
        if gdk_win is None:
            return
        gdk_win.set_pass_through(enabled)

    def _release_shop_pointer_grab(self):
        Gdk.Display.get_default().get_default_seat().ungrab()

    def _draw_fist_window(self, widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)
        cr.paint()
        cr.set_operator(2)

        if not self._fist_pixbuf_orig:
            return False

        # Scale fist
        pb = self._fist_pixbuf_orig.scale_simple(
            self._FIST_SIZE, self._FIST_SIZE, GdkPixbuf.InterpType.BILINEAR)

        cx = self._fist_canvas / 2
        cy = self._fist_canvas / 2
        cr.translate(cx, cy)
        cr.rotate(math.radians(self._fist_angle))
        cr.translate(-self._FIST_SIZE / 2, -self._FIST_SIZE / 2)
        Gdk.cairo_set_source_pixbuf(cr, pb, 0, 0)
        cr.paint()
        return False

    def _on_fist_motion(self, widget, event):
        """Track fist/cursor motion for swipe velocity and fist rotation."""
        if not self._hit_mode:
            return

        cx = event.x_root
        cy = event.y_root
        self._update_fist(cx, cy, hit_detect=True)

    def _cursor_over_hit_button(self, cx, cy):
        """Return True if the cursor is over either mode button."""
        bx = 40
        hit_y = self.desk_h - self._HIT_BTN_H - 60
        sponge_y = hit_y - self._HIT_BTN_H - 10
        over_x = bx <= cx <= bx + self._HIT_BTN_W
        return over_x and (
            hit_y <= cy <= hit_y + self._HIT_BTN_H or
            sponge_y <= cy <= sponge_y + self._HIT_BTN_H)

    def _update_fist(self, cx, cy, hit_detect=True):
        """Move fist to cursor, update rotation to face the King, detect swipe hits."""
        # Hide fist while hovering over the stop button so it stays clickable
        if self._cursor_over_hit_button(cx, cy):
            self._fist_win.hide()
            self._fist_prev_x = -9999.0  # reset velocity so no accidental hit on re-entry
            self._fist_prev_y = -9999.0
            self._fist_cursor_vx = 0.0
            self._fist_cursor_vy = 0.0
            return
        else:
            if not self._fist_win.get_visible():
                self._fist_win.show_all()

        # Centre the fist canvas on cursor
        half = self._fist_canvas // 2
        self._fist_win.move(int(cx) - half, int(cy) - half)
        self._fist_x = cx
        self._fist_y = cy

        # Compute direction from fist to King centre
        king_cx = self.x + BASE_W / 2
        king_cy = self.y + BASE_H / 2
        dx = king_cx - cx
        dy = king_cy - cy
        if abs(dx) > 0.1 or abs(dy) > 0.1:
            # Angle so fist "points toward" King — top of fist image aims at him
            # atan2 gives angle from positive X; we want 0° = pointing up → subtract 90°
            self._fist_angle = math.degrees(math.atan2(dy, dx)) + 90.0

        self._fist_win.queue_draw()

        # Velocity tracking and hit detection — only from real motion events,
        # not the per-tick position poll (which would double-count every hit).
        if hit_detect:
            if self._fist_prev_x != -9999.0:
                dvx = cx - self._fist_prev_x
                dvy = cy - self._fist_prev_y
                # Exponential smoothing for velocity
                alpha = 0.5
                self._fist_cursor_vx = alpha * dvx + (1 - alpha) * self._fist_cursor_vx
                self._fist_cursor_vy = alpha * dvy + (1 - alpha) * self._fist_cursor_vy

                speed = math.hypot(self._fist_cursor_vx, self._fist_cursor_vy)
                # Check if fist is over opaque King pixels
                if speed >= self._HIT_SWIPE_SPEED and self._cursor_on_sprite(int(cx), int(cy)):
                    self._trigger_hit(self._fist_cursor_vx, self._fist_cursor_vy, speed)

            self._fist_prev_x = cx
            self._fist_prev_y = cy

    def _trigger_hit(self, vx, vy, speed):
        """Launch or redirect the King with physics based on cursor velocity."""
        if self._dying:
            return

        magnitude = min(speed, 80) / 80.0
        # Heavier Kings are harder to fling — launch speed and spin scale down
        # with fatness.  At max fat (scale 1.8) he gets ~60 % of normal launch speed.
        fat_resistance = 1.0 / (0.4 + 0.6 * self._fat_scale)   # 1.0→0.625 over 1.0→1.8
        launch_speed = (8 + magnitude * 22) * fat_resistance
        norm = speed if speed > 0 else 1
        new_vx = (vx / norm) * launch_speed
        new_vy = (vy / norm) * launch_speed
        new_angular = (magnitude * 18 * fat_resistance) * random.choice([-1, 1])

        if self._hit_active:
            # Already airborne — add the new impulse on top of existing velocity
            # so rapid combos fling him harder and harder
            self._hit_vx = self._hit_vx * 0.5 + new_vx
            self._hit_vy = self._hit_vy * 0.5 + new_vy
            self._hit_angular_v = new_angular
            # ── Combo scoring: only count when the hit sound cooldown is zero ──
            # _trigger_hit fires on every motion event exceeding the speed
            # threshold, which is many times per swipe. The sound cooldown is
            # already the "this is a new distinct hit" gate, so piggyback on it.
            if (self._hit_sound_cooldown <= 0
                    and not self._shop_rope_is_anchored()):
                self._combo_score   += 1
                self._combo_visible  = True
                self._show_score()
        elif self._hit_recovering:
            # Interrupt recovery — he gets hit again mid-sulk.
            # Treat this as starting a brand-new combo (score resets).
            self._hit_recovering = False
            self._hit_active     = True
            self._hit_tick       = 0
            self._hit_vx         = new_vx
            self._hit_vy         = new_vy
            self._hit_angular_v  = new_angular
            # Reset combo — this first re-launch punch doesn't score yet
            self._combo_score    = 0
            self._combo_visible  = False
            self._combo_airborne = True   # next hit while airborne will score
            self._hide_score()
        else:
            self._hit_active = True
            self._hit_tick   = 0
            self._hit_vx     = new_vx
            self._hit_vy     = new_vy
            self._hit_angular_v = new_angular
            # Save normal state only on first hit
            self._saved_anim = self.anim
            self._saved_vx   = self.vx
            self._saved_vy   = self.vy
            # ── First launch from ground — no score yet, just arm the system ──
            self._combo_score    = 0
            self._combo_visible  = False
            self._combo_airborne = True   # next hit while airborne will score
            self._hide_score()

        # Play hit.mp3 with cooldown guard — allows a bit of overlap but prevents stacking madness
        if self._hit_sound_cooldown <= 0:
            self._play_sfx_nonblocking(HIT_SFX)
            self._hit_sound_cooldown = self._HIT_SOUND_COOLDOWN
        if self._oh_sound_cooldown <= 0:
            GLib.timeout_add(200, lambda: (self._play_sfx_nonblocking(GOODBYE_CLIP), False)[1])
            self._oh_sound_cooldown = self._OH_SOUND_COOLDOWN

    def _tick_hit_flight(self):
        """Physics tick while King is flying from a hit."""
        t = self._hit_tick
        self._hit_tick += 1
        if self._hit_sound_cooldown > 0:
            self._hit_sound_cooldown -= 1
        if self._oh_sound_cooldown > 0:
            self._oh_sound_cooldown -= 1

        # Heavier Kings fall faster and bounce less.
        # At fat_scale 1.0: gravity=0.7, bounce=0.45 (baseline)
        # At fat_scale 1.8: gravity≈1.05 (+50%), bounce≈0.30 (−33%)
        fat_t     = (self._fat_scale - 1.0) / 0.8   # 0.0 → 1.0
        GRAVITY   = 0.7  + 0.35 * fat_t
        BOUNCE    = 0.45 - 0.15 * fat_t
        FRICTION  = 0.85   # slow down on ground
        MAX_TICKS = 240    # ~4 seconds, then settle

        # Apply gravity
        self._hit_vy += GRAVITY

        # Move King
        self.x += self._hit_vx
        self.y += self._hit_vy

        # Spin
        self.angle = (self.angle + self._hit_angular_v) % 360

        eff_h = BASE_H * abs(self.squish_y)
        if self.y + eff_h >= self.desk_h:
            self.y = self.desk_h - eff_h
            self._hit_vy = -abs(self._hit_vy) * BOUNCE
            self._hit_vx *= FRICTION
            self._hit_angular_v *= FRICTION
            self.squish_x = 1.6 * self._fat_scale
            self.squish_y = 0.4 * self._fat_scale
        else:
            self.squish_x += (self._fat_scale - self.squish_x) * 0.15
            self.squish_y += (self._fat_scale - self.squish_y) * 0.15

        eff_w = BASE_W * abs(self.squish_x)
        if self.x < 0:
            self.x = 0
            self._hit_vx = abs(self._hit_vx) * BOUNCE
        if self.x + eff_w > self.desk_w:
            self.x = self.desk_w - eff_w
            self._hit_vx = -abs(self._hit_vx) * BOUNCE
        if self.y < 0:
            self.y = 0
            self._hit_vy = abs(self._hit_vy) * BOUNCE

        self._constrain_shop_rope()

        # End conditions — recovery only allowed when actually touching the floor
        total_v = math.hypot(self._hit_vx, self._hit_vy)
        grounded = (self.y + eff_h >= self.desk_h - 2)
        if grounded and (total_v < 1.5 and abs(self._hit_angular_v) < 1.0 or t >= MAX_TICKS):
            self._end_hit_flight()

    def _end_hit_flight(self):
        """Transition from hit-flight into the indignant recovery animation."""
        self._hit_active     = False
        self._hit_recovering = True
        self._hit_recover_tick = 0
        self.squish_x = self._fat_scale
        self.squish_y = self._fat_scale
        self.angle    = 0.0
        self._hit_vx  = 0.0
        self._hit_vy  = 0.0
        self._hit_angular_v = 0.0
        self._fist_cursor_vx = 0.0
        self._fist_cursor_vy = 0.0
        # Play piece-of-shit.mp3 — he's furious
        self._play_sfx_nonblocking(PIECE_SFX)
        # ── Lock the combo score ──────────────────────────────────────────────
        # Only lock if we actually scored (i.e. the King was hit at least twice
        # — once to launch, once while airborne).
        if self._shop_rope_is_anchored():
            self._clear_hit_combo()
        elif self._combo_score > 0:
            self._combo_locked  = self._combo_score
            self._combo_visible = False   # switch to "locked" display mode
            self._show_score()            # keep the window visible with locked style
        else:
            # No combo achieved — hide entirely
            self._combo_visible  = False
            self._combo_airborne = False
            self._hide_score()
        self._combo_score    = 0
        self._combo_airborne = False

    def _shop_rope_is_anchored(self):
        return (self._shop_rope is not None
                and self._shop_rope["anchor"] is not None)

    def _clear_hit_combo(self):
        self._combo_score = 0
        self._combo_locked = None
        self._combo_visible = False
        self._combo_airborne = False
        self._hide_score()

    def _tick_hit_recovery(self):
        """~700ms indignant rage animation synced to piece-of-shit.mp3."""
        t = self._hit_recover_tick
        self._hit_recover_tick += 1
        p = t / self._HIT_RECOVER_TICKS   # 0.0 → 1.0 over the clip

        # Phase 1 (0–25%): snap upright with an angry shudder — dusting himself off
        if p < 0.25:
            lp = p / 0.25
            self.angle    = 18 * math.sin(lp * math.pi * 5) * (1.0 - lp)
            self.squish_x = (1.0 + 0.30 * math.sin(lp * math.pi * 6)) * self._fat_scale
            self.squish_y = (1.0 - 0.20 * math.sin(lp * math.pi * 6)) * self._fat_scale

        # Phase 2 (25–65%): indignant puffed-up looming — he's LIVID
        elif p < 0.65:
            lp = (p - 0.25) / 0.40
            # Grows large and leans side to side like a furious king
            scale = 1.0 + 0.35 * math.sin(lp * math.pi)
            self.squish_x = (scale + 0.12 * math.sin(lp * math.pi * 7)) * self._fat_scale
            self.squish_y = (scale - 0.08 * math.sin(lp * math.pi * 7)) * self._fat_scale
            self.angle    = 20 * math.sin(lp * math.pi * 4)

        # Phase 3 (65–100%): settles back down, one final huffy shake
        else:
            lp = (p - 0.65) / 0.35
            damp = (1.0 - lp) ** 2
            self.angle    = 15 * math.sin(lp * math.pi * 3) * damp
            self.squish_x = (1.0 + 0.10 * math.cos(lp * math.pi * 4) * damp) * self._fat_scale
            self.squish_y = (1.0 - 0.10 * math.cos(lp * math.pi * 4) * damp) * self._fat_scale

        if t >= self._HIT_RECOVER_TICKS:
            # All done — snap clean and resume normal roaming
            self.angle    = 0.0
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self._hit_recovering = False
            self.anim = self._saved_anim
            self.vx   = self._saved_vx
            self.vy   = self._saved_vy
            self._pick_new_behaviour()

    # ── Aggressive Mode — window hunting ─────────────────────────────────────
    def _aggr_pick_target(self):
        """Return (xid, x_btn_x, x_btn_y) for a random closeable windowed window,
        or None if no suitable target exists.

        "Closeable windowed" means: mapped, normal window type, NOT maximized,
        NOT fullscreen, NOT minimized, NOT our own pet windows.
        The X button is estimated at the top-right of the window frame minus a
        small inset (~18 px from right edge, ~10 px from top edge).
        """
        our_xids = set()
        for w in [self.win, self.food_win, self._particle_win,
                  self._score_win, self.hit_btn_win, self.sponge_btn_win,
                  self._fist_win, self._sponge_win]:
            try:
                gdkw = w.get_window()
                if gdkw:
                    our_xids.add(gdkw.get_xid())
            except Exception:
                pass
        for stain in self._poop_stains:
            gdkw = stain["win"].get_window()
            if gdkw:
                our_xids.add(gdkw.get_xid())
        if self.dm_win:
            try:
                gdkw = self.dm_win.get_window()
                if gdkw:
                    our_xids.add(gdkw.get_xid())
            except Exception:
                pass

        candidates = []

        if HAS_WNCK:
            screen = Wnck.Screen.get_default()
            screen.force_update()
            for win in screen.get_windows():
                if win.get_xid() in our_xids:
                    continue
                if not win.is_visible_on_workspace(screen.get_active_workspace()):
                    continue
                state = win.get_state()
                # Skip maximized, fullscreen, minimized
                if state & (Wnck.WindowState.MAXIMIZED_HORIZONTALLY |
                            Wnck.WindowState.MAXIMIZED_VERTICALLY |
                            Wnck.WindowState.FULLSCREEN |
                            Wnck.WindowState.MINIMIZED):
                    continue
                win_type = win.get_window_type()
                if win_type not in (Wnck.WindowType.NORMAL,):
                    continue
                gx, gy, gw, gh = win.get_geometry()
                # Estimate X-button position: top-right corner inset
                btn_x = gx + gw - 18
                btn_y = gy + 10
                # Clamp to screen
                btn_x = max(0, min(btn_x, self.desk_w - 1))
                btn_y = max(0, min(btn_y, self.desk_h - 1))
                candidates.append((win.get_xid(), btn_x, btn_y))

        elif HAS_XDOTOOL:
            try:
                out = subprocess.check_output(
                    ["xdotool", "search", "--onlyvisible", "--name", ""],
                    stderr=subprocess.DEVNULL).decode().split()
            except Exception:
                out = []
            for xid_str in out:
                try:
                    xid = int(xid_str)
                except ValueError:
                    continue
                if xid in our_xids:
                    continue
                try:
                    geo = subprocess.check_output(
                        ["xdotool", "getwindowgeometry", "--shell", str(xid)],
                        stderr=subprocess.DEVNULL).decode()
                except Exception:
                    continue
                vals = {}
                for line in geo.splitlines():
                    if "=" in line:
                        k, v = line.split("=", 1)
                        vals[k.strip()] = v.strip()
                try:
                    gx = int(vals["X"])
                    gy = int(vals["Y"])
                    gw = int(vals["WIDTH"])
                    gh = int(vals["HEIGHT"])
                except (KeyError, ValueError):
                    continue
                # Skip maximized/fullscreen heuristic: window fills most of screen
                if gw >= self.desk_w - 20 or gh >= self.desk_h - 60:
                    continue
                # Skip tiny panels / system trays
                if gw < 100 or gh < 60:
                    continue
                btn_x = gx + gw - 18
                btn_y = gy + 10
                btn_x = max(0, min(btn_x, self.desk_w - 1))
                btn_y = max(0, min(btn_y, self.desk_h - 1))
                candidates.append((xid, btn_x, btn_y))

        if not candidates:
            return None
        return random.choice(candidates)

    def _aggr_close_window(self, xid):
        """Close the target window using wnck or xdotool."""
        if HAS_WNCK:
            screen = Wnck.Screen.get_default()
            screen.force_update()
            for win in screen.get_windows():
                if win.get_xid() == xid:
                    win.close(0)
                    return
        elif HAS_XDOTOOL:
            try:
                subprocess.Popen(["xdotool", "windowclose", str(xid)],
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
            except Exception:
                pass

    def _aggr_get_target_btn(self):
        """Return (btn_x, btn_y) for self._aggr_window_id, or None if gone/lost."""
        xid = self._aggr_window_id
        if xid is None:
            return None
        if HAS_WNCK:
            screen = Wnck.Screen.get_default()
            screen.force_update()
            for win in screen.get_windows():
                if win.get_xid() == xid:
                    gx, gy, gw, gh = win.get_geometry()
                    btn_x = max(0, min(gx + gw - 18, self.desk_w - 1))
                    btn_y = max(0, min(gy + 10,      self.desk_h - 1))
                    return (float(btn_x), float(btn_y))
            return None   # window vanished
        elif HAS_XDOTOOL:
            try:
                geo = subprocess.check_output(
                    ["xdotool", "getwindowgeometry", "--shell", str(xid)],
                    stderr=subprocess.DEVNULL).decode()
            except Exception:
                return None
            vals = {}
            for line in geo.splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    vals[k.strip()] = v.strip()
            try:
                gx = int(vals["X"]); gy = int(vals["Y"])
                gw = int(vals["WIDTH"])
                btn_x = max(0, min(gx + gw - 18, self.desk_w - 1))
                btn_y = max(0, min(gy + 10,       self.desk_h - 1))
                return (float(btn_x), float(btn_y))
            except (KeyError, ValueError):
                return None
        return None

    def _start_aggr_hunt(self):
        """Pick a target and begin the walk-toward-X sequence."""
        result = self._aggr_pick_target()
        if result is None:
            # No valid window found — try again after a shorter cooldown
            self._aggr_cooldown = max(120, self._AGGR_COOLDOWN_TICKS // 3)
            return

        xid, btn_x, btn_y = result
        self._aggr_window_id  = xid
        self._aggr_target_x   = float(btn_x)
        self._aggr_target_y   = float(btn_y)
        self._aggr_state      = "walk"
        self._aggr_tick       = 0
        self._aggr_kick_phase = "approach"
        self._aggr_kick_tick  = 0
        # Initialise move-tracking for the new target
        self._aggr_last_btn_x    = float(btn_x)
        self._aggr_last_btn_y    = float(btn_y)
        self._aggr_move_events   = 0
        self._aggr_move_decay    = self._AGGR_MOVE_DECAY_TICKS
        self._aggr_tantrum_active = False
        self._aggr_tantrum_tick   = 0
        self._aggr_indignant_tick = 0

        # Save current normal state
        self._aggr_saved_anim = self.anim
        self._aggr_saved_vx   = self.vx
        self._aggr_saved_vy   = self.vy

        # Interrupt any non-critical state
        self._eating         = False
        self._tickle_active  = False
        self._tickle_recovery = False

    def _get_desktop_icons(self):
        """Return launchable desktop shortcuts with their saved Nemo positions."""
        try:
            desktop_dir = subprocess.check_output(
                ["xdg-user-dir", "DESKTOP"],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=1).strip()
        except (FileNotFoundError, subprocess.CalledProcessError,
                subprocess.TimeoutExpired):
            desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop")

        if not desktop_dir or not os.path.isdir(desktop_dir):
            return []

        try:
            entries = sorted(
                (entry for entry in os.scandir(desktop_dir)
                 if not entry.name.startswith(".")
                 and entry.name.lower().endswith(".desktop")
                 and entry.is_file(follow_symlinks=True)),
                key=lambda entry: entry.name.casefold())
        except OSError as exc:
            print(f"Could not read desktop shortcuts from {desktop_dir}: {exc}",
                  file=sys.stderr)
            return []

        icons = []
        for entry in entries:
            app_info = Gio.DesktopAppInfo.new_from_filename(entry.path)
            if app_info is None:
                continue

            desktop_file = Gio.File.new_for_path(entry.path)
            try:
                info = desktop_file.query_info(
                    "metadata::nemo-icon-position",
                    Gio.FileQueryInfoFlags.NONE,
                    None)
            except GLib.Error as exc:
                print(f"Could not read Nemo position for {entry.path}: {exc}",
                      file=sys.stderr)
                continue
            position = info.get_attribute_string("metadata::nemo-icon-position")
            if not position:
                continue
            try:
                icon_x, icon_y = (int(value) for value in position.split(",", 1))
            except ValueError:
                print(f"Invalid Nemo icon position for {entry.path}: {position}",
                      file=sys.stderr)
                continue

            icons.append((entry.path, float(icon_x), float(icon_y),
                          app_info.get_name()))
        return icons

    def _aggr_fullscreen_window_present(self):
        """Return whether a visible maximized/fullscreen window covers the desktop."""
        if HAS_WNCK:
            screen = Wnck.Screen.get_default()
            screen.force_update()
            workspace = screen.get_active_workspace()
            blocking_states = (
                Wnck.WindowState.MAXIMIZED_HORIZONTALLY |
                Wnck.WindowState.MAXIMIZED_VERTICALLY |
                Wnck.WindowState.FULLSCREEN)
            for window in screen.get_windows():
                if not window.is_visible_on_workspace(workspace):
                    continue
                if window.get_state() & blocking_states:
                    return True
            return False

        if not HAS_XDOTOOL:
            return False
        try:
            window_ids = subprocess.check_output(
                ["xdotool", "search", "--onlyvisible", "--name", ""],
                stderr=subprocess.DEVNULL, timeout=1).decode().split()
        except subprocess.CalledProcessError:
            return False
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            print(f"Could not check for fullscreen windows: {exc}",
                  file=sys.stderr)
            return True

        for window_id in window_ids:
            try:
                geometry = subprocess.check_output(
                    ["xdotool", "getwindowgeometry", "--shell", window_id],
                    stderr=subprocess.DEVNULL, timeout=1).decode()
            except subprocess.CalledProcessError:
                continue
            except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
                print(f"Could not check window {window_id} geometry: {exc}",
                      file=sys.stderr)
                return True
            values = {}
            for line in geometry.splitlines():
                if "=" in line:
                    key, value = line.split("=", 1)
                    values[key.strip()] = value.strip()
            try:
                width = int(values["WIDTH"])
                height = int(values["HEIGHT"])
            except (KeyError, ValueError):
                continue
            if (width >= self.desk_w - 20
                    and height >= self.desk_h - 60):
                return True
        return False

    def _cancel_aggr_icon_kick(self):
        """Abort an icon kick and restore the King's roaming state."""
        self._aggr_state = "idle"
        self._aggr_icon_cooldown = random.randint(1200, 2400)
        self.squish_x = self._fat_scale
        self.squish_y = self._fat_scale
        self.angle = 0.0
        self.anim = self._aggr_saved_anim
        self.vx = self._aggr_saved_vx
        self.vy = self._aggr_saved_vy
        self.facing = self._aggr_saved_facing

    def _start_aggr_icon_kick(self):
        """Select a desktop shortcut and interrupt roaming for an icon kick."""
        if self._aggr_fullscreen_window_present():
            self._aggr_icon_cooldown = random.randint(1200, 2400)
            return False
        icons = self._get_desktop_icons()
        if not icons:
            self._aggr_icon_cooldown = random.randint(1200, 2400)
            return False

        weights = [
            1.5 if "harkinian" in
            f"{name} {os.path.basename(path)}".casefold() else 1.0
            for path, _, _, name in icons
        ]
        (self._aggr_icon_path, self._aggr_icon_x, self._aggr_icon_y,
         _) = random.choices(icons, weights=weights, k=1)[0]
        king_w = BASE_W * self._fat_scale
        king_h = BASE_H * self._fat_scale
        icon_left = self._aggr_icon_x
        icon_right = icon_left + self._AGGR_ICON_ITEM_W
        icon_top = self._aggr_icon_y
        icon_bottom = icon_top + self._AGGR_ICON_ITEM_H
        icon_center_y = (icon_top + icon_bottom) / 2

        approaches = []
        for side in (-1, 1):
            if side < 0:
                target_x = icon_left - self._AGGR_ICON_GAP - king_w
            else:
                target_x = icon_right + self._AGGR_ICON_GAP
            target_y = icon_center_y - king_h / 2
            target_x = max(0.0, min(float(self.desk_w) - king_w, target_x))
            target_y = max(0.0, min(float(self.desk_h) - king_h, target_y))

            if side < 0:
                clear_of_icon = target_x + king_w <= icon_left - self._AGGR_ICON_GAP
            else:
                clear_of_icon = target_x >= icon_right + self._AGGR_ICON_GAP
            if clear_of_icon:
                distance = math.hypot(target_x - self.x, target_y - self.y)
                approaches.append((distance, side, target_x, target_y))

        if approaches:
            _, self._aggr_icon_side, self._aggr_icon_king_x, \
                self._aggr_icon_king_y = min(approaches)
        else:
            # If the icon is flush to an edge, use the closest clamped side.
            side = -1 if self.x + king_w / 2 <= icon_left + self._AGGR_ICON_ITEM_W / 2 else 1
            self._aggr_icon_side = side
            self._aggr_icon_king_x = max(
                0.0, min(float(self.desk_w) - king_w,
                         icon_left - king_w - self._AGGR_ICON_GAP
                         if side < 0 else icon_right + self._AGGR_ICON_GAP))
            self._aggr_icon_king_y = max(
                0.0, min(float(self.desk_h) - king_h, icon_center_y - king_h / 2))
        self._aggr_icon_cooldown = random.randint(3600, 7200)
        self._aggr_icon_phase = "walk"
        self._aggr_icon_tick = 0
        self._aggr_state = "icon_kick"
        self._aggr_saved_anim = self.anim
        self._aggr_saved_vx = self.vx
        self._aggr_saved_vy = self.vy
        self._aggr_saved_facing = self.facing
        self._eating = False
        self._tickle_active = False
        self._tickle_recovery = False
        return True

    def _launch_aggr_desktop_icon(self):
        """Launch the selected shortcut using its desktop-entry definition."""
        if not self._aggr_icon_path:
            return
        app_info = Gio.DesktopAppInfo.new_from_filename(self._aggr_icon_path)
        if app_info is None:
            print(f"Could not load desktop shortcut {self._aggr_icon_path}",
                  file=sys.stderr)
            return
        try:
            app_info.launch([], None)
        except GLib.Error as exc:
            print(f"Could not launch desktop shortcut "
                  f"{self._aggr_icon_path}: {exc}", file=sys.stderr)

    def _tick_aggr_icon_kick(self):
        """Walk to, stare at, kick, and launch the selected desktop shortcut."""
        t = self._aggr_icon_tick
        self._aggr_icon_tick += 1
        launch_tick = self._AGGR_BOOT_TICKS // 2
        if (self.tick % 30 == 0
                or (self._aggr_icon_phase == "boot" and t == launch_tick)):
            if self._aggr_fullscreen_window_present():
                self._cancel_aggr_icon_kick()
                return

        if self._aggr_icon_phase == "walk":
            # Approach the nearest clear side using the King's fat-scaled size.
            target_x = self._aggr_icon_king_x
            target_y = self._aggr_icon_king_y
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.hypot(dx, dy)
            if abs(dx) > 2:
                self.facing = 1 if dx > 0 else -1
            if distance > self._AGGR_ICON_WALK_SPEED:
                ratio = self._AGGR_ICON_WALK_SPEED / distance
                self.x += dx * ratio
                self.y += dy * ratio
                self.squish_x = (1.0 + 0.08 * math.sin(t * 0.35)) * self._fat_scale
                self.squish_y = (1.0 - 0.08 * math.sin(t * 0.35)) * self._fat_scale
                self.angle = 4 * math.sin(t * 0.3)
                return

            self.x = target_x
            self.y = target_y
            self.facing = -self._aggr_icon_side
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self.angle = 0.0
            self._aggr_icon_phase = "stare"
            self._aggr_icon_tick = 0
            self._play_sfx_nonblocking(HMM_SFX)
            return

        if self._aggr_icon_phase == "stare":
            if t >= self._AGGR_ICON_STARE_TICKS:
                self._aggr_icon_phase = "windup"
                self._aggr_icon_tick = 0
            return

        if self._aggr_icon_phase == "windup":
            p = min(1.0, t / self._AGGR_WINDUP_TICKS)
            lean = -30 * math.sin(p * math.pi)
            self.angle = lean * self.facing
            self.squish_x = (1.0 - 0.15 * math.sin(p * math.pi)) * self._fat_scale
            self.squish_y = (1.0 + 0.20 * math.sin(p * math.pi)) * self._fat_scale
            if t >= self._AGGR_WINDUP_TICKS:
                self._aggr_icon_phase = "boot"
                self._aggr_icon_tick = 0
            return

        if self._aggr_icon_phase == "boot":
            p = min(1.0, t / self._AGGR_BOOT_TICKS)
            self.angle = 55 * p * self.facing
            self.squish_x = (1.0 + 0.5 * math.sin(p * math.pi)) * self._fat_scale
            self.squish_y = (1.0 - 0.4 * math.sin(p * math.pi)) * self._fat_scale
            self.x += self.facing * 12 * math.sin(p * math.pi)
            self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))
            if t == self._AGGR_BOOT_TICKS // 2:
                self._play_sfx_nonblocking(HIT_SFX)
                self._launch_aggr_desktop_icon()
            if t >= self._AGGR_BOOT_TICKS:
                self._aggr_icon_phase = "recover"
                self._aggr_icon_tick = 0
            return

        if self._aggr_icon_phase == "recover":
            p = min(1.0, t / self._AGGR_RECOVER_TICKS)
            damp = (1.0 - p) ** 2
            self.angle = 20 * math.sin(p * math.pi * 3) * damp * self.facing
            self.squish_x = (1.0 + 0.12 * math.cos(p * math.pi * 4) * damp) * self._fat_scale
            self.squish_y = (1.0 - 0.12 * math.cos(p * math.pi * 4) * damp) * self._fat_scale
            if t >= self._AGGR_RECOVER_TICKS:
                self._aggr_icon_phase = "laugh"
                self._aggr_icon_tick = 0
                self._stop_voice()
                self._play_sfx_nonblocking(LAUGH_SFX)
            return

        if self._aggr_icon_phase == "laugh":
            belly = math.sin((t % 30) / 30.0 * 2 * math.pi)
            self.squish_x = (1.0 + 0.35 * max(0, belly)) * self._fat_scale
            self.squish_y = (1.0 - 0.22 * max(0, belly)) * self._fat_scale
            self.angle = -12 * math.sin(t * 0.12)
            self.x -= self.facing * 0.8
            self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))
            if t >= self._AGGR_LAUGH_TICKS:
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
                self.angle = 0.0
                self._aggr_state = "idle"
                self._aggr_cooldown = self._AGGR_COOLDOWN_TICKS
                self.anim = self._aggr_saved_anim
                self.vx = self._aggr_saved_vx
                self.vy = self._aggr_saved_vy
                self.facing = self._aggr_saved_facing

    def _tick_aggressive(self):
        """Called from _tick every frame when aggressive mode is active."""
        if self._aggr_icon_cooldown > 0:
            self._aggr_icon_cooldown -= 1

        if self._aggr_state == "idle":
            if self._aggr_icon_cooldown <= 0 and self._start_aggr_icon_kick():
                return
            if self._aggr_cooldown > 0:
                self._aggr_cooldown -= 1
            else:
                self._start_aggr_hunt()

        elif self._aggr_state == "icon_kick":
            self._tick_aggr_icon_kick()

        elif self._aggr_state == "walk":
            self._tick_aggr_walk_with_tracking()

        elif self._aggr_state == "indignant":
            self._tick_aggr_indignant()

        elif self._aggr_state == "kick":
            self._tick_aggr_kick()

        elif self._aggr_state == "laugh":
            self._tick_aggr_laugh()

    def _tick_aggr_walk_with_tracking(self):
        """Wrapper around _tick_aggr_walk that also detects if the target window moved."""
        # Decay the move-event counter over time so old moves fade out
        self._aggr_move_decay -= 1
        if self._aggr_move_decay <= 0:
            self._aggr_move_decay = self._AGGR_MOVE_DECAY_TICKS
            if self._aggr_move_events > 0:
                self._aggr_move_events -= 1

        # Poll the target window's current button position.
        # We do this every ~10 ticks to avoid xdotool spam.
        if self._aggr_tick % 10 == 0 and self._aggr_window_id is not None:
            pos = self._aggr_get_target_btn()
            if pos is None:
                # Window disappeared while we were walking — abort, go idle
                self._aggr_state    = "idle"
                self._aggr_cooldown = self._AGGR_COOLDOWN_TICKS // 2
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
                self.angle    = 0.0
                return
            new_bx, new_by = pos
            moved = math.hypot(new_bx - self._aggr_last_btn_x,
                               new_by - self._aggr_last_btn_y)
            if moved >= self._aggr_move_threshold:
                # Target window moved — update destination
                self._aggr_target_x   = new_bx
                self._aggr_target_y   = new_by
                self._aggr_last_btn_x = new_bx
                self._aggr_last_btn_y = new_by
                self._aggr_move_events = min(
                    self._aggr_move_events + 1, self._AGGR_TANTRUM_THRESHOLD + 2)

                if self._aggr_move_events >= self._AGGR_TANTRUM_THRESHOLD:
                    # Window keeps moving — enter/stay-in tantrum
                    if not self._aggr_tantrum_active:
                        self._aggr_tantrum_active = True
                        self._aggr_tantrum_tick   = 0
                        # Immediate first scream
                        self._play_sfx_nonblocking(GOODBYE_CLIP)
                else:
                    # First or second move — brief indignant reaction then re-walk
                    self._aggr_state          = "indignant"
                    self._aggr_indignant_tick = 0
                    self._play_sfx_nonblocking(GOODBYE_CLIP)
                    return   # don't walk this tick
            else:
                self._aggr_last_btn_x = new_bx
                self._aggr_last_btn_y = new_by

        # Tantrum spam: while tantrum is active and we're still walking, spam OAH
        if self._aggr_tantrum_active:
            self._aggr_tantrum_tick += 1
            if self._aggr_tantrum_tick % self._AGGR_TANTRUM_OAH_INTERVAL == 0:
                self._play_sfx_nonblocking(GOODBYE_CLIP)
            # Tantrum anim: shake harder while walking
            t = self._aggr_tick
            self.squish_x = (1.0 + 0.22 * math.sin(t * 0.75)) * self._fat_scale
            self.squish_y = (1.0 - 0.22 * math.sin(t * 0.75)) * self._fat_scale
            self.angle    = 14 * math.sin(t * 0.55)
            # Still advance toward target (but do movement manually here)
            target_king_x = max(0.0, min(float(self.desk_w - BASE_W),
                                          self._aggr_target_x - BASE_W * 0.55))
            target_king_y = max(0.0, min(float(self.desk_h - BASE_H),
                                          self._aggr_target_y - BASE_H * 0.55))
            dx = target_king_x - self.x
            dy = target_king_y - self.y
            dist = math.hypot(dx, dy)
            if abs(dx) > 2:
                self.facing = 1 if dx > 0 else -1
            if dist > 8:
                WALK_SPEED = 7
                ratio = WALK_SPEED / dist
                self.x += dx * ratio
                self.y += dy * ratio
            else:
                # Arrived — transition to kick even in tantrum
                self._aggr_tantrum_active = False
                self.x = target_king_x
                self.y = target_king_y
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
                self.angle    = 0.0
                self._aggr_state      = "kick"
                self._aggr_tick       = 0
                self._aggr_kick_phase = "windup"
                self._aggr_kick_tick  = 0
                self._stop_voice()
                self._play_sfx_nonblocking(ENOUGH_SFX)
            self._aggr_tick += 1
            return

        self._tick_aggr_walk()

    def _tick_aggr_indignant(self):
        """Brief indignant reaction when the target window is moved mid-walk.

        The King huffs, plays king-oah.mp3, then resumes walking toward
        the (now-updated) target position.
        """
        t = self._aggr_indignant_tick
        self._aggr_indignant_tick += 1
        p = t / self._AGGR_INDIGNANT_TICKS

        # Quick angry shudder: lean + squish, peaks at mid-point then settles
        if p < 0.35:
            lp = p / 0.35
            self.angle    = 25 * math.sin(lp * math.pi * 4) * (1.0 - lp * 0.5)
            self.squish_x = (1.0 + 0.28 * math.sin(lp * math.pi * 5)) * self._fat_scale
            self.squish_y = (1.0 - 0.20 * math.sin(lp * math.pi * 5)) * self._fat_scale
        elif p < 0.70:
            lp = (p - 0.35) / 0.35
            # Puffed-up indignant stare (he's appalled)
            scale = 1.0 + 0.20 * math.sin(lp * math.pi)
            self.squish_x = scale * self._fat_scale
            self.squish_y = (2.0 - scale) * self._fat_scale
            self.angle    = 12 * math.sin(lp * math.pi * 3)
        else:
            lp = (p - 0.70) / 0.30
            damp = (1.0 - lp) ** 2
            self.angle    = 10 * math.sin(lp * math.pi * 2) * damp
            self.squish_x = (1.0 + 0.08 * math.cos(lp * math.pi * 3) * damp) * self._fat_scale
            self.squish_y = (1.0 - 0.08 * math.cos(lp * math.pi * 3) * damp) * self._fat_scale

        if t >= self._AGGR_INDIGNANT_TICKS:
            # Done huffing — resume walk toward the updated target
            self.angle    = 0.0
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self._aggr_state = "walk"
            # Reset aggr_tick so the walk animation phase counter restarts cleanly
            self._aggr_tick  = 0

    def _tick_aggr_walk(self):
        """Walk briskly toward the X button position."""
        t = self._aggr_tick
        self._aggr_tick += 1

        # Target is the window's X button; King should arrive with his foot
        # roughly there.  We aim for a spot slightly left/right of the button
        # depending on which side the King is coming from.
        target_king_x = self._aggr_target_x - BASE_W * 0.55
        target_king_y = self._aggr_target_y - BASE_H * 0.55

        # Clamp so King stays on screen
        target_king_x = max(0.0, min(float(self.desk_w - BASE_W), target_king_x))
        target_king_y = max(0.0, min(float(self.desk_h - BASE_H), target_king_y))

        dx = target_king_x - self.x
        dy = target_king_y - self.y
        dist = math.hypot(dx, dy)

        # Face toward target
        if abs(dx) > 2:
            self.facing = 1 if dx > 0 else -1

        if dist > 8:
            WALK_SPEED = 7
            ratio = WALK_SPEED / dist
            self.x += dx * ratio
            self.y += dy * ratio
            # Brisk marching squish
            self.squish_x = (1.0 + 0.15 * math.sin(t * 0.55)) * self._fat_scale
            self.squish_y = (1.0 - 0.15 * math.sin(t * 0.55)) * self._fat_scale
            self.angle    = 8 * math.sin(t * 0.45)
        else:
            # Arrived — play "Enough!" and transition to kick
            self.x = target_king_x
            self.y = target_king_y
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self.angle    = 0.0
            self._aggr_state     = "kick"
            self._aggr_tick      = 0
            self._aggr_kick_phase = "windup"
            self._aggr_kick_tick  = 0
            self._stop_voice()
            self._play_sfx_nonblocking(ENOUGH_SFX)

    def _tick_aggr_kick(self):
        """Kick animation: windup → boot (close window + hit.mp3) → recover."""
        t = self._aggr_kick_tick
        self._aggr_kick_tick += 1

        phase = self._aggr_kick_phase

        if phase == "windup":
            # King leans dramatically backward like he's about to deliver justice
            p = t / self._AGGR_WINDUP_TICKS
            # Lean back (angle away from facing direction), scrunch down slightly
            lean = -30 * math.sin(p * math.pi)           # arcs back then starts forward
            self.angle    = lean * self.facing
            self.squish_x = (1.0 - 0.15 * math.sin(p * math.pi)) * self._fat_scale
            self.squish_y = (1.0 + 0.20 * math.sin(p * math.pi)) * self._fat_scale
            if t >= self._AGGR_WINDUP_TICKS:
                self._aggr_kick_phase = "boot"
                self._aggr_kick_tick  = 0

        elif phase == "boot":
            # THE KICK — fast forward lunge, then snap
            p = t / self._AGGR_BOOT_TICKS
            # Lunge forward (toward target) with a snappy squish
            kick_lean   = 55 * p * self.facing           # snaps hard forward
            stretch_x   = 1.0 + 0.5 * math.sin(p * math.pi)
            stretch_y   = 1.0 - 0.4 * math.sin(p * math.pi)
            self.angle    = kick_lean
            self.squish_x = stretch_x * self._fat_scale
            self.squish_y = stretch_y * self._fat_scale
            # Lunge the King forward a bit
            self.x += self.facing * 12 * math.sin(p * math.pi)
            self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))

            if t == self._AGGR_BOOT_TICKS // 2:
                # Impact frame — close the window and play hit.mp3
                self._play_sfx_nonblocking(HIT_SFX)
                if self._aggr_window_id is not None:
                    # Run in a thread so the GTK loop isn't blocked
                    xid = self._aggr_window_id
                    threading.Thread(target=self._aggr_close_window,
                                     args=(xid,), daemon=True).start()
                    self._aggr_window_id = None

            if t >= self._AGGR_BOOT_TICKS:
                self._aggr_kick_phase = "recover"
                self._aggr_kick_tick  = 0

        elif phase == "recover":
            # Spring back to upright with a smug little wobble
            p = t / self._AGGR_RECOVER_TICKS
            damp = (1.0 - p) ** 2
            self.angle    = 20 * math.sin(p * math.pi * 3) * damp * self.facing
            self.squish_x = (1.0 + 0.12 * math.cos(p * math.pi * 4) * damp) * self._fat_scale
            self.squish_y = (1.0 - 0.12 * math.cos(p * math.pi * 4) * damp) * self._fat_scale
            if t >= self._AGGR_RECOVER_TICKS:
                self.angle    = 0.0
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
                self._aggr_state = "laugh"
                self._aggr_tick  = 0
                # Play the laugh clip
                self._stop_voice()
                self._play_sfx_nonblocking(LAUGH_SFX)

    def _tick_aggr_laugh(self):
        """Victorious laugh animation — belly-wobble gloat."""
        t = self._aggr_tick
        self._aggr_tick += 1

        # Laugh: rhythmic big belly shakes, occasional lean-back royalty energy
        laugh_cycle = t % 30
        p = laugh_cycle / 30.0
        # Big belly bounce — wide and short on the "HA" beat
        belly = math.sin(p * 2 * math.pi)
        self.squish_x = (1.0 + 0.35 * max(0, belly)) * self._fat_scale
        self.squish_y = (1.0 - 0.22 * max(0, belly)) * self._fat_scale
        # Slight lean-back swagger
        self.angle    = -12 * math.sin(t * 0.12)
        # Drift backward slightly (away from the scene of the crime)
        self.x -= self.facing * 0.8
        self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))

        if t >= self._AGGR_LAUGH_TICKS:
            # All done — resume normal roaming
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self.angle    = 0.0
            self._aggr_state    = "idle"
            self._aggr_cooldown = self._AGGR_COOLDOWN_TICKS
            self.anim = self._aggr_saved_anim
            self.vx   = self._aggr_saved_vx
            self.vy   = self._aggr_saved_vy
            self._pick_new_behaviour()

    def _quit(self, *_):
        """Trigger death animation; audio + actual quit fire at its end."""
        if self._dying:
            return
        self._dying   = True
        self._die_tick = 0
        self._clear_shop_items()
        self._stop_sponge_scrub()
        if self._sponge_mode:
            self._sponge_mode = False
            self._sponge_win.hide()

    def _maybe_speak(self):
        """Called periodically; randomly picks and plays a voice line."""
        if not VOICE_LINES:
            return
        if not self._audio_playing and random.random() < VOICE_CHANCE:
            self._play_voice(random.choice(VOICE_LINES))

    # ── Tray ──────────────────────────────────────────────────────────────────
    def _build_tray(self):
        if HAS_INDICATOR:
            from gi.repository import AppIndicator3
            self.indicator = AppIndicator3.Indicator.new(
                "king-harkinian-pet", PNG_PATH,
                AppIndicator3.IndicatorCategory.APPLICATION_STATUS)
            self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
            self._tray_menu_indicator = self._make_tray_menu()
            self.indicator.set_menu(self._tray_menu_indicator)
        else:
            self.tray = Gtk.StatusIcon.new_from_file(PNG_PATH)
            self.tray.set_tooltip_text("King Harkinian – right-click to control")
            self.tray.connect("popup-menu", self._tray_popup)

    def _make_tray_menu(self):
        """Build (or rebuild) the tray context menu."""
        menu = Gtk.Menu()

        toggle_item = Gtk.MenuItem(label="Toggle King Harkinian")
        toggle_item.connect("activate", self._toggle)
        menu.append(toggle_item)

        speak_item = Gtk.MenuItem(label="Speak!")
        speak_item.connect("activate",
                           lambda *_: self._play_voice(random.choice(VOICE_LINES)) if VOICE_LINES else None)
        menu.append(speak_item)

        # Aggressive Mode toggle (disabled if neither wnck nor xdotool available)
        aggr_avail = HAS_WNCK or HAS_XDOTOOL
        aggr_label = ("☠ Aggressive Mode: ON" if self._aggressive_mode
                      else "☠ Aggressive Mode: OFF")
        if not aggr_avail:
            aggr_label += " (needs python3-wnck or xdotool)"
        self._aggr_menu_item = Gtk.MenuItem(label=aggr_label)
        self._aggr_menu_item.set_sensitive(aggr_avail)
        self._aggr_menu_item.connect("activate", self._toggle_aggressive_mode)
        menu.append(self._aggr_menu_item)

        shitting_label = ("💩 Desktop Shitting: ON" if self._shitting_enabled
                          else "💩 Desktop Shitting: OFF")
        shitting_item = Gtk.MenuItem(label=shitting_label)
        shitting_item.connect("activate", self._toggle_desktop_shitting)
        menu.append(shitting_item)

        sep = Gtk.SeparatorMenuItem()
        menu.append(sep)

        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", self._quit)
        menu.append(quit_item)

        menu.show_all()
        return menu

    def _refresh_tray_menu(self):
        """Rebuild and re-attach the tray menu so the label reflects current state."""
        if HAS_INDICATOR:
            self._tray_menu_indicator = self._make_tray_menu()
            self.indicator.set_menu(self._tray_menu_indicator)
        # StatusIcon menus are built fresh on each popup, nothing to do here.

    def _tray_popup(self, icon, button, time):
        menu = self._make_tray_menu()
        menu.popup(None, None, None, None, button, time)

    def _toggle_aggressive_mode(self, *_):
        if not (HAS_WNCK or HAS_XDOTOOL):
            return
        self._aggressive_mode = not self._aggressive_mode
        if self._aggressive_mode:
            # Start the cooldown so the first hunt fires after ~15 s
            self._aggr_cooldown = self._AGGR_COOLDOWN_TICKS
            self._aggr_state    = "idle"
        else:
            # Abort any in-progress execution
            self._aggr_state = "idle"
        self._refresh_tray_menu()

    def _toggle_desktop_shitting(self, *_):
        self._shitting_enabled = not self._shitting_enabled
        if not self._shitting_enabled:
            self._defecation_pending = False
            self._defecation_due_at = None
            if self._defecating:
                self._defecating = False
                self.anim = self._defecation_saved_anim
                self.vx = self._defecation_saved_vx
                self.vy = self._defecation_saved_vy
                self.facing = self._defecation_saved_facing
                self.angle = 0.0
                self.squish_x = self._fat_scale
                self.squish_y = self._fat_scale
            if self._sponge_mode:
                self._toggle_sponge_mode()
            self.sponge_btn_win.hide()
        elif self._sponge_pixbuf is not None:
            self.sponge_btn_win.show_all()
        self._refresh_tray_menu()

    def _toggle(self, *_):
        if self.win.get_visible():
            self.win.hide()
        else:
            self.win.show_all()

    # ── Alpha hit-testing ─────────────────────────────────────────────────────
    @staticmethod
    def _build_alpha_map(pixbuf):
        """Extract a flat bytearray of alpha values from a pixbuf.

        GdkPixbuf stores pixels as contiguous rows of (n_channels) bytes each.
        Rows are padded to `rowstride` bytes, which may be wider than
        width * n_channels — we must skip the padding on every row.
        If the pixbuf has no alpha channel every pixel is treated as opaque.
        """
        has_alpha  = pixbuf.get_has_alpha()
        n_channels = pixbuf.get_n_channels()   # 3 (RGB) or 4 (RGBA)
        rowstride  = pixbuf.get_rowstride()
        width      = pixbuf.get_width()
        height     = pixbuf.get_height()
        raw        = pixbuf.get_pixels()       # bytes / bytearray

        if not has_alpha:
            # No alpha channel → every pixel is fully opaque
            return bytearray(b'\xff' * (width * height))

        alpha_ch = n_channels - 1              # alpha is always the last channel
        out = bytearray(width * height)
        for y in range(height):
            row_start = y * rowstride
            for x in range(width):
                out[y * width + x] = raw[row_start + x * n_channels + alpha_ch]
        return out

    def _cursor_on_sprite(self, screen_x, screen_y):
        """Return True if (screen_x, screen_y) lands on an opaque sprite pixel.

        Takes squish/facing into account so the hit-map scales with the King's
        current visual size — but ignores rotation (close enough for tickle
        detection and avoids the trig overhead every motion event).
        """
        # Effective rendered size (may differ from BASE_W/H when squished)
        eff_w = max(1, int(BASE_W * abs(self.squish_x)))
        eff_h = max(1, int(BASE_H * abs(self.squish_y)))

        # self.x / self.y is the top-left of the *image* (not the canvas).
        local_x = screen_x - int(self.x)
        local_y = screen_y - int(self.y)

        if not (0 <= local_x < eff_w and 0 <= local_y < eff_h):
            return False   # outside bounding box entirely

        # Account for horizontal flip (facing == -1)
        if self.facing == -1:
            local_x = eff_w - 1 - local_x

        # Map rendered pixel → original sprite pixel
        src_x = int(local_x * self._alpha_w / eff_w)
        src_y = int(local_y * self._alpha_h / eff_h)

        # Clamp (shouldn't be needed but rounding can nudge us 1px over)
        src_x = min(src_x, self._alpha_w  - 1)
        src_y = min(src_y, self._alpha_h - 1)

        alpha = self._alpha_map[src_y * self._alpha_w + src_x]
        return alpha > self._ALPHA_THRESHOLD

    # ── Tickle detection ──────────────────────────────────────────────────────
    def _on_king_motion(self, widget, event):
        """Track cursor velocity over the King sprite; detect rapid rubbing."""
        # Don't interfere with eating/dying/hit mode
        if (self._dying or self._eating or self._hit_mode
                or self._sponge_mode):
            return

        cx = event.x_root
        cy = event.y_root

        # Only count motion that lands on an opaque sprite pixel —
        # rubbing the transparent corners shouldn't tickle anyone 👑
        if not self._cursor_on_sprite(int(cx), int(cy)):
            self._last_cursor_x = cx
            self._last_cursor_y = cy
            return

        if self._last_cursor_x == -9999.0:
            self._last_cursor_x = cx
            self._last_cursor_y = cy
            return

        dvx = cx - self._last_cursor_x
        dvy = cy - self._last_cursor_y
        speed = math.hypot(dvx, dvy)

        # Only care about fast swipes
        if speed >= self._TICKLE_MIN_SPEED:
            # Direction reversal on X axis (dominant axis for rubbing)
            if self._cursor_vx_prev != 0 and math.copysign(1, dvx) != math.copysign(1, self._cursor_vx_prev):
                self._cursor_reversals = min(self._cursor_reversals + 1,
                                             self._TICKLE_REV_NEEDED + 3)
                self._reversal_decay = self._TICKLE_STOP_TICKS   # reset idle timer
            self._cursor_vx_prev = dvx

        self._last_cursor_x = cx
        self._last_cursor_y = cy

        # Trigger tickle if threshold met
        if (self._cursor_reversals >= self._TICKLE_REV_NEEDED
                and not self._tickle_active
                and not self._tickle_recovery):
            self._start_tickle()

    def _start_tickle(self):
        self._tickle_active    = True
        self._tickle_recovery  = False
        self._tickle_tick      = 0
        self._saved_anim_tickle = self.anim
        self._saved_vx_tickle   = self.vx
        self._saved_vy_tickle   = self.vy
        # Cut off any voice line that was playing so the tickle scream interrupts it
        self._stop_voice()
        # First scream immediately, then let _tick_tickle spam more
        self._play_sfx_nonblocking(GOODBYE_CLIP)

    def _stop_tickle(self):
        """Transition from active tickle → recovery jiggle."""
        self._tickle_active    = False
        self._tickle_recovery  = True
        self._tickle_recovery_t = 0
        self._cursor_reversals  = 0
        self._cursor_vx_prev    = 0.0

    def _tick_tickle(self):
        """Called from _tick when tickle is active."""
        t = self._tickle_tick
        self._tickle_tick += 1

        # Decay reversal idle timer; stop if cursor has calmed down
        self._reversal_decay -= 1
        if self._reversal_decay <= 0:
            self._cursor_reversals = max(0, self._cursor_reversals - 1)
        if self._cursor_reversals < 2 and t > 10:
            self._stop_tickle()
            return

        # Spam king-oah every ~18 frames (overlapping, non-blocking)
        if t % 18 == 0:
            self._play_sfx_nonblocking(GOODBYE_CLIP)

        # Wild squirming animation: rapid alternating lean + squish + bounce
        phase = t * 0.55
        lean_amp  = 22 + 10 * math.sin(t * 0.08)   # lean gets wilder over time
        squish_f  = 0.28 + 0.10 * abs(math.sin(t * 0.06))

        self.angle    = lean_amp * math.sin(phase)
        self.squish_x = (1.0 + squish_f * math.cos(phase * 1.3)) * self._fat_scale
        self.squish_y = (1.0 - squish_f * math.cos(phase * 1.3)) * self._fat_scale

        # Micro-jitter position so he wriggles in place
        self.x += 5 * math.sin(t * 1.7)
        self.y += 3 * math.sin(t * 2.1 + 1.0)
        # Keep on screen
        self.x = max(0.0, min(float(self.desk_w - BASE_W), self.x))
        self.y = max(0.0, min(float(self.desk_h - BASE_H), self.y))

    def _tick_tickle_recovery(self):
        """Brief dignity-restoration jiggle after tickling stops."""
        t = self._tickle_recovery_t
        self._tickle_recovery_t += 1

        RECOVERY_DUR = 40
        if t >= RECOVERY_DUR:
            # All done — snap back to normal
            self.angle    = 0.0
            self.squish_x = self._fat_scale
            self.squish_y = self._fat_scale
            self._tickle_recovery = False
            self.anim = self._saved_anim_tickle
            self.vx   = self._saved_vx_tickle
            self.vy   = self._saved_vy_tickle
            return

        # Exponentially damped wobble — like he's shaking it off
        p = t / RECOVERY_DUR
        damp = (1.0 - p) ** 2
        self.angle    = 18 * math.sin(t * 0.45) * damp
        self.squish_x = (1.0 + 0.18 * math.cos(t * 0.55) * damp) * self._fat_scale
        self.squish_y = (1.0 - 0.18 * math.cos(t * 0.55) * damp) * self._fat_scale

    def _on_click(self, widget, event):
        if event.button == 1:   # left-click → speak immediately
            self._play_voice(random.choice(VOICE_LINES)) if VOICE_LINES else None
        elif event.button == 3: # right-click → quit
            if self._shop_rope is None:
                self._quit()

    # ── Behaviour scheduler ───────────────────────────────────────────────────
    BEHAVIOURS = [
        ("walk",      120),
        ("bounce",     90),
        ("spin",       60),
        ("squish",     80),
        ("shake",      50),
        ("zoom",       70),
        ("tilt",       100),  # slow seasick rocking side to side
        ("stomp",       60),  # rapid vertical pounding like he's throwing a tantrum
        ("panic",       80),  # erratic zigzag sprinting, very fast
        ("nod",         70),  # enthusiastic vertical squash-and-stretch
        ("moonwalk",    90),  # slides backwards while facing forwards
        ("vibrate",     45),  # extremely fast tiny jitter like a broken appliance
        ("warp",        75),  # VHS bad-tape horizontal/vertical distortion flicker
        ("chalice",     90),  # leans forward and looms large — presenting the chalice
        ("flatline",   100),  # squashes pancake-flat and creeps along the ground
        ("dizzy",       80),  # figure-8 wobble like he got bonked on the head
        ("creep",      110),  # freezes then SNAPS to a new spot like low-budget horror
        ("glitch",      55),  # corrupted CD-i data — random scale/angle snaps
        ("royalwave",   80),  # grows tall and regal then wobbles side to side blessing the crowd
        ("teleport",    60),  # vanishes and reappears across the screen like a broken powerpoint
        ("stretch",     90),  # gets incredibly tall and thin then snaps back to normal
        ("helicopter",  70),  # spins while drifting sideways like a very confused king
        ("hiccup",      75),  # random sharp jolts like he's absolutely hammered at dinner
        ("microwave",   65),  # rotates slowly while pulsing in size like he's being reheated
    ]

    def _pick_new_behaviour(self):
        name, duration = random.choice(self.BEHAVIOURS)
        self.anim       = name
        self.anim_timer = duration
        self.angle      = 0.0
        self.bounce_phase = 0.0
        self._creep_frozen = 0          # reset so creep starts with a freeze
        self._glitch_next  = self.tick  # reset so glitch rolls immediately
        if random.random() < 0.3: self.vx *= -1
        if random.random() < 0.3: self.vy *= -1

    # ── Main tick ─────────────────────────────────────────────────────────────
    def _tick(self):
        if self._dying:
            self._tick_death()
            return True

        self.tick += 1
        self._tick_shop_items()
        self._poll_spacebar_release()
        self._poll_shop_rope_anchor()

        # Redraw Hit Mode button if active (for pulse animation)
        if self._hit_mode:
            self.hit_btn_win.queue_draw()
        if self._sponge_mode:
            self.sponge_btn_win.queue_draw()
        # Redraw score window every tick so the pulse animation runs smoothly
        if self._score_win.get_visible():
            self._score_win.queue_draw()

        # Poll global pointer for fist tracking when in Hit Mode.
        # hit_detect=False: only update fist position/rotation, no swipe detection —
        # that runs exclusively from the motion event so hits aren't counted twice.
        if self._hit_mode:
            disp = Gdk.Display.get_default()
            seat = disp.get_default_seat()
            ptr  = seat.get_pointer()
            scr, px, py = ptr.get_position()
            self._update_fist(float(px), float(py), hit_detect=False)

        if self._sponge_mode:
            disp = Gdk.Display.get_default()
            seat = disp.get_default_seat()
            ptr = seat.get_pointer()
            scr, px, py = ptr.get_position()
            self._update_sponge_cursor(float(px), float(py))

        # Update food drag position by polling the global pointer
        if self._food_dragging:
            disp = Gdk.Display.get_default()
            seat = disp.get_default_seat()
            ptr  = seat.get_pointer()
            scr, px, py = ptr.get_position()
            nx = px - FOOD_DISPLAY_SIZE // 2
            ny = py - FOOD_DISPLAY_SIZE // 2
            if nx != self._food_drag_x or ny != self._food_drag_y:
                self._food_drag_x = nx
                self._food_drag_y = ny
                self.food_win.move(nx, ny)

        # Tick food particles every frame regardless of other state
        if (self._food_particles or self._blood_drops or self._blood_splatters
                or self._shop_rope is not None or self._shop_ash is not None
                or self._shop_blasts or self._shop_burning):
            self._tick_particles()

        if self._shop_burning:
            self._tick_shop_burning()
            self._render()
            return True

        # Explode sequence takes top priority
        if self._exploding:
            self._tick_explode()
            self._render()
            return True

        if self._food_bin_angry:
            self._tick_food_bin_angry()
            self._render()
            return True

        # Hit flight physics takes priority in Hit Mode
        if self._hit_active:
            self._tick_hit_flight()
            self._render()
            return True

        # Indignant recovery after being hit
        if self._hit_recovering:
            self._tick_hit_recovery()
            self._constrain_shop_rope()
            self._render()
            return True

        if self._shop_rope is not None:
            self._tick_shop_rope()
            self._render()
            return True

        if self._eating:
            self._tick_eat_sequence()
            self._render()
            return True

        defecation_due = (
            self._defecation_pending
            and self._defecation_due_at is not None
            and time.monotonic() >= self._defecation_due_at)
        if self._defecating:
            self._tick_defecation()
            self._render()
            return True

        aggr_busy = self._aggressive_mode and self._aggr_state != "idle"
        if (defecation_due and not self._hit_mode and not self._hit_active
                and not self._hit_recovering and not self._exploding
                and not self._tickle_active and not self._tickle_recovery
                and not aggr_busy):
            if self._start_defecation():
                self._tick_defecation()
                self._render()
                return True

        # Tickle is disabled in Hit Mode
        if not self._hit_mode and not self._sponge_mode:
            if self._tickle_active:
                self._tick_tickle()
                self._render()
                return True

            if self._tickle_recovery:
                self._tick_tickle_recovery()
                self._render()
                return True

        # Aggressive Mode — King hunts and executes windows
        # Active states ("walk", "kick", "laugh") take full control of rendering;
        # "idle" just ticks the cooldown counter alongside normal behaviour.
        if self._aggressive_mode:
            if self._aggr_state in ("walk", "kick", "laugh", "indignant",
                                    "icon_kick"):
                self._tick_aggressive()
                self._render()
                return True
            else:
                self._tick_aggressive()   # tick cooldown / trigger hunt silently

        self.anim_timer -= 1
        if self.anim_timer <= 0:
            self._pick_new_behaviour()

        # Voice line timer
        self._voice_counter -= 1
        if self._voice_counter <= 0:
            self._voice_counter = VOICE_CHECK_EVERY + random.randint(-60, 60)
            self._maybe_speak()

        self._update_animation()
        # Apply fatness scale on top of whatever the animation set
        if self._fat_scale != 1.0:
            self.squish_x *= self._fat_scale
            self.squish_y *= self._fat_scale
        self._move()
        self._render()
        return True

    def _tick_death(self):
        # 3-phase death: 0-20 shocked flail, 20-50 spin+shrink, 50-80 fade out
        d = self._die_tick
        self._die_tick += 1

        if d == 0:
            self._start_goodbye()  # fire audio immediately, animation plays over it

        if d < 20:
            self.squish_x   = 1.0 + 0.55 * math.sin(d * 1.9)
            self.squish_y   = 1.0 - 0.55 * math.sin(d * 1.9)
            self.angle      = 30 * math.sin(d * 1.4)
            self._die_alpha = 1.0
            self.x += 9 * math.sin(d * 2.3)
            self.y += 6 * math.sin(d * 1.8)

        elif d < 50:
            p = (d - 20) / 30.0
            scale = 1.0 - 0.85 * p
            self.squish_x   = scale
            self.squish_y   = scale
            self.angle      = (d * 18) % 360
            self._die_alpha = 1.0 - 0.5 * p

        elif d < 80:
            p = (d - 50) / 30.0
            scale = 0.15 - 0.13 * p
            self.squish_x   = max(0.01, scale)
            self.squish_y   = max(0.01, scale)
            self.angle      = (d * 22) % 360
            self._die_alpha = max(0.0, 0.5 - 0.5 * p)

        else:
            # Animation done -- wait for audio to finish, then quit
            self.squish_x   = 0.01
            self.squish_y   = 0.01
            self._die_alpha = 0.0
            self._render()
            t = threading.Thread(target=self._play_goodbye, daemon=True)
            t.start()
            return

        self._render()

    def _update_animation(self):
        t = self.tick
        a = self.anim

        if a == "walk":
            self.squish_x = 1.0 + 0.04 * math.sin(t * 0.25)
            self.squish_y = 1.0 - 0.04 * math.sin(t * 0.25)
            self.angle = 0.0

        elif a == "bounce":
            self.bounce_phase = (t % 30) / 30.0
            if self.bounce_phase < 0.5:
                p = self.bounce_phase * 2
                self.squish_x = 1.0 - 0.25 * math.sin(p * math.pi)
                self.squish_y = 1.0 + 0.25 * math.sin(p * math.pi)
            else:
                p = (self.bounce_phase - 0.5) * 2
                self.squish_x = 1.0 + 0.35 * math.sin(p * math.pi)
                self.squish_y = 1.0 - 0.35 * math.sin(p * math.pi)
            self.angle = 0.0

        elif a == "spin":
            self.angle    = (t * 12) % 360
            self.squish_x = 1.0
            self.squish_y = 1.0

        elif a == "squish":
            freq = 0.18
            self.squish_x = 1.0 + 0.4 * math.sin(t * freq)
            self.squish_y = 1.0 - 0.3 * math.sin(t * freq)
            self.angle = 0.0

        elif a == "shake":
            self.squish_x = 1.0
            self.squish_y = 1.0
            self.angle    = 20 * math.sin(t * 0.6)

        elif a == "zoom":
            scale         = 1.0 + 0.5 * math.sin(t * 0.12)
            self.squish_x = scale
            self.squish_y = scale
            self.angle    = 0.0

        elif a == "tilt":
            # Slow seasick rocking — leans far left and right like he's on a ship
            self.angle    = 35 * math.sin(t * 0.08)
            self.squish_x = 1.0
            self.squish_y = 1.0

        elif a == "stomp":
            # Rapid vertical pounding — squashes hard on the beat like a tantrum
            phase = (t % 10) / 10.0
            impact = math.pow(math.sin(phase * math.pi), 3)  # sharp hit, soft release
            self.squish_x = 1.0 + 0.45 * impact
            self.squish_y = 1.0 - 0.45 * impact
            self.angle    = 0.0

        elif a == "panic":
            # Frantic zigzag — slight lean in travel direction, wobbles wildly
            self.squish_x = 1.0 + 0.06 * math.sin(t * 0.9)
            self.squish_y = 1.0 - 0.06 * math.sin(t * 0.9)
            self.angle    = -12 * math.sin(t * 0.7)  # frantic leaning

        elif a == "nod":
            # Enthusiastic vertical squash — tall-thin, short-wide, tall-thin
            phase = (t % 20) / 20.0
            nod = math.sin(phase * 2 * math.pi)
            self.squish_x = 1.0 - 0.2 * nod
            self.squish_y = 1.0 + 0.3 * nod
            self.angle    = 0.0

        elif a == "moonwalk":
            # Slides in the direction OPPOSITE to facing — cool guy energy
            self.squish_x = 1.0 + 0.03 * math.sin(t * 0.3)
            self.squish_y = 1.0 - 0.03 * math.sin(t * 0.3)
            self.angle    = 0.0

        elif a == "vibrate":
            # Extremely fast tiny jitter — like he touched an electric fence
            self.squish_x = 1.0 + 0.08 * math.sin(t * 2.8)
            self.squish_y = 1.0 - 0.08 * math.sin(t * 2.8)
            self.angle    = 8 * math.sin(t * 3.1)

        elif a == "warp":
            # Bad VHS tape — alternates between squashing wide and squashing tall
            # with a rapid flicker so it looks like corrupted video signal
            warp_phase = (t % 8) / 8.0
            if warp_phase < 0.5:
                warp = math.sin(warp_phase * 2 * math.pi)
                self.squish_x = 1.0 + 0.6 * warp
                self.squish_y = 1.0 - 0.4 * warp
            else:
                warp = math.sin((warp_phase - 0.5) * 2 * math.pi)
                self.squish_x = 1.0 - 0.3 * warp
                self.squish_y = 1.0 + 0.55 * warp
            self.angle = 0.0

        elif a == "chalice":
            # Leans forward and dramatically LOOMS, growing towards the viewer
            # like he's personally shoving the chalice in your face
            phase = (t % 60) / 60.0
            loom  = math.sin(phase * 2 * math.pi)
            scale = 1.0 + 0.55 * max(0.0, loom)   # only grows, snaps back
            self.squish_x = scale
            self.squish_y = scale
            self.angle    = 8 * math.sin(t * 0.07)  # slight proud lean

        elif a == "flatline":
            # Pancakes completely flat to the floor then slowly creeps around
            # like a condemned royal trying to escape under a door
            squash_cycle = (t % 80) / 80.0
            if squash_cycle < 0.15:        # rapid squash-down
                p = squash_cycle / 0.15
                self.squish_y = 1.0 - 0.82 * p
                self.squish_x = 1.0 + 0.7 * p
            elif squash_cycle < 0.85:      # stays flat and creeps
                self.squish_y = 0.18
                self.squish_x = 1.7
            else:                          # pops back up
                p = (squash_cycle - 0.85) / 0.15
                self.squish_y = 0.18 + 0.82 * p
                self.squish_x = 1.7  - 0.7  * p
            self.angle = 0.0

        elif a == "dizzy":
            # Figure-8 shaped wobble on both axes — like he got smacked with a frying pan
            # X wobble and Y wobble are 90° out of phase so it traces an ellipse
            self.angle    = 25 * math.sin(t * 0.11)
            self.squish_x = 1.0 + 0.15 * math.sin(t * 0.22)
            self.squish_y = 1.0 + 0.15 * math.cos(t * 0.22)

        elif a == "creep":
            # Completely still for ~2 seconds, then INSTANTLY snaps several pixels
            # in a random direction — like a low-budget haunted portrait
            self.squish_x = 1.0
            self.squish_y = 1.0
            self.angle    = 0.0
            if self._creep_frozen <= 0:
                self._creep_frozen = random.randint(50, 90)   # freeze duration
            # movement is handled in _move(); just count down here
            self._creep_frozen -= 1

        elif a == "glitch":
            # Corrupted CD-i disc — holds a random distorted pose for a few frames
            # then snaps to a completely different one with no interpolation
            if t >= self._glitch_next:
                self._glitch_sx  = random.uniform(0.4, 1.8)
                self._glitch_sy  = random.uniform(0.4, 1.8)
                self._glitch_ang = random.choice([0, 0, 0, 15, -15, 30, -30, 45, 90, 180])
                self._glitch_next = t + random.randint(3, 12)  # hold for 3-12 frames
            self.squish_x = self._glitch_sx
            self.squish_y = self._glitch_sy
            self.angle    = float(self._glitch_ang)

        elif a == "royalwave":
            # Grows impressively tall and regal, then sways side to side
            # like he's personally blessing the entire kingdom
            phase = (t % 100) / 100.0
            if phase < 0.25:        # rise up majestically
                p = phase / 0.25
                self.squish_y = 1.0 + 0.55 * p
                self.squish_x = 1.0 - 0.20 * p
            elif phase < 0.75:      # sway side to side at full height
                lp = (phase - 0.25) / 0.50
                self.squish_y = 1.55
                self.squish_x = 0.80
                self.angle    = 22 * math.sin(lp * 2 * math.pi * 2.5)
            else:                   # deflate back to normal
                p = (phase - 0.75) / 0.25
                self.squish_y = 1.55 - 0.55 * p
                self.squish_x = 0.80 + 0.20 * p
                self.angle    = 22 * math.sin(p * math.pi) * (1.0 - p)

        elif a == "teleport":
            # Rapidly squashes to nothing, then re-expands at a completely random
            # spot on screen — like a very cheap PowerPoint "appear" effect
            phase = (t % 30) / 30.0
            if phase < 0.30:        # squash down to invisible
                p = phase / 0.30
                self.squish_x = 1.0 + 0.8 * p   # squishes wide before vanishing
                self.squish_y = max(0.02, 1.0 - p)
                self.angle    = 0.0
            elif phase < 0.35:      # TELEPORT — handled in _move()
                self.squish_x = 0.02
                self.squish_y = 0.02
                self.angle    = 0.0
            elif phase < 0.65:      # re-expand with a pop at the new spot
                p = (phase - 0.35) / 0.30
                pop = math.sin(p * math.pi)      # overshoot then settle
                self.squish_x = 0.02 + 1.6 * p - 0.4 * pop
                self.squish_y = 0.02 + 1.4 * p + 0.3 * pop
                self.angle    = 15 * math.sin(p * math.pi * 3) * (1.0 - p)
            else:                   # settle back to normal
                p = (phase - 0.65) / 0.35
                self.squish_x = 1.2 - 0.2 * p
                self.squish_y = 1.3 - 0.3 * p
                self.angle    = 0.0

        elif a == "stretch":
            # Gets FREAKISHLY tall and noodle-thin, wavers like a wet noodle,
            # then suddenly snaps back — deeply unsettling King energy
            phase = (t % 80) / 80.0
            if phase < 0.20:        # rapid stretch upward
                p = phase / 0.20
                self.squish_y = 1.0 + 1.6 * p     # up to 2.6× tall
                self.squish_x = 1.0 - 0.55 * p    # down to 0.45× wide
                self.angle    = 0.0
            elif phase < 0.65:      # noodle-wave at max stretch
                lp = (phase - 0.20) / 0.45
                self.squish_y = 2.6
                self.squish_x = 0.45
                # Sine wave ripple along the height axis (faked via angle oscillation)
                self.angle    = 12 * math.sin(lp * math.pi * 5)
            else:                   # SNAP back
                p = (phase - 0.65) / 0.35
                # Over-corrects (briefly wide+short) then normalises
                bounce = math.exp(-p * 6) * math.cos(p * math.pi * 4)
                self.squish_y = 1.0 + 0.4 * bounce
                self.squish_x = 1.0 - 0.15 * bounce
                self.angle    = 8 * bounce

        elif a == "helicopter":
            # Full 360° spin while drifting horizontally — the King has ascended
            # and is now an autonomous airborne unit
            self.angle    = (t * 15) % 360    # spin fast like rotor blades
            # Scale pulses slightly so it looks like he's bouncing in the air
            self.squish_x = 1.0 + 0.08 * math.sin(t * 0.4)
            self.squish_y = 1.0 - 0.08 * math.sin(t * 0.4)

        elif a == "hiccup":
            # Random sharp jolts upward at irregular intervals — like he drank
            # too much of whatever's in that chalice, which, honestly, fair enough
            # Base idle pose
            self.angle    = 3 * math.sin(t * 0.08)   # gentle sway between hiccups
            self.squish_x = 1.0
            self.squish_y = 1.0
            # Sharp jolt every ~22 ticks with some randomness
            hiccup_phase = t % 22
            if hiccup_phase == 0 and random.random() < 0.70:   # 70% chance each beat
                self._hiccup_active = getattr(self, "_hiccup_active", 0) + 1
            active = getattr(self, "_hiccup_active", 0)
            if active > 0:
                jolt_t = active
                self._hiccup_active -= 1
                # Sharp upward squash
                self.squish_y = 1.0 + 0.55 * math.exp(-jolt_t * 0.4)
                self.squish_x = 1.0 - 0.30 * math.exp(-jolt_t * 0.4)
                self.angle    = 12 * math.sin(jolt_t * 1.8) * math.exp(-jolt_t * 0.3)

        elif a == "microwave":
            # Rotates smoothly and slowly like he's on a microwave turntable
            # while pulsing in and out — DINNER is being prepared
            self.angle    = (t * 2.5) % 360           # slow dignified rotation
            pulse = 1.0 + 0.20 * math.sin(t * 0.22)  # gentle in-out pulse
            self.squish_x = pulse
            self.squish_y = pulse

    def _move(self):
        if self.anim == "spin":
            self.x += self.vx * 0.3
            self.y += self.vy * 0.3
        elif self.anim == "shake":
            self.x += 6 * math.sin(self.tick * 0.8)
        elif self.anim == "stomp":
            self.x += self.vx * 0.1   # pounds almost in place
            self.y += self.vy * 0.1
        elif self.anim == "panic":
            self.x += self.vx * 2.2   # sprints at double speed
            self.y += self.vy * 2.2 + 4 * math.sin(self.tick * 0.5)  # zigzag
        elif self.anim == "tilt":
            self.x += self.vx * 0.4   # dignified slow drift
            self.y += self.vy * 0.4
        elif self.anim == "vibrate":
            self.x += self.vx * 0.15 + 3 * math.sin(self.tick * 3.3)  # rattles on spot
            self.y += self.vy * 0.15 + 3 * math.cos(self.tick * 2.9)
        elif self.anim == "moonwalk":
            self.x -= self.vx          # moves BACKWARDS relative to facing
            self.y += self.vy * 0.3
        elif self.anim == "warp":
            self.x += self.vx * 0.5   # drifts slowly while distorting
            self.y += self.vy * 0.5
        elif self.anim == "chalice":
            self.x += self.vx * 0.2   # barely moves — he's busy looming at YOU
            self.y += self.vy * 0.2
        elif self.anim == "flatline":
            # Only moves while actually flat (mid-cycle)
            cycle = (self.tick % 80) / 80.0
            if 0.15 <= cycle < 0.85:
                self.x += self.vx * 0.8   # creeps along the ground
                self.y += self.vy * 0.3
        elif self.anim == "dizzy":
            self.x += self.vx * 0.35  # stumbles slowly
            self.y += self.vy * 0.35
        elif self.anim == "creep":
            if self._creep_frozen <= 0:
                # Snap! Teleport a chunky random distance
                self.x += random.choice([-1, 1]) * random.randint(40, 120)
                self.y += random.choice([-1, 1]) * random.randint(20, 80)
        elif self.anim == "glitch":
            # Teleports randomly every few frames like corrupted position data
            if self.tick >= self._glitch_next - 1:   # same frame as the re-roll
                self.x += random.choice([-1, 1]) * random.randint(0, 30)
                self.y += random.choice([-1, 1]) * random.randint(0, 20)
        elif self.anim == "royalwave":
            self.x += self.vx * 0.25   # barely moves — he's busy being majestic
            self.y += self.vy * 0.25
        elif self.anim == "teleport":
            phase = (self.tick % 30) / 30.0
            if 0.30 <= phase < 0.35:
                # The teleport frame — snap to a random spot on screen
                self.x = float(random.randint(0, max(0, self.desk_w - BASE_W)))
                self.y = float(random.randint(0, max(0, self.desk_h - BASE_H)))
            # No movement otherwise — the teleport IS the movement
        elif self.anim == "stretch":
            self.x += self.vx * 0.15   # barely drifts while being a noodle
            self.y += self.vy * 0.15
        elif self.anim == "helicopter":
            self.x += self.vx * 1.6    # drifts quickly sideways — he's flying!
            self.y += self.vy * 0.4    # minimal vertical drift
        elif self.anim == "hiccup":
            # Staggers slightly on each hiccup
            active = getattr(self, "_hiccup_active", 0)
            self.x += self.vx * 0.3 + (3 * random.choice([-1, 0, 0, 1]) if active else 0)
            self.y += self.vy * 0.3 - (8 if active else 0)   # lurches upward on jolt
        elif self.anim == "microwave":
            self.x += self.vx * 0.18   # slow dignified revolution around the desktop
            self.y += self.vy * 0.18
        else:
            self.x += self.vx
            self.y += self.vy

        # Track facing -- some anims lock or ignore facing
        if self.anim not in ("shake", "vibrate", "stomp", "moonwalk",
                             "flatline", "creep", "glitch",
                             "helicopter", "microwave", "teleport") and self.vx != 0:
            self.facing = 1 if self.vx > 0 else -1

        eff_w = BASE_W * abs(self.squish_x)
        eff_h = BASE_H * abs(self.squish_y)
        if self.x < 0:                    self.x = 0;                   self.vx =  abs(self.vx)
        if self.x + eff_w > self.desk_w:  self.x = self.desk_w - eff_w; self.vx = -abs(self.vx)
        if self.y < 0:                    self.y = 0;                   self.vy =  abs(self.vy)
        if self.y + eff_h > self.desk_h:  self.y = self.desk_h - eff_h; self.vy = -abs(self.vy)

    # ── Render ────────────────────────────────────────────────────────────────
    def _render(self):
        img_w = max(10, int(BASE_W * abs(self.squish_x)))
        img_h = max(10, int(BASE_H * abs(self.squish_y)))

        # Only rescale when the size actually changed — avoids a full CPU pixbuf
        # scale operation every single frame (the old hottest path in profiling).
        if img_w != self._cached_img_w or img_h != self._cached_img_h:
            self._scaled_pixbuf = self.base_pixbuf.scale_simple(
                img_w, img_h, GdkPixbuf.InterpType.NEAREST)
            self._cached_img_w = img_w
            self._cached_img_h = img_h

        if self._shop_rope is not None:
            pivot_x = img_w / 2
            pivot_y = img_h * self._SHOP_HEAD_PIVOT
            canvas_w = canvas_h = self._shop_rope_canvas_size()
            self._cur_pivot_x = canvas_w / 2
            self._cur_pivot_y = canvas_h / 2
            win_x = int(round(self.x + pivot_x - self._cur_pivot_x))
            win_y = int(round(self.y + pivot_y - self._cur_pivot_y))
        elif self.angle != 0.0:
            diag = math.ceil(math.hypot(img_w, img_h))
            canvas_w = diag
            canvas_h = diag
            self._cur_pivot_x = canvas_w / 2
            self._cur_pivot_y = canvas_h / 2
            offset_x = (canvas_w - img_w) // 2
            offset_y = (canvas_h - img_h) // 2
            win_x = int(self.x) - offset_x
            win_y = int(self.y) - offset_y
        else:
            canvas_w = img_w
            canvas_h = img_h
            self._cur_pivot_x = img_w / 2
            self._cur_pivot_y = img_h / 2
            win_x = int(self.x)
            win_y = int(self.y)

        window_size = (canvas_w, canvas_h)
        if window_size != self._last_window_size:
            self.win.resize(canvas_w, canvas_h)
            self._last_window_size = window_size

        window_position = (win_x, win_y)
        if window_position != self._last_window_position:
            self.win.move(win_x, win_y)
            self._last_window_position = window_position

        self._cur_img_w  = img_w
        self._cur_img_h  = img_h
        self._cur_canvas_w = canvas_w
        self._cur_canvas_h = canvas_h
        self.win.queue_draw()

    def _on_draw(self, widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)  # CLEAR
        cr.paint()
        cr.set_operator(2)  # OVER

        img_w    = self._cur_img_w
        img_h    = self._cur_img_h
        canvas_w = self._cur_canvas_w
        canvas_h = self._cur_canvas_h

        scaled = self._scaled_pixbuf

        # Centre of the canvas — this is where we anchor all transforms
        cx = canvas_w / 2
        cy = canvas_h / 2

        cr.save()

        if self._shop_rope is not None:
            cr.translate(self._cur_pivot_x, self._cur_pivot_y)
            if self.facing == -1:
                cr.scale(-1, 1)
            cr.rotate(math.radians(self.angle))
            cr.translate(-img_w / 2, -img_h * self._SHOP_HEAD_PIVOT)
        elif self.angle != 0.0:
            # Rotate around the canvas centre; image is drawn centred there too.
            # Apply horizontal flip (facing) before rotation so the King faces
            # the right direction even while spinning / wobbling.
            cr.translate(cx, cy)
            if self.facing == -1:
                cr.scale(-1, 1)
            cr.rotate(math.radians(self.angle))
            cr.translate(-img_w / 2, -img_h / 2)
        else:
            # No rotation — image sits at canvas offset so it's still centred
            offset_x = (canvas_w - img_w) // 2
            offset_y = (canvas_h - img_h) // 2
            cr.translate(offset_x, offset_y)
            if self.facing == -1:
                # Mirror horizontally around the image centre
                cr.translate(img_w, 0)
                cr.scale(-1, 1)

        Gdk.cairo_set_source_pixbuf(cr, scaled, 0, 0)
        cr.paint_with_alpha(self._die_alpha)
        if self._shop_oiled:
            oil_alpha = 0.42 * max(
                0.0, 1.0 - self._shop_oil_scrub_ticks
                / self._SHOP_OIL_SCRUB_TICKS)
            cr.set_source_rgba(0.46, 0.37, 0.04, oil_alpha)
            for oil_x, oil_y, oil_rx, oil_ry in (
                    (0.42, 0.31, 0.20, 0.11), (0.58, 0.47, 0.23, 0.12),
                    (0.49, 0.65, 0.25, 0.10), (0.31, 0.55, 0.12, 0.09),
                    (0.68, 0.69, 0.12, 0.08)):
                cr.save()
                cr.translate(img_w * oil_x, img_h * oil_y)
                cr.scale(img_w * oil_rx, img_h * oil_ry)
                cr.arc(0, 0, 1.0, 0, 2 * math.pi)
                cr.fill()
                cr.restore()
        if self._shop_burning:
            self._draw_shop_flames(cr, img_w, img_h)
        if self._food_bin_angry:
            self._draw_food_bin_angry(cr, img_w, img_h)
        cr.restore()
        return False

    def _draw_shop_flames(self, cr, img_w, img_h):
        positions = ((0.08, 0.30), (0.12, 0.62), (0.90, 0.28),
                     (0.87, 0.67), (0.27, 0.91), (0.62, 0.90),
                     (0.47, 0.16), (0.70, 0.49))
        for index, (x_ratio, y_ratio) in enumerate(positions):
            x = img_w * x_ratio
            y = img_h * y_ratio
            flicker = 0.8 + 0.2 * math.sin(self.tick * 0.8 + index)
            height = img_h * (0.09 + 0.07 * flicker)
            half_width = img_w * 0.035
            cr.set_source_rgba(1.0, 0.22, 0.01, 0.92)
            cr.move_to(x - half_width, y)
            cr.curve_to(x - half_width * 1.5, y - height * 0.45,
                        x + half_width * 0.9, y - height * 0.62,
                        x + half_width * 0.35, y - height)
            cr.curve_to(x + half_width * 1.7, y - height * 0.56,
                        x + half_width * 1.4, y - height * 0.2,
                        x + half_width, y)
            cr.close_path()
            cr.fill()
            cr.set_source_rgba(1.0, 0.78, 0.08, 0.9)
            cr.move_to(x - half_width * 0.42, y)
            cr.line_to(x + half_width * 0.18, y - height * 0.58)
            cr.line_to(x + half_width * 0.58, y)
            cr.close_path()
            cr.fill()

    def _draw_food_bin_angry(self, cr, img_w, img_h):
        x = img_w * 0.72 + 4 * math.sin(self._food_bin_angry_tick * 0.8)
        y = img_h * 0.16
        cr.set_source_rgba(0.95, 0.03, 0.02, 0.95)
        cr.move_to(x, y + 9)
        cr.line_to(x - 9, y + 4)
        cr.line_to(x - 2, y + 2)
        cr.line_to(x - 8, y - 8)
        cr.line_to(x + 1, y - 4)
        cr.line_to(x + 7, y - 14)
        cr.line_to(x + 8, y - 2)
        cr.line_to(x + 17, y - 6)
        cr.line_to(x + 11, y + 4)
        cr.line_to(x + 17, y + 10)
        cr.line_to(x + 5, y + 9)
        cr.close_path()
        cr.fill()


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import signal

    def _signal_quit(signum, frame):
        # Schedule the goodbye on the GTK main loop so it's safe to call GTK APIs
        GLib.idle_add(pet._quit)

    # pet isn't defined yet; we'll re-register after construction below

    if not VOICE_LINES:
        print("⚠  No voice MP3s found next to the script – running silent.")
    else:
        print(f"🎙  Loaded {len(VOICE_LINES)} voice line(s). Audio backend: {AUDIO}")

    pet = KingPet()
    signal.signal(signal.SIGINT,  _signal_quit)
    signal.signal(signal.SIGTERM, _signal_quit)
    Gtk.main()
