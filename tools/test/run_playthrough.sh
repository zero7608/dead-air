#!/bin/bash
# Serves src/ on port 8796 and runs the full playthrough against it.
# Needs node with puppeteer-core installed, and Chromium at /usr/bin/chromium.
cd "$(dirname "$0")/../.." || exit 1
python3 -m http.server 8796 --directory src >/dev/null 2>&1 &
SERVER_PID=$!
sleep 1
node tools/test/playthrough.js http://127.0.0.1:8796/ "$@"
RESULT=$?
kill $SERVER_PID 2>/dev/null
exit $RESULT
