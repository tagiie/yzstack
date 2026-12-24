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
volume_name() {
  docker inspect "$1" --format '{{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Name}}{{end}}{{end}}'
}
check_sql() {
  row=$(docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -h 127.0.0.1 -u "$MYSQL_USER" "$MYSQL_DATABASE" -N -B -e "SELECT title FROM books WHERE id=42"')
  [ "$row" = "$title" ] || { echo "SQL mismatch: $row" >&2; exit 1; }
  echo "SQL: $row"
}
docker compose config -q
docker compose up -d --build
wait_api
title="Ocean-$(date +%s)-$$"
curl -fsS --max-time 10 -X PUT "$url?title=$title"
check
before=$(docker compose ps -q db)
check_sql
vol=$(volume_name "$before")
[ -n "$vol" ] || { echo "No named volume at MySQL data directory" >&2; exit 1; }
echo "before=$before volume=$vol"
docker compose down
docker compose up -d
wait_api
after=$(docker compose ps -q db)
[ -n "$before" ] && [ -n "$after" ] && [ "$before" != "$after" ] || exit 1
current=$(volume_name "$after")
echo "after=$after volume=$current"
[ "$current" = "$vol" ] || { echo "Volume changed" >&2; exit 1; }
check
check_sql
echo "PASS: new db container, same volume name, matching HTTP and SQL reads"
