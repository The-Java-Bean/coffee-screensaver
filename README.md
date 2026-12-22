# coffee-screensaver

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
| `login-saver` | Console login prompt that launches the screensaver after 60 s idle, then hands the username to `/bin/login` |
| `systemd/screensaver.conf` | Drop-in for `getty@tty1.service` that runs `login-saver` instead of the normal login prompt |
| `preview.py` | Prints frames as plain text, for tweaking without a console |
| `install.sh` | Copies everything into place (needs root) |

## Install

```sh
sudo ./install.sh
```

The new saver starts the next time tty1 sits idle at the login prompt for 60 seconds.

## Try it

```sh
python3 coffee.py                        # in any terminal; press a key to quit
python3 preview.py coffee.py 46 120 0 4  # rows, cols, then times in seconds
```
