#!/usr/bin/env bash
set -u

for i in {1..7}; do
    http_code=$(curl -sS -o /tmp/resp.html -w '%{http_code}' "http://${1}/" </dev/null)
    rc=$?
    if [[ $rc -ne 0 || "$http_code" != "200" ]]; then
        echo "iter=${i} curl_rc=${rc} http=${http_code}" >&2
    else
        sed -n 's/.*<p>\([^<]*\)<\/p>.*/\1/p' /tmp/resp.html
    fi
done
