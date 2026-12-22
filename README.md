# coffee-screensaver-z13

Device-specific fork of [coffee-screensaver](https://github.com/The-Java-Bean/coffee-screensaver)
for the ASUS ROG Flow Z13 (Strix Halo). It adds backlight dimming; everything else
is the same. On any other machine, use the main repo.

A calm screensaver for the Linux text console: a steaming cup of coffee on a
saucer, with slow curling steam and a quiet clock underneath. Lazy Sunday vibes.

```
                     (    )
                      )  (
                     (    )
          __________________
         (~~~~~~------~~~~~~)
         |`----------------'|
         |                  |---.
         |                  |   \
         |                  |    |
         |                  |   /
         |                  |---'
          \                /
           `._____________.'
     .--------------------------.
     `--------------------------'

            sunday  10:42
```

It runs at 8 fps using plain ASCII and the 8-colour Linux console palette, so it
works on a bare `TERM=linux` tty. Any key exits.

## Files

| File | What it does |
|---|---|
| `coffee.py` | The screensaver (Python 3 + curses, no dependencies) |
| `login-saver` | Console login prompt that launches the screensaver after 60 s idle, then hands the username to `/bin/login`. Also dims the backlight (see below) |
| `systemd/screensaver.conf` | Drop-in for `getty@tty1.service` that runs `login-saver` instead of the normal login prompt |
| `preview.py` | Prints frames as plain text, for tweaking without a console |
| `install.sh` | Copies everything into place (needs root) |

## Install

```sh
sudo ./install.sh
```

The new saver starts the next time tty1 sits idle at the login prompt for 60 seconds.

## Backlight dimming

After an hour with no input, `login-saver` dims the screen to 10%. The first key
brings back the brightness that was set before. It writes
`/sys/class/backlight/amdgpu_bl1` directly, so the saved boot brightness is left
alone. If tty1 is stopped while the screen is dimmed (on shutdown, for example),
it restores the brightness first, so systemd-backlight never saves 10% as the
boot level. Change `DIM_AFTER`, `DIM_PCT` and `BL` at the top of `login-saver`.

## Try it

```sh
python3 coffee.py                        # in any terminal; press a key to quit
python3 preview.py coffee.py 46 120 0 4  # rows, cols, then times in seconds
```

## Updating from the main repo

```sh
git remote add upstream https://github.com/The-Java-Bean/coffee-screensaver.git  # once
git fetch upstream && git merge upstream/main
```
