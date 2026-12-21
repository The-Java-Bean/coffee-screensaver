#!/usr/bin/env python3
"""A steaming cup of coffee, for the text console. Slow and quiet. Any key exits."""
import curses, math, random, time, termios, sys

FPS = 8

# colour pairs
MUG, COFFEE, STEAM, MIST, FAINT = 1, 2, 3, 4, 5


def setup_colors():
    curses.start_color()
    try:
        curses.use_default_colors(); bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK
    curses.init_pair(MUG, curses.COLOR_WHITE, bg)      # light grey
    curses.init_pair(COFFEE, curses.COLOR_YELLOW, bg)  # brown on the Linux console
    curses.init_pair(STEAM, curses.COLOR_WHITE, bg)
    curses.init_pair(MIST, curses.COLOR_BLACK, bg)     # + bold = dark grey
    curses.init_pair(FAINT, curses.COLOR_BLACK, bg)


def attrs():
    return {
        'mug': curses.color_pair(MUG),
        'coffee': curses.color_pair(COFFEE),
        'steam': curses.color_pair(STEAM),
        'mist': curses.color_pair(MIST) | curses.A_BOLD,
        'faint': curses.color_pair(FAINT) | curses.A_BOLD,
    }


def mug_lines(W):
    """Return (lines, handle_width) for a mug whose body is W columns wide."""
    inner = W - 2
    body = max(4, W // 4)
    hw = max(5, W // 5)
    L = []
    L.append(' ' + '_' * inner + ' ')
    L.append('(' + '~' * inner + ')')                      # coffee surface, recoloured later
    L.append('|`' + '-' * (inner - 2) + "'|")
    for i in range(body):
        if i == 0:
            tail = '-' * (hw - 2) + '.'
        elif i == body - 1:
            tail = '-' * (hw - 2) + "'"
        elif i == 1:
            tail = ' ' * (hw - 2) + '\\'
        elif i == body - 2:
            tail = ' ' * (hw - 2) + '/'
        else:
            tail = ' ' * (hw - 1) + '|'
        L.append('|' + ' ' * inner + '|' + tail)
    L.append(' \\' + ' ' * (inner - 2) + '/')
    curve = max(1, W // 12)
    L.append('  `' + '-' * (curve - 1) + '.' + '_' * (inner - 4 - 2 * curve) + '.' + '-' * (curve - 1) + "'")
    return L, hw


def saucer_lines(W):
    sw = W + max(10, W // 3)
    return [
        '.' + '-' * (sw - 2) + '.',
        "`" + '-' * (sw - 2) + "'",
    ]


class Scene:
    def __init__(self):
        self.size = None
        self.t0 = time.monotonic()
        self.nudge = random.randint(-3, 3)
        self.wisps = [
            dict(off=o, ph=random.uniform(0, 6.3), ph2=random.uniform(0, 6.3),
                 ph3=random.uniform(0, 6.3), ph4=random.uniform(0, 6.3))
            for o in (-0.3, 0.0, 0.3)
        ]

    def layout(self, h, w):
        W = max(16, min(w // 6, 60))
        mug, hw = mug_lines(W)
        sau = saucer_lines(W)
        total = len(mug) + len(sau)
        top = int(h * 0.58) - len(mug) // 2
        top = max(3, min(top, h - total - 4))
        left = (w - W) // 2 + self.nudge
        return W, mug, hw, sau, top, left

    def draw(self, put, h, w):
        t = time.monotonic() - self.t0
        A = attrs()
        W, mug, hw, sau, top, left = self.layout(h, w)

        # steam
        surface_y = top + 1
        H = max(6, min(int(h * 0.42), surface_y - 2))
        cx = left + W / 2
        spread = W / 2
        for s in self.wisps:
            breathe = 0.7 + 0.3 * math.sin(0.11 * t + s['ph4'])
            base = cx + s['off'] * spread
            def xs(y):
                f = y / H
                amp = 0.8 + 0.07 * W * f ** 0.8
                return (base + s['off'] * spread * 0.6 * f
                        + amp * math.sin(0.42 * y - 0.9 * t + s['ph'])
                        + 0.05 * W * f * math.sin(0.07 * y + 0.17 * t + s['ph2']))
            prev = None
            for yu in range(1, H + 1):
                frac = yu / H
                x = xs(yu)
                slope = xs(yu + 0.5) - xs(yu - 0.5)
                curve = xs(yu + 1) - 2 * x + xs(yu - 1)
                puff = (0.6 + 0.25 * math.sin(0.33 * (yu - 1.4 * t) + s['ph3'])
                        + 0.15 * math.sin(0.83 * (yu - 1.4 * t) + s['ph2']))
                env = (1 - frac) ** 0.9 * min(1.0, yu / 2.0)
                k = puff * env * breathe
                if k < 0.1:
                    prev = None
                    continue
                if abs(slope) < 0.55:
                    ch = ')' if curve < 0 else '('
                elif slope > 0:
                    ch = '/'
                else:
                    ch = '\\'
                if k < 0.16:
                    ch = '.'
                attr = A['steam'] if k > 0.5 else A['mist'] if k > 0.26 else A['faint']
                xi = int(round(x))
                put(surface_y - yu, xi, ch, attr)
                if prev is not None and abs(xi - prev) > 1 and ch != '.':
                    step = 1 if xi > prev else -1
                    for xx in range(prev + step, xi, step):
                        put(surface_y - yu, xx, ch, attr)
                prev = xi

        # mug
        for r, line in enumerate(mug):
            put(top + r, left, line, A['mug'])
        # coffee surface: slow gentle ripple
        inner = W - 2
        surf = ''.join(
            '~' if math.sin(0.5 * c - 0.7 * t) + 0.4 * math.sin(0.23 * c + 0.31 * t) > 0.1 else '-'
            for c in range(inner))
        put(top + 1, left + 1, surf, A['coffee'])
        # saucer
        sw = len(sau[0])
        sl = left + W // 2 - sw // 2
        for r, line in enumerate(sau):
            put(top + len(mug) + r, sl, line, A['mist'])

        # quiet clock under the cup
        msg = time.strftime('%A  %H:%M').lower()
        put(top + len(mug) + len(sau) + 2, left + W // 2 - len(msg) // 2, msg, A['faint'])


def main(scr):
    curses.curs_set(0)
    scr.nodelay(True)
    setup_colors()
    scene = Scene()
    frame = 1.0 / FPS

    while True:
        h, w = scr.getmaxyx()

        def put(y, x, s, attr):
            if y < 0 or y >= h or x >= w:
                return
            if x < 0:
                s, x = s[-x:], 0
            s = s[:w - x]
            if y == h - 1 and x + len(s) >= w:
                s = s[:w - x - 1]
            if s:
                try: scr.addstr(y, x, s, attr)
                except curses.error: pass

        start = time.monotonic()
        scr.erase()
        scene.draw(put, h, w)
        scr.refresh()
        if scr.getch() != -1:
            break
        time.sleep(max(0.0, frame - (time.monotonic() - start)))


if __name__ == '__main__':
    curses.wrapper(main)
    termios.tcflush(sys.stdin, termios.TCIFLUSH)
