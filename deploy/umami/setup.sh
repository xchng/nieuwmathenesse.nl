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
# HTTPS certificate: temporary HTTP-only vhost for the ACME challenge, then the webroot method
# (same method as the main site, no certbot nginx plugin needed)
if ! sudo test -f /etc/letsencrypt/live/stats.nieuwmathenesse.nl/fullchain.pem; then
  sudo mkdir -p /var/www/acme
  sudo tee /etc/nginx/sites-available/stats.nieuwmathenesse.nl.conf >/dev/null <<'NGX'
server {
    listen 80;
    listen [::]:80;
    server_name stats.nieuwmathenesse.nl;
    location /.well-known/acme-challenge/ { root /var/www/acme; }
    location / { return 404; }
}
NGX
  sudo ln -sf /etc/nginx/sites-available/stats.nieuwmathenesse.nl.conf /etc/nginx/sites-enabled/
  sudo nginx -t && sudo systemctl reload nginx
  sudo certbot certonly --webroot -w /var/www/acme -d stats.nieuwmathenesse.nl \
    --non-interactive --agree-tos --keep-until-expiring
fi
sudo cp "$REPO/deploy/umami/stats.nieuwmathenesse.nl.conf" /etc/nginx/sites-available/
sudo ln -sf /etc/nginx/sites-available/stats.nieuwmathenesse.nl.conf /etc/nginx/sites-enabled/
sudo cp "$REPO/deploy/nginx.conf" /etc/nginx/sites-available/nieuwmathenesse.nl
sudo ln -sf /etc/nginx/sites-available/nieuwmathenesse.nl /etc/nginx/sites-enabled/nieuwmathenesse.nl
sudo nginx -t && sudo systemctl reload nginx
curl -sfI https://stats.nieuwmathenesse.nl/ >/dev/null && echo "HTTPS OK" || echo "HTTPS check failed, see above"
echo "Umami running. Open https://stats.nieuwmathenesse.nl (login admin / umami) and change the password right away."
