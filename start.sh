#!/usr/bin/env bash
set -e

# short names
XVFB=/usr/bin/Xvfb
X11VNC=/usr/bin/x11vnc
NOVNC_DIR=/opt/noVNC
WEBSOCKIFY=${NOVNC_DIR}/utils/websockify/run

# default display / resolution (change if needed)
DISPLAY_NUM=:0
RES="1024x768x24"
NOVNC_PORT=6080
VNC_PORT=5900

echo "Starting Xvfb on $DISPLAY_NUM with $RES"
$XVFB $DISPLAY_NUM -screen 0 $RES &

sleep 0.5

echo "Starting x11vnc on display $DISPLAY_NUM (port $VNC_PORT)"
# -forever so it stays running, -nopw = no password (for demo). Add -passwd for security.
$X11VNC -display $DISPLAY_NUM -nopw -forever -shared -rfbport $VNC_PORT &

sleep 0.5

echo "Starting noVNC on port $NOVNC_PORT"
# websockify will forward web socket connections to the VNC server
$WEBSOCKIFY $NOVNC_PORT localhost:$VNC_PORT --web $NOVNC_DIR &

sleep 0.5

# export DISPLAY for pygame
export DISPLAY=$DISPLAY_NUM

# create data dir if not exists
mkdir -p /data

# run the game (non-blocking in the background) -- it will open a window on the virtual display
echo "Starting flappy.py (pygame) on $DISPLAY"
python flappy.py &

# tail logs so container stays alive and we can see output
# show x11vnc/noVNC logs / app logs
tail -f /var/log/* /app/*.log || sleep infinity
