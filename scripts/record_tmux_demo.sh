#!/usr/bin/env bash
set -e
export TERM=xterm-256color

# Cleanup any previous stale session
tmux kill-session -t demo_session 2>/dev/null || true

# Explicitly size the recording terminal so tmux doesn't shrink when attached
stty cols 160 rows 40

echo "Starting tmux walkthrough controller in the background..."
./scripts/tmux_walkthrough.sh &

# Wait for session creation
echo "Waiting for demo_session to be created..."
until tmux has-session -t demo_session 2>/dev/null; do
    sleep 0.5
done
echo "demo_session is ready!"

echo "Starting asciinema to record the attached tmux session..."
asciinema rec -y --overwrite /home/jasondel/dev/slb-demo/demo_walkthrough.cast -c "tmux -u attach-session -t demo_session"

echo "Asciicast successfully saved to /home/jasondel/dev/slb-demo/demo_walkthrough.cast"

