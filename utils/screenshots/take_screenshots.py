"""Takes the screenshots in docs/screenshots (Windows only).

It runs the real on.exe in a hidden pseudo console (ConPTY), sends it keys, emulates the terminal with pyte and
draws the screen to PNG with Cascadia Mono. No window opens.

The panels show a demo project (demo.py) on a temporary drive letter (subst), so no real paths appear. ON's
settings (%APPDATA%\\orthodox-navigator) are swapped for neutral ones while it runs and put back afterwards,
even if it fails.

    python -m pip install -r utils/screenshots/requirements.txt
    cd rust && cargo build --release && cd ..
    python utils/screenshots/take_screenshots.py              # all shots
    python utils/screenshots/take_screenshots.py menu tools   # some of them

Options: --exe <on.exe> (default rust/target/release/on.exe), --out <folder> (default docs/screenshots).
"""
import argparse, os, shutil, stat, subprocess, sys, tempfile, threading, time

import pyte
from PIL import Image, ImageDraw, ImageFont
from winpty import PtyProcess

import demo

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COLS, ROWS = 120, 36
FONT = 'C:/Windows/Fonts/CascadiaMono.ttf'
CFG = os.path.join(os.environ['APPDATA'], 'orthodox-navigator')

# keys, as the VT sequences ConPTY turns into console key events
SHIFT, ALT, CTRL = 2, 3, 5
UP, DOWN, RIGHT, LEFT = '\x1b[A', '\x1b[B', '\x1b[C', '\x1b[D'
HOME, END, INS = '\x1b[H', '\x1b[F', '\x1b[2~'
ENTER, TAB, ESC, BACKSPACE = '\r', '\t', '\x1b', '\x7f'
SHIFT_DOWN = '\x1b[1;2B'


def fk(n, mod=1):
    ss3 = {1: 'P', 2: 'Q', 3: 'R', 4: 'S'}
    tilde = {5: 15, 6: 17, 7: 18, 8: 19, 9: 20, 10: 21, 11: 23, 12: 24}
    if n in ss3:
        return f'\x1bO{ss3[n]}' if mod == 1 else f'\x1b[1;{mod}{ss3[n]}'
    return f'\x1b[{tilde[n]}~' if mod == 1 else f'\x1b[{tilde[n]};{mod}~'


def ctrl(c):
    return chr(ord(c.upper()) - 64)


def shots(d):
    """name -> how to take it: keys (strings are sent, numbers are pauses in seconds), the left panel's folder
    (cwd), the right one's (other), extra state.txt lines, seconds to wait before the picture (settle)."""
    app, src = d + r'\demo\weather-api', d + r'\demo\weather-api\src'
    v1, v1src = d + r'\demo\weather-api-v1', d + r'\demo\weather-api-v1\src'
    token = open(app + r'\samples\token.jwt').read().strip()
    return {
        'panels': dict(cwd=app, other=v1, keys=[DOWN] * 4),
        'panels-blue': dict(cwd=app, other=v1, keys=[DOWN] * 4 + [INS, DOWN, INS], state='theme=Blue\n'),
        'menu': dict(cwd=app, other=v1, keys=[fk(10)]),
        'help': dict(cwd=app, other=v1, keys=[fk(1)]),
        'preview': dict(cwd=src, other=v1, keys=[DOWN] * 3 + [ctrl('l')]),
        'viewer': dict(cwd=src, other=v1, keys=[DOWN] * 3 + [fk(3)]),
        'editor': dict(cwd=src, other=v1, keys=[DOWN] * 4 + [fk(4)] + [DOWN] * 9 + [END]),
        'tools': dict(cwd=app + r'\samples', other=v1,
                      keys=[DOWN] * 2 + [fk(2)] + [DOWN] * 8 + [TAB, demo.JWT_SECRET, TAB, token]),
        'compare': dict(cwd=src, other=v1src, keys=[DOWN] * 4 + [fk(3, SHIFT)]),
        'gitdiff': dict(cwd=src, other=v1, keys=[DOWN] * 4 + [fk(3, ALT)]),
        'sysmon': dict(cwd=app, other=v1, keys=[fk(5, ALT)], settle=8),
        'rename': dict(cwd=d + r'\demo\photos', other=v1,
                       keys=[DOWN] + [SHIFT_DOWN] * 5 + [fk(6, ALT), END] + [BACKSPACE] * 3 + ['lisbon-[Y][M][D]-[C]']),
        'themes': dict(cwd=app, other=v1, keys=[ctrl('t'), 6] + [DOWN] * 15, settle=3),
        'drives': dict(cwd=app, other=v1, keys=[fk(1, ALT)]),
        'tree': dict(cwd=app, other=v1, keys=[fk(10, ALT)]),
        'calc': dict(cwd=app, other=v1, keys=[fk(2, CTRL), '1920 * 1080', ENTER]),
        'game': dict(cwd=app, other=v1, settle=2,
                     keys=[ctrl('g'), 1.0, LEFT, LEFT, LEFT, LEFT, ' ', 0.5, RIGHT, RIGHT, RIGHT, RIGHT, ' ', 0.5,
                           UP, ' ', 0.5, LEFT, ' ', 0.5, RIGHT, RIGHT, UP, ' ', 0.5, LEFT, LEFT, ' ']),
        'archive': dict(cwd=app, other=v1, keys=[DOWN] * 9 + [ENTER]),
        'find': dict(cwd=app, other=v1, keys=[fk(7, ALT), BACKSPACE, '*.rs', TAB, 'cache', ENTER], settle=3),
        'filter': dict(cwd=app, other=v1, keys=[ctrl('f')]),
        'attrs': dict(cwd=app, other=v1, keys=[DOWN] * 7 + [ctrl('a')]),
    }


