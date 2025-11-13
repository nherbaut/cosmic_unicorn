import math

import time
import random
import os
import re
from cosmic import CosmicUnicorn, Channel
from picographics import PicoGraphics, DISPLAY_COSMIC_UNICORN as DISPLAY
import pngdec
from pngdec import PNG

# Initialize Cosmic Unicorn and graphics
cu = CosmicUnicorn()
graphics = PicoGraphics(DISPLAY)

width = CosmicUnicorn.WIDTH
height = CosmicUnicorn.HEIGHT

# Brightness
cu.set_brightness(0.6)

# Audio channel for beep
beep_ch = cu.synth_channel(0)
beep_ch.configure(waveforms=Channel.SINE,
                  attack=0.01,
                  decay=0.05,
                  sustain=0.0,
                  release=0.1,
                  volume=5000 / 65535)

# App state
display = "random"
timer_start = None
timer_duration_ms = 0

# Beep state (one-shot, auto-stop after 1s)
beep_is_playing = False     # true only during the 1s tone
beep_has_fired = False      # latched after first trigger until a new timer starts
beep_start_ms = 0

# Geometry for hourglass (fits full height)
CENTER_X = width // 2
TOP_Y = 0
BOTTOM_Y = height - 1
NECK_Y_TOP = height // 2 - 1
NECK_Y_BOTTOM = NECK_Y_TOP + 1
HALF_W_TOP = (width // 2) - 2
HALF_W_NECK = 2

def list_files(folder, pattern):
    regex = re.compile(pattern)
    files = [f for f in os.listdir(folder) if regex.match(f)]
    files.sort()
    return files

def display_sprites(filename, num_sprites, repetition=1, delay=0.05):
    graphics.rectangle(0, 0, width, height)
    png = PNG(graphics)
    png.open_file(filename)
    for _ in range(0, repetition):
        tgt = range(num_sprites) if type(num_sprites) == int else num_sprites
        for i in tgt:
            png.decode(0, 0, source=(32 * i, 0, 32 + 32 * i, 32), scale=(1, 1), rotate=0, mode=1)
            cu.update(graphics)
            time.sleep(delay)
            graphics.rectangle(0, 0, width, height)
            if handle_button():
                return

def _start_timer(ms):
    global display, timer_start, timer_duration_ms
    global beep_is_playing, beep_has_fired, beep_start_ms
    display = "hourglass"
    timer_start = time.ticks_ms()
    timer_duration_ms = ms
    # reset audio state
    cu.stop_playing()
    beep_is_playing = False
    beep_has_fired = False
    beep_start_ms = 0

def handle_button():
    if cu.is_pressed(CosmicUnicorn.SWITCH_A):
        cu.stop_playing()
        return _to_random()
    if cu.is_pressed(CosmicUnicorn.SWITCH_B):
        _start_timer(10 * 60 * 1000)   # 10 minutes
        return True
    if cu.is_pressed(CosmicUnicorn.SWITCH_C):
        _start_timer(30 * 1000)        # 30 seconds
        return True
    if cu.is_pressed(CosmicUnicorn.SWITCH_D):
        _start_timer(15 * 60 * 1000)   # 15 minutes
        return True
    return False

def _to_random():
    global display
    display = "random"
    return True

def show_shield(delay=5):
    display_sprites("./sprites/shields_{}.png".format(random.randint(1, 5)), [random.randint(0, 9)], repetition=1, delay=delay)

def show_knight2():
    display_sprites("./sprites/knight4.png", 15, repetition=5, delay=0.1)
    display_sprites("./sprites/knight2.png", 22, repetition=2, delay=0.04)
    display_sprites("./sprites/knight4.png", 15, repetition=5, delay=0.1)
    display_sprites("./sprites/knight3.png", 22, repetition=2, delay=0.01)
    show_shield()

def show_mana():
    display_sprites("./sprites/mana3.png", range(0, 10), repetition=1, delay=0.07)
    display_sprites("./sprites/mana3.png", range(10, 12), repetition=1, delay=0.5)
    display_sprites("./sprites/mana3.png", [13], repetition=1, delay=1)
    show_shield()

def show_gif_index(index):
    def anon():
        files = list_files("./sprites", "gif{:02}_.*".format(index))
        for _ in range(0, 5):
            for f in files:
                display_sprites("./sprites/" + f, 5, repetition=1, delay=0.1)
    return anon

def show_king():
    display_sprites("./sprites/king2.png", [0, 1, 2, 3] * 6 + [8, 9, 10, 11] * 6 + [4, 5, 6, 7] * 12, repetition=1, delay=0.1)
    show_shield()

def show_knight():
    display_sprites("./sprites/RUN_cropped.png", 6, repetition=8)
    display_sprites("./sprites/IDLE_cropped.png", 7, repetition=1)
    display_sprites("./sprites/DEFEND_cropped.png", 6, repetition=1)
    display_sprites("./sprites/ATTACK 1_cropped.png", 6, repetition=1)
    display_sprites("./sprites/ATTACK 2_cropped.png", 5, repetition=1)
    display_sprites("./sprites/ATTACK 3_cropped.png", 6, repetition=1)
    display_sprites("./sprites/IDLE_cropped.png", 7, repetition=8)
    display_sprites("./sprites/DEFEND_cropped.png", 6, repetition=1)
    display_sprites("./sprites/ATTACK 1_cropped.png", 6, repetition=1)
    display_sprites("./sprites/ATTACK 2_cropped.png", 5, repetition=1)
    display_sprites("./sprites/ATTACK 3_cropped.png", 6, repetition=1)
    display_sprites("./sprites/DEFEND_cropped.png", 6, repetition=2)
    display_sprites("./sprites/ATTACK 1_cropped.png", 6, repetition=1)
    display_sprites("./sprites/ATTACK 2_cropped.png", 5, repetition=1)
    display_sprites("./sprites/ATTACK 3_cropped.png", 6, repetition=1)
    display_sprites("./sprites/DEFEND_cropped.png", 6, repetition=2)
    show_shield()

# ---- Hourglass implementation ----

def lerp(a, b, t):
    return a + (b - a) * t

def sand_color(p):
    if p < 0.5:
        t = p / 0.5                 # blue -> green
        r = int(lerp(0, 0, t))
        g = int(lerp(80, 255, t))
        b = int(lerp(255, 0, t))
    elif p < 0.9:
        t = (p - 0.5) / 0.4         # green -> yellow
        r = int(lerp(0, 255, t))
        g = 255
        b = 0
    else:
        t = (p - 0.9) / 0.1         # yellow -> red
        r = 255
        g = int(lerp(255, 0, t))
        b = 0
    return graphics.create_pen(r, g, b)

def glass_span(y):
    if y <= NECK_Y_TOP:
        t = (y - TOP_Y) / max(1, (NECK_Y_TOP - TOP_Y))
        half = int(lerp(HALF_W_TOP, HALF_W_NECK, t))
    else:
        t = (y - NECK_Y_BOTTOM) / max(1, (BOTTOM_Y - NECK_Y_BOTTOM))
        half = int(lerp(HALF_W_NECK, HALF_W_TOP, t))
    x_left = max(0, CENTER_X - half)
    x_right = min(width - 1, CENTER_X + half)
    return x_left, x_right

def draw_glass_outline():
    pen = graphics.create_pen(200, 200, 200)
    graphics.set_pen(pen)
    for y in range(TOP_Y, height):
        xl, xr = glass_span(y)
        graphics.pixel(xl, y)
        graphics.pixel(xr, y)

def draw_hourglass_frame(elapsed_ms, duration_ms):
    p = min(1.0, elapsed_ms / duration_ms) if duration_ms > 0 else 1.0

    graphics.set_pen(graphics.create_pen(0, 0, 0))
    graphics.clear()
    draw_glass_outline()

    pen_sand = sand_color(p)
    graphics.set_pen(pen_sand)

    # Top bulb: receding fill from top toward neck (flat surface)
    top_rows_total = NECK_Y_TOP - TOP_Y + 1
    y_start = TOP_Y + int(p * top_rows_total)
    y_start = min(y_start, NECK_Y_TOP + 1)
    for y in range(y_start, NECK_Y_TOP + 1):
        xl, xr = glass_span(y)
        for x in range(xl + 1, xr):
            graphics.pixel(x, y)

    # Bottom bulb: Gaussian pile
    bot_rows_total = BOTTOM_Y - NECK_Y_BOTTOM + 1
    h = int(p * bot_rows_total)
    if h > 0:
        sigma = max(1.0, h / 2.5)
        for j in range(h):  # j=0 bottom row
            y = BOTTOM_Y - j
            xl, xr = glass_span(y)
            interior_left = xl + 1
            interior_right = xr - 1
            interior_half_max = max(0, (interior_right - interior_left + 1) // 2)

            # Gaussian radius from center
            r = int(interior_half_max * math.exp(- (j * j) / (2.0 * sigma * sigma)))
            r = max(1, min(interior_half_max, r))

            cx = CENTER_X
            left = max(interior_left, cx - r)
            right = min(interior_right, cx + r)
            for x in range(left, right + 1):
                graphics.pixel(x, y)

    # Falling stream: start at bottom of neck only
    neck_l, neck_r = glass_span(NECK_Y_TOP)
    neck_center = (neck_l + neck_r) // 2
    stream_top = NECK_Y_BOTTOM       # start at bottom of neck
    stream_bottom = BOTTOM_Y - (h - 1) if h > 0 else BOTTOM_Y
    stream_bottom = max(stream_top, stream_bottom)

    # Animated sparse dots along the stream
    phase = (time.ticks_ms() // 40) % 256
    for y in range(stream_top, stream_bottom):
        if ((y + phase) % 3) == 0:
            graphics.pixel(neck_center, y)

    cu.update(graphics)


def update_beep(now_ms, elapsed_ms, duration_ms):
    global beep_is_playing, beep_has_fired, beep_start_ms

    # One-shot trigger at or after deadline
    if (elapsed_ms >= duration_ms) and not beep_has_fired:
        beep_has_fired = True
        beep_is_playing = True
        beep_start_ms = now_ms
        cu.play_synth()
        beep_ch.play_tone(500, 0.5)  # exactly 1s

    # Stop playback after 1s, keep has_fired latched to prevent retrigger
    if beep_is_playing and time.ticks_diff(now_ms, beep_start_ms) >= 1000:
        cu.stop_playing()
        beep_is_playing = False

# ---- Main loop ----

while True:
    if display == "random":
        random.choice([show_mana, show_king, show_knight, show_knight2] + [show_gif_index(i) for i in range(1, 7)])()
    elif display == "shields":
        show_shield(3)
    elif display == "hourglass":
        while display == "hourglass":
            if handle_button():
                break
            now_ms = time.ticks_ms()
            elapsed_ms = time.ticks_diff(now_ms, timer_start) if timer_start is not None else 0
            dur = timer_duration_ms if timer_duration_ms > 0 else 1
            draw_hourglass_frame(elapsed_ms, dur)
            update_beep(now_ms, elapsed_ms, dur)
            time.sleep(0.03)
    time.sleep(0.001)
