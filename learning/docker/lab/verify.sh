#!/bin/sh
set -eu
cd "$(dirname "$0")"
export SHELF_PORT="${SHELF_PORT:-18080}"
url="http://127.0.0.1:$SHELF_PORT/books/42"
wait_api() {
  n=0
  until curl -fsS --max-time 3 "$url" >/dev/null 2>&1; do
    n=$((n+1))
    if [ "$n" -ge 60 ]; then
      docker compose ps -a
      docker compose logs --tail=40 api db
      exit 1
    fi
    sleep 2
  done
}
check() {
  result=$(curl -fsS --max-time 10 "$url")
  [ "$result" = "[\"$title\"]" ] || { echo "Unexpected: $result"; exit 1; }
  echo "$result"
}
docker compose config -q
docker compose up -d --build
wait_api
title="Ocean-$(date +%s)-$$"
curl -fsS --max-time 10 -X PUT "$url?title=$title"
check
before=$(docker compose ps -q db)
docker compose down
docker compose up -d
wait_api
after=$(docker compose ps -q db)
[ -n "$before" ] && [ -n "$after" ] && [ "$before" != "$after" ] || exit 1
check
echo "PASS: db container changed and book survived"
