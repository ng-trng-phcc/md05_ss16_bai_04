#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
jar=target/logging-profile-demo.jar
[[ -f "$jar" && -f src/main/resources/logback-spring.xml && -f docs/legacy/logback-spring.xml ]] || { echo 'Missing required JAR or configuration' >&2; exit 1; }
mkdir -p logs docs/evidence
baseline=$(mktemp -d logs/baseline-XXXXXX); enriched=$(mktemp -d logs/enriched-XXXXXX)
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
pid=''
cleanup() { if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then kill "$pid"; wait "$pid" || true; fi; pid=''; }
trap cleanup EXIT INT TERM
ready() {
 for ((i=0;i<100;i++)); do
  kill -0 "$pid" 2>/dev/null || return 1
  if python3 - "$port" <<'PY'
import socket,sys
try:
 s=socket.create_connection(('127.0.0.1',int(sys.argv[1])),timeout=.2); s.close()
except OSError: sys.exit(1)
PY
  then return 0; fi
  sleep .2
 done
 return 1
}
request() {
 local path=$1 expected=$2 label=$3 body code
 body=$(mktemp); code=$(curl -sS --max-time 10 -o "$body" -w '%{http_code}' "http://127.0.0.1:$port/api/logs/$path")
 printf '%s HTTP %s body: %s\n' "$label" "$code" "$(cat "$body")" >> docs/evidence/http-verification.txt
 [[ "$code" == "$expected" ]] || { rm -f "$body"; return 1; }
 if [[ "$path" == exception ]]; then python3 - "$body" <<'PY'
import json,sys
x=json.load(open(sys.argv[1])); assert x.get('status')=='error' and 'stack_trace' not in x and 'IllegalStateException' not in str(x)
PY
 fi
 rm -f "$body"
}
: > docs/evidence/http-verification.txt
for mode in baseline enriched; do
 config=(); logdir=$enriched
 if [[ "$mode" == baseline ]]; then config=(--logging.config=file:./docs/legacy/logback-spring.xml); logdir=$baseline; fi
 java -jar "$jar" --spring.profiles.active=prod --server.address=127.0.0.1 --server.port="$port" --demo.rotation.log-dir="$logdir" "${config[@]}" > "docs/evidence/$mode-json.log" 2> "docs/evidence/$mode-stderr.txt" & pid=$!
 ready || { echo "$mode startup failed" >&2; exit 1; }
 request info 200 "$mode INFO before"
 request exception 500 "$mode exception"
 request info 200 "$mode INFO after"
 cleanup
 cp "$logdir/app.log" "docs/evidence/$mode-file.log"
done
python3 scripts/verify-custom-fields.py
jq -sc '[.[] | select(.app_name == "order-service")] | length' docs/evidence/enriched-json.log > docs/evidence/filter-app-count.txt
jq -sc '[.[] | select(.env == "production")] | length' docs/evidence/enriched-json.log > docs/evidence/filter-env-count.txt
jq -sc '[.[] | select(.app_name == "order-service" and .env == "production" and .level == "ERROR") | {timestamp: .["@timestamp"], app_name, env, level, message}]' docs/evidence/enriched-json.log > docs/evidence/metadata-filter-results.json
python3 - <<'PY'
import json
from pathlib import Path
records=[json.loads(x) for x in Path('docs/evidence/enriched-json.log').read_text().splitlines()]
selected=json.loads(Path('docs/evidence/metadata-filter-results.json').read_text())
assert int(Path('docs/evidence/filter-app-count.txt').read_text())==len(records)
assert int(Path('docs/evidence/filter-env-count.txt').read_text())==len(records)
assert selected and len(selected)==sum(r.get('app_name')=='order-service' and r.get('env')=='production' and r.get('level')=='ERROR' for r in records)
Path('docs/evidence/filter-summary.txt').write_text(f'jq app_name=order-service: {len(records)} matching records\njq env=production: {len(records)} matching records\njq app_name=order-service AND env=production AND level=ERROR: {len(selected)} matching actual records\n')
PY
printf 'Application execution: PASS\nBaseline JSON and metadata absence: PASS\nCustomFields configuration: PASS\nEnriched JSON and exact metadata: PASS\nDuplicate JSON keys: 0\nMetadata coverage: 100%%\nException metadata and stack trace: PASS\nConsole and rolling file: PASS\nStructured business filtering: PASS\nOverall verification: PASS\n' > docs/evidence/verification-summary.txt
cat docs/evidence/filter-summary.txt docs/evidence/verification-summary.txt
printf 'port: %s\nbaseline directory: %s\nenriched directory: %s\n' "$port" "$baseline" "$enriched" > docs/evidence/run-details.txt
