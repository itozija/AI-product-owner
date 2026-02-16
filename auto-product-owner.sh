#!/bin/bash
# Auto Product Owner - Monitors repos every 2 hours
# Usage: ./auto-product-owner.sh username/repo1,username/repo2

REPOS=$1
STATE_FILE="$HOME/.product-owner-state.json"
SCRIPT_DIR="$(dirname "$0")"

if [ -z "$REPOS" ]; then
    echo "Usage: $0 username/repo1,username/repo2"
    exit 1
fi

echo "🤖 Product Owner AI monitoring: $REPOS"
python3 "$SCRIPT_DIR/scripts/monitor_red_flags.py" "$STATE_FILE" "$REPOS"
