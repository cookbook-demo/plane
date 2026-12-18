#!/usr/bin/env bash
# .preview/up.sh: the template's start command. Brings the stack up, migrates, seeds once, then stays alive.
set -euo pipefail
cd /home/tenki/app
C="sudo docker compose --env-file .preview/plane.env -f docker-compose.yml -f .preview/compose.preview.yml"
$C up -d --wait --wait-timeout 600
$C run --rm -T migrator
[ -f /home/tenki/.seeded ] || { $C exec -T api python manage.py shell < .preview/seed.py && touch /home/tenki/.seeded; }
for i in $(seq 150); do  # wait until the API answers through the front door
  $C exec -T front wget -q -O /dev/null http://localhost:8080/api/instances/ && break
  [ "$i" = 150 ] && { $C ps; $C logs --tail 40 api; exit 1; }
  sleep 2
done
echo $$ > /home/tenki/.preview-up   # ready check: this process (sleep, after exec) is alive
exec sleep infinity
