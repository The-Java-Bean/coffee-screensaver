#!/bin/sh
# Install the coffee login screensaver on tty1. Run as root.
set -e
cd "$(dirname "$0")"
install -D -m 644 coffee.py /usr/local/lib/login-saver/coffee.py
install -D -m 755 login-saver /usr/local/sbin/login-saver
install -D -m 644 systemd/screensaver.conf /etc/systemd/system/getty@tty1.service.d/screensaver.conf
systemctl daemon-reload
echo "Installed. It takes effect the next time tty1 shows the login prompt."
