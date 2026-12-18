#!/bin/bash
# Build Math Notes.app: Swift WebKit shell (main.swift) + bundled Vite web app + macOS icon.
#   bash mac-app/build.sh                  Build web bundle and app, run self-tests, output to mac-app/build/Math Notes.app
#   bash mac-app/build.sh --install        Same, then install to /Applications/Math Notes.app (moves previous copy to Trash)
#   bash mac-app/build.sh --web <dir>      Bundle an already-built web directory instead of running Vite
#   bash mac-app/build.sh --skip-selftest  Skip GUI self-tests (useful in headless CI)
#
# Optional environment variables:
#   CODESIGN_IDENTITY        Code signing identity (default: "-" ad-hoc)
#   MATH_NOTES_SCIENCE_URL   Science backend URL for --selftest (default: local offline mock server)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
INSTALL=0
SKIP_SELFTEST=0
WEB=""
while [ $# -gt 0 ]; do
  case "$1" in
    --install) INSTALL=1; shift ;;
    --skip-selftest) SKIP_SELFTEST=1; shift ;;
    --web) WEB="${2:?directory path required after --web}"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

WORK="$(mktemp -d "${TMPDIR:-/tmp}/mathnotes-app.XXXXXX")"
STAGE="$WORK/Math Notes.app"
CHECK="$WORK/selftest"
MOCK_PID=""

cleanup() {
  if [ -n "$MOCK_PID" ]; then
    kill "$MOCK_PID" 2>/dev/null || true
    wait "$MOCK_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

echo "work dir: $WORK"

if [ -z "$WEB" ]; then
  WEB="$WORK/web"
  echo "web: building from $ROOT/src"
  (cd "$ROOT" && npx vite build --base /math-notes/ --outDir "$WEB" --emptyOutDir --logLevel warn)
fi
[ -f "$WEB/index.html" ] || { echo "missing built web app: $WEB/index.html" >&2; exit 1; }

echo "app: compiling Swift wrapper"
mkdir -p "$STAGE/Contents/MacOS" "$STAGE/Contents/Resources/web"
swiftc -O -target "$(uname -m)-apple-macos13.0" -o "$STAGE/Contents/MacOS/MathNotes" "$HERE/main.swift" \
  -framework Cocoa -framework WebKit
cp "$HERE/Info.plist" "$STAGE/Contents/Info.plist"
rsync -a --exclude '.DS_Store' "$WEB/" "$STAGE/Contents/Resources/web/"
[ -f "$HERE/AppIcon.icns" ] || python3 -I "$HERE/generate_icon.py"
cp "$HERE/AppIcon.icns" "$STAGE/Contents/Resources/AppIcon.icns"
codesign --force --deep --sign "${CODESIGN_IDENTITY:--}" "$STAGE"
codesign --verify --deep --strict "$STAGE"

if [ "$SKIP_SELFTEST" = 0 ]; then
  SCIENCE_URL="${MATH_NOTES_SCIENCE_URL:-}"
  if [ -z "$SCIENCE_URL" ]; then
    PORT_FILE="$WORK/science-port.txt"
    python3 - "$PORT_FILE" <<'PY' &
import http.server, json, pathlib, sys

port_file = pathlib.Path(sys.argv[1])

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/health"):
            self._send(200, {
                "status": "ok",
                "capabilities": ["groebner_basis"],
                "imports": {"numpy": "ok", "sympy": "ok"},
            })
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 0:
            self.rfile.read(length)
        if self.path.rstrip("/").endswith("/groebner-basis"):
            self._send(200, {"basis": ["x - y", "2*y**2 - 1"]})
        else:
            self._send(404, {"error": "not found"})

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
port_file.write_text(str(server.server_address[1]), encoding="utf-8")
server.serve_forever()
PY
    MOCK_PID=$!
    for _ in $(seq 1 50); do
      [ -s "$PORT_FILE" ] && break
      sleep 0.1
    done
    [ -s "$PORT_FILE" ] || { echo "selftest: local mock Science server failed to start" >&2; exit 1; }
    SCIENCE_URL="http://127.0.0.1:$(cat "$PORT_FILE")"
  fi

  echo "selftest: running app checks (Science URL: $SCIENCE_URL)"
  if ! MATH_NOTES_SCIENCE_URL="$SCIENCE_URL" "$STAGE/Contents/MacOS/MathNotes" --selftest "$CHECK"; then
    echo "selftest: failed — see $CHECK/report.json" >&2; exit 1
  fi
  if ! MATH_NOTES_SCIENCE_URL="$SCIENCE_URL" "$STAGE/Contents/MacOS/MathNotes" --selftest-store write "$CHECK"; then
    echo "selftest-store: write pass failed — see $CHECK" >&2; exit 1
  fi
  if ! MATH_NOTES_SCIENCE_URL="$SCIENCE_URL" "$STAGE/Contents/MacOS/MathNotes" --selftest-store read "$CHECK"; then
    echo "selftest-store: value did not persist across launches — see $CHECK/store_read.json" >&2; exit 1
  fi
  echo "selftest: passed — $CHECK"
fi

OUT="$HERE/build/Math Notes.app"
mkdir -p "$OUT"
rsync -a --delete "$STAGE/" "$OUT/"
codesign --verify --deep --strict "$OUT"
# Touch the bundle directory so Finder updates the modification timestamp after rsync.
touch "$OUT" "$OUT/Contents"
echo "built: $OUT ($(du -sh "$OUT" | cut -f1))"

if [ "$INSTALL" = 1 ]; then
  DEST="/Applications/Math Notes.app"
  if [ -d "$DEST" ]; then
    if pgrep -f "$DEST/Contents/MacOS/MathNotes" >/dev/null; then
      echo "Math Notes is currently running — quit it and rerun --install" >&2; exit 1
    fi
    echo "previous copy: $(codesign -dv "$DEST" 2>&1 | grep -E '^Identifier=' || true)"
    mv "$DEST" "$HOME/.Trash/Math Notes backup $(date +%Y-%m-%d_%H%M%S).app"
  fi
  ditto "$OUT" "$DEST"
  codesign --verify --deep --strict "$DEST"
  /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$DEST"
  touch "$DEST"
  echo "installed: $DEST ($(codesign -dv "$DEST" 2>&1 | grep -E '^Identifier=' || true))"
fi
