#!/usr/bin/env bash
# One-time Umami setup on the VPS. Run as tiski from the repo checkout:
#   bash /var/www/nieuwmathenesse.nl/deploy/umami/setup.sh
# Prerequisite: DNS A record stats.nieuwmathenesse.nl -> 159.195.77.97
set -euo pipefail
export PATH="$PATH:/usr/sbin:/sbin"
REPO=/var/www/nieuwmathenesse.nl
mkdir -p ~/umami
cp "$REPO/deploy/umami/docker-compose.yml" ~/umami/
if [ ! -f ~/umami/.env ]; then
  umask 077
  printf 'UMAMI_DB_PASSWORD=%s\nAPP_SECRET=%s\n' "$(openssl rand -hex 24)" "$(openssl rand -hex 32)" > ~/umami/.env
fi
cd ~/umami && docker compose up -d
[ -d /etc/letsencrypt/live/stats.nieuwmathenesse.nl ] || sudo certbot certonly --nginx -d stats.nieuwmathenesse.nl --non-interactive --agree-tos
sudo cp "$REPO/deploy/umami/stats.nieuwmathenesse.nl.conf" /etc/nginx/sites-available/
sudo ln -sf /etc/nginx/sites-available/stats.nieuwmathenesse.nl.conf /etc/nginx/sites-enabled/
sudo cp "$REPO/deploy/nginx.conf" /etc/nginx/sites-available/nieuwmathenesse.nl
sudo ln -sf /etc/nginx/sites-available/nieuwmathenesse.nl /etc/nginx/sites-enabled/nieuwmathenesse.nl
sudo nginx -t && sudo systemctl reload nginx
echo "Umami running. Open https://stats.nieuwmathenesse.nl (login admin / umami) and change the password right away."