def render(screen, path):
    font = ImageFont.truetype(FONT, 18)
    asc, desc = font.getmetrics()
    cw, ch = round(font.getlength('M')), asc + desc
    img = Image.new('RGB', (COLS * cw, ROWS * ch), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    def color(c, default):
        if c == 'default':
            return default
        if len(c) == 6:
            return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
        named = {'black': (0, 0, 0), 'red': (170, 0, 0), 'green': (0, 170, 0), 'brown': (170, 85, 0),
                 'blue': (0, 0, 170), 'magenta': (170, 0, 170), 'cyan': (0, 170, 170), 'white': (170, 170, 170)}
        return named.get(c, default)

    # don't show this computer's name (the system monitor's title)
    host, fake = os.environ.get('COMPUTERNAME', ''), 'DEMO-PC'
    if host:
        for y in range(ROWS):
            text = ''.join(screen.buffer[y][x].data for x in range(COLS))
            i = text.find(host)
            while i >= 0:
                for k in range(len(host)):
                    c = screen.buffer[y][i + k]
                    screen.buffer[y][i + k] = c._replace(data=fake[k] if k < len(fake) else ' ')
                i = text.find(host, i + 1)

    for y in range(ROWS):
        for x in range(COLS):
            c = screen.buffer[y][x]
            fg, bg = color(c.fg, (170, 170, 170)), color(c.bg, (0, 0, 0))
            if c.reverse:
                fg, bg = bg, fg
            draw.rectangle([x * cw, y * ch, (x + 1) * cw - 1, (y + 1) * ch - 1], fill=bg)
            if c.data.strip():
                draw.text((x * cw, y * ch), c.data, font=font, fill=fg)
    cur = screen.cursor
    if not cur.hidden and 0 <= cur.x < COLS and 0 <= cur.y < ROWS:
        draw.rectangle([cur.x * cw, (cur.y + 1) * ch - 3, (cur.x + 1) * cw - 1, (cur.y + 1) * ch - 1],
                       fill=(255, 255, 255))
    img.save(path)


def shoot(exe, path, keys, cwd, other, state='', settle=1.0):
    with open(os.path.join(CFG, 'state.txt'), 'w') as f:
        f.write(f'panels=2\np1.dir={other}\n{state}')
    screen = pyte.Screen(COLS, ROWS)
    stream = pyte.Stream(screen)
    lock = threading.Lock()
    proc = PtyProcess.spawn(exe, cwd=cwd, dimensions=(ROWS, COLS))
    alive = True

    def pump():
        while alive:
            try:
                data = proc.read(65536)
            except Exception:
                return
            with lock:
                stream.feed(data)

    threading.Thread(target=pump, daemon=True).start()
    try:
        time.sleep(1.5)
        for k in keys:
            if isinstance(k, (int, float)):
                time.sleep(k)
            else:
                proc.write(k)
                time.sleep(0.35)
        time.sleep(settle)
        with lock:
            render(screen, path)
    finally:
        alive = False
        proc.terminate(force=True)


def subst(*args):
    subprocess.run(['subst', *args], check=True, capture_output=True)


def free_drive():
    for letter in 'OPQRSTUVWXYZ':
        if not os.path.exists(f'{letter}:\\'):
            return f'{letter}:'
    sys.exit('no free drive letter for the demo folder')


def main():
    ap = argparse.ArgumentParser(description='Take the screenshots in docs/screenshots.')
    ap.add_argument('names', nargs='*', help='shots to take (default: all)')
    ap.add_argument('--exe', default=os.path.join(REPO, 'rust', 'target', 'release', 'on.exe'))
    ap.add_argument('--out', default=os.path.join(REPO, 'docs', 'screenshots'))
    a = ap.parse_args()
    if not os.path.isfile(a.exe):
        sys.exit(f'{a.exe} not found: build it first (cd rust && cargo build --release)')
    os.makedirs(a.out, exist_ok=True)

    work = tempfile.mkdtemp(prefix='on-screenshots-')
    backup = os.path.join(work, 'config-backup')
    had_config = os.path.isdir(CFG)
    if had_config:
        shutil.copytree(CFG, backup)  # before the try: if this fails, nothing has been touched
    drive = None
    try:
        # neutral settings: default theme, demo favourites, no history or saved connections
        shutil.rmtree(CFG, ignore_errors=True)
        os.makedirs(CFG)
        root = os.path.join(work, 'drive')
        demo.build(root)
        drive = free_drive()
        subst(drive, root)
        with open(os.path.join(CFG, 'favorites.txt'), 'w') as f:
            f.write(f'Projects\t{drive}\\demo\\weather-api\nPhotos\t{drive}\\demo\\photos\n'
                    f'Old release\t{drive}\\demo\\weather-api-v1\n')

        all_shots = shots(drive)
        unknown = set(a.names) - set(all_shots)
        if unknown:
            sys.exit(f'unknown shots: {", ".join(sorted(unknown))}; known: {", ".join(all_shots)}')
        for name, how in all_shots.items():
            if not a.names or name in a.names:
                shoot(a.exe, os.path.join(a.out, name + '.png'), **how)
                print('shot', name)
    finally:
        if drive:
            subst(drive, '/d')
        shutil.rmtree(CFG, ignore_errors=True)
        if had_config:
            shutil.copytree(backup, CFG)
        # git makes its object files read-only
        shutil.rmtree(work, onexc=lambda f, p, e: (os.chmod(p, stat.S_IWRITE), f(p)))


if __name__ == '__main__':
    main()
