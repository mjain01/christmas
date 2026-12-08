#!/bin/bash
# Opens leaderboard.html in full screen with automatic reading of scores.ods (no prompts).
DIR="$(cd "$(dirname "$0")" && pwd)"
URL="file://${DIR// /%20}/leaderboard.html"
for APP in "Google Chrome" "Microsoft Edge"; do
  if [ -d "/Applications/$APP.app" ]; then
    open -na "$APP" --args --allow-file-access-from-files --user-data-dir="/tmp/christmas-leaderboard-profile" --start-fullscreen --no-first-run "$URL"; exit 0
  fi
done
echo "Chrome or Edge not found."
