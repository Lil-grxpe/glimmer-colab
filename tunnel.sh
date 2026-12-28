#!/usr/bin/env bash
# Tunnel local 127.0.0.1:9931 -> llama-server sur la VM Colab (session "glimmer").
# Usage: ./tunnel.sh start | stop | status
set -euo pipefail

SESSION="${COLAB_SESSION:-glimmer}"
KEY="$HOME/.config/colab-cli/ssh_key"
PIDFILE="/tmp/opencode/glimmer-tunnel.pid"
LOGFILE="/tmp/opencode/glimmer-tunnel.log"
COLAB="$HOME/.local/bin/colab"
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring

start() {
  if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
    echo "tunnel déjà actif (pid $(cat "$PIDFILE"))"
    return 0
  fi
  mkdir -p /tmp/opencode
  setsid ssh -i "$KEY" \
    -o ProxyCommand="env PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring $COLAB ssh --proxy-mode -s $SESSION -i ${KEY}.pub" \
    -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null \
    -o IdentitiesOnly=yes \
    -o LogLevel=ERROR \
    -o ExitOnForwardFailure=yes \
    -o ServerAliveInterval=15 \
    -o ServerAliveCountMax=3 \
    -N -L 127.0.0.1:9931:127.0.0.1:9931 \
    root@colab-runtime </dev/null >"$LOGFILE" 2>&1 &
  echo $! > "$PIDFILE"
  sleep 2
  if kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
    echo "tunnel démarré (pid $(cat "$PIDFILE")) : 127.0.0.1:9931 -> $SESSION"
  else
    echo "échec du tunnel :"; cat "$LOGFILE"; rm -f "$PIDFILE"; return 1
  fi
}

stop() {
  if [ -f "$PIDFILE" ]; then
    kill "$(cat "$PIDFILE")" 2>/dev/null || true
    rm -f "$PIDFILE"
    echo "tunnel arrêté"
  else
    echo "pas de tunnel actif"
  fi
}

status() {
  if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
    echo "tunnel actif (pid $(cat "$PIDFILE"))"
  else
    echo "tunnel inactif"
    return 1
  fi
}

case "${1:-start}" in
  start) start ;;
  stop) stop ;;
  status) status ;;
  *) echo "usage: $0 start|stop|status"; exit 2 ;;
esac
