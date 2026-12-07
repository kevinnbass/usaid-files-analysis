#!/usr/bin/env bash
# driver_doubt_followup.sh : run the lanes of the doubt check's follow-up waves u3 and u3b that have no DONE (both pools at once:
# five lanes in all), then one more pass for any lane that ended without DONE, then score.
# The first lane (u3_01) is started alone by the supervisor and read before this runs; a lane whose driver is alive is left to it.
# Logs, the score and the ending marker go to data/record/doubt_runs/ (outside the lanes tree): followup.log, followup.score.txt,
# followup.ended (the watcher's done marker, appended at every normal ending).
set -u
P=.
W=./lanes_work
LOGS=$P/data/record/doubt_runs
mkdir -p "$LOGS"; echo $$ > "$LOGS/followup.pid"
log() { echo "$(date -u +%FT%TZ) $*" >> "$LOGS/followup.log"; }
count() { n=$(ls -d "$W"/u3/u3_[0-9][0-9] "$W"/u3b/u3b_[0-9][0-9] | wc -l); d=$(ls "$W"/u3/u3_[0-9][0-9]/DONE "$W"/u3b/u3b_[0-9][0-9]/DONE 2>/dev/null | wc -l); }
pass() { /usr/bin/bash "$P/scripts/driver_doubt_pool.sh" u3 6 & /usr/bin/bash "$P/scripts/driver_doubt_pool.sh" u3b 6 & wait; }
pass; count; log "first pass: $d of $n lanes done"
if [ "$d" -lt "$n" ]; then
  if grep -l CODEX_BACK "$W"/u3/u3_[0-9][0-9]/lane.ended "$W"/u3b/u3b_[0-9][0-9]/lane.ended >/dev/null 2>&1; then log "Codex answers again; lanes not started"
  else home=$(python3 -I "$P/scripts/pick_home.py" 2>/dev/null); log "one more pass; the picker prints: ${home:-nothing}"; [ -d "$home" ] && pass; count; log "second pass: $d of $n lanes done"; fi
fi
python3 -I "$P/scripts/score_doubt.py" > "$LOGS/followup.score.txt" 2>&1; log "score exit $?"
echo "$(date -u +%FT%TZ) follow-up: $d of $n lanes done; score in $LOGS/followup.score.txt" >> "$LOGS/followup.ended"
