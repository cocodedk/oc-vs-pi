#!/usr/bin/env bash
# run.sh: opencode and pi, each boxed (boxes/), do prompt.md once in a fresh git repo copied from seed/.
# Usage: run.sh [folder] (default runs). Saves <folder>/<agent>/ (the repo), <folder>/<agent>.json (the event stream), <folder>/<agent>.err, <folder>/<agent>.secs.
# Then: python3 report.py [folder]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
readonly TIME_LIMIT=1800   # seconds per agent
readonly OC_DB="$HOME/.local/share/opencode/opencode.db"
RUNS="$HERE/${1:-runs}"
PROMPT="$(cat "$HERE/prompt.md")"

# opencode run picks its model from the latest session that has one; the box holds no session, so it is read here
# and passed as is: the same model and variant opencode picks outside the box.
OC_MODEL="$(python3 -c '
import json, sqlite3, sys
d = sqlite3.connect("file:" + sys.argv[1] + "?mode=ro", uri=True)
m = json.loads(d.execute("select model from session_v2 where model is not null order by time_updated desc limit 1").fetchone()[0])
print(m["providerID"] + "/" + m["id"] + ("#" + m["variant"] if m.get("variant") else ""))' "$OC_DB")"

fresh() {   # fresh <agent>: runs/<agent> as a new git repo holding seed/
  local d="$RUNS/$1"
  [ ! -e "$d" ] || gio trash "$d"
  mkdir -p "$d"; cp -r "$HERE/seed/." "$d/"
  git -C "$d" init -q; git -C "$d" add -A
  git -C "$d" -c user.name=bench -c user.email=bench@localhost commit -qm seed
}

timed() {   # timed <agent> <command...>: runs it in runs/<agent>, stdout and stderr to files, seconds to .secs
  local a=$1; shift
  local t0; t0=$(date +%s.%N)
  (cd "$RUNS/$a" && timeout "$TIME_LIMIT" "$@" < /dev/null > "$RUNS/$a.json" 2> "$RUNS/$a.err") || echo "$a: exit $?" >&2
  echo "$(date +%s.%N) - $t0" | bc > "$RUNS/$a.secs"
}

mkdir -p "$RUNS"
echo "$OC_MODEL" > "$RUNS/opencode.model"
fresh opencode; timed opencode "$HERE/boxes/opencode-box" run --format json -m "$OC_MODEL" -- "$PROMPT"
fresh pi;       timed pi       "$HERE/boxes/pi-box" -p --mode json "$PROMPT"
