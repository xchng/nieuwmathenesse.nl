#!/usr/bin/env bash
# Umami for every hosted site, one-time and safe to re-run. Run as tiski on the VPS:
#   bash /var/www/nieuwmathenesse.nl/deploy/umami/all-sites.sh
# Needs: Umami running (setup.sh), DNS A record stats.rawfootage.nl -> 159.195.77.97.
#  1. stats.rawfootage.nl: same Umami, neutral name (cert + vhost)
#  2. umami_sites.py: team, a website per domain in sites.txt, view-only "office" user + API key
#  3. nginx injects the tracker into every page of those sites (sub_filter on </head>), with rollback
#  4. the office app gets UMAMI_URL + UMAMI_API_KEY and is restarted
set -euo pipefail
export PATH="$PATH:/usr/sbin:/sbin"
HERE=$(cd "$(dirname "$0")" && pwd)
STAMP=$(date +%Y%m%d-%H%M%S)
VHOST=/etc/nginx/sites-available/stats.rawfootage.nl.conf
MAP=/etc/nginx/conf.d/umami-sites.conf
SNIPPET=/etc/nginx/snippets/umami.conf
KEYFILE=~/umami/office-api-key
OFFICE_ENV=/etc/roffanova/rawfootage-office.env

echo "== 1. stats.rawfootage.nl"
if ! sudo test -f /etc/letsencrypt/live/stats.rawfootage.nl/fullchain.pem; then
  sudo mkdir -p /var/www/acme
  printf 'server {\n    listen 80;\n    listen [::]:80;\n    server_name stats.rawfootage.nl;\n    location /.well-known/acme-challenge/ { root /var/www/acme; }\n    location / { return 404; }\n}\n' | sudo tee "$VHOST" >/dev/null
  sudo ln -sf "$VHOST" /etc/nginx/sites-enabled/
  sudo nginx -t && sudo systemctl reload nginx
  sudo certbot certonly --webroot -w /var/www/acme -d stats.rawfootage.nl --non-interactive --agree-tos --keep-until-expiring
fi
sudo cp "$HERE/stats.rawfootage.nl.conf" "$VHOST"
sudo ln -sf "$VHOST" /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

echo "== 2. Umami websites, team and office access"
mkdir -p ~/umami
python3 "$HERE/umami_sites.py" --sites "$HERE/sites.txt" --map-out /tmp/umami-sites.conf --api-key-file "$KEYFILE"

echo "== 3. nginx: inject the tracker"
mkdir -p ~/backups/nginx-umami-$STAMP
sudo cp -a /etc/nginx/sites-available/. ~/backups/nginx-umami-$STAMP/
[ -f "$MAP" ] && sudo cp "$MAP" ~/backups/nginx-umami-$STAMP/umami-sites.conf.bak || true
sudo install -m 644 /tmp/umami-sites.conf "$MAP"; rm -f /tmp/umami-sites.conf
sudo tee "$SNIPPET" >/dev/null <<'NGX'
# Umami tracker for hosted sites: $umami_tag comes from conf.d/umami-sites.conf (empty for other hosts).
sub_filter '</head>' '$umami_tag</head>';
sub_filter_once on;
sub_filter_last_modified on;
NGX
changed=()
for f in /etc/nginx/sites-enabled/*; do
  real=$(readlink -f "$f")
  case "$(basename "$real")" in stats.*) continue;; esac
  sudo grep -q 'snippets/umami.conf' "$real" && continue
  sudo grep -q 'server_name' "$real" || continue
  sudo sed -i -E "s|^([[:space:]]*)server_name[^;]*;|&\n\1include $SNIPPET;|" "$real"
  changed+=("$real")
done
if sudo nginx -t 2>/tmp/nginx-test.log; then
  sudo systemctl reload nginx
  echo "   snippet included in ${#changed[@]} vhost(s)"
else
  echo "   nginx -t FAILED, rolling back"; cat /tmp/nginx-test.log
  for r in "${changed[@]}"; do sudo cp -a ~/backups/nginx-umami-$STAMP/"$(basename "$r")" "$r"; done
  sudo rm -f "$MAP" "$SNIPPET"
  sudo nginx -t && sudo systemctl reload nginx
  exit 1
fi

echo "== 4. office.rawfootage.nl"
if ! sudo grep -q '^UMAMI_API_KEY=' "$OFFICE_ENV"; then
  { echo; echo "# Umami (visitor stats on /hosting), read-only key of the Umami user 'office'";
    echo "UMAMI_URL=https://stats.rawfootage.nl"; echo "UMAMI_API_KEY=$(cat "$KEYFILE")"; } | sudo tee -a "$OFFICE_ENV" >/dev/null
  echo "   UMAMI_URL and UMAMI_API_KEY added to $OFFICE_ENV"
fi
if [ -d ~/rawfootage-office ]; then
  (cd ~/rawfootage-office && git pull -q && docker compose up -d --build >/dev/null && echo "   office rebuilt")
fi

echo "== 5. check"
sleep 2
while read -r d; do
  case "$d" in ''|'#'*) continue;; esac
  html=$(curl -sL -m 10 -A 'Mozilla/5.0 umami-check' "https://$d/" || true)
  csp=$(curl -sIL -m 10 "https://$d/" | tr -d '\r' | grep -i '^content-security-policy' | grep -iE 'script-src|default-src' || true)
  if grep -q 'stats.rawfootage.nl/script.js' <<<"$html"; then s="tracker ok"; else s="NO tracker (hosted elsewhere or compressed upstream)"; fi
  if [ -n "$csp" ] && ! grep -q 'stats.rawfootage.nl' <<<"$csp"; then s="$s, CSP blocks it"; fi
  printf '   %-24s %s\n' "$d" "$s"
done < "$HERE/sites.txt"
echo "== done. Dashboard: https://stats.rawfootage.nl"
