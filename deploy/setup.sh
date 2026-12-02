#!/usr/bin/env bash
# One-time setup of nieuwmathenesse.nl on the Netcup VPS. Run as tiski:
#
#   curl is not needed, just:
#   git clone https://github.com/xchng/nieuwmathenesse.nl /tmp/nm && bash /tmp/nm/deploy/setup.sh
#
# Steps (each is safe to re-run):
#   1. checkout in /var/www/nieuwmathenesse.nl (git dir in ~/sites/nieuwmathenesse.nl.git, same as the other static sites)
#   2. DNS via mijn.host API (dry run first, asks before writing)
#   3. wait until both domains resolve to this VPS
#   4. temporary HTTP vhost -> Let's Encrypt cert for all 4 names (webroot) -> final vhost with redirects
# Afterwards, deploys are just: git -C /var/www/nieuwmathenesse.nl pull
set -euo pipefail
export PATH="$PATH:/usr/sbin:/sbin"

SITE=nieuwmathenesse.nl
ALIAS=nieuw-mathenesse.nl
WEBROOT=/var/www/$SITE
GITDIR=$HOME/sites/$SITE.git
REPO=https://github.com/xchng/$SITE
IP=159.195.77.97
EMAIL=matthijs@rawfootage.nl
NAMES=("$SITE" "www.$SITE" "$ALIAS" "www.$ALIAS")

say() { printf '\n\033[1;32m==> %s\033[0m\n' "$*"; }

# 1. checkout ------------------------------------------------------------------
say "1/4 checkout $WEBROOT"
if [ -e "$WEBROOT/.git" ]; then
  git -C "$WEBROOT" pull --ff-only
else
  sudo mkdir -p "$WEBROOT"
  sudo chown tiski:www-data "$WEBROOT"
  mkdir -p "$HOME/sites"
  git clone --separate-git-dir="$GITDIR" "$REPO" "$WEBROOT"
  chmod 600 "$WEBROOT/.git"
fi

# 2. DNS -------------------------------------------------------------------------
say "2/4 DNS via mijn.host (dry run)"
python3 "$WEBROOT/deploy/mijnhost_dns.py"
read -r -p "Write these DNS records? [y/N] " ok
if [[ "$ok" =~ ^[Yy]$ ]]; then
  python3 "$WEBROOT/deploy/mijnhost_dns.py" --apply
else
  echo "Skipped DNS write (assuming records are already correct)."
fi

# 3. wait for DNS ----------------------------------------------------------------
say "3/4 waiting for DNS -> $IP"
for n in "${NAMES[@]}"; do
  for i in $(seq 1 60); do
    got=$(dig +short A "$n" @1.1.1.1 | tail -n1)
    [ "$got" = "$IP" ] && { echo "  $n -> $got"; break; }
    [ "$i" = 60 ] && { echo "  $n still resolves to '${got:-nothing}' after 10 min, aborting. Re-run later."; exit 1; }
    sleep 10
  done
done

# 4. nginx + cert ----------------------------------------------------------------
say "4/4 nginx + Let's Encrypt"
if [ ! -f "/etc/letsencrypt/live/$SITE/fullchain.pem" ]; then
  sudo tee /etc/nginx/sites-available/$SITE >/dev/null <<EOF
server {
    listen 80;
    listen [::]:80;
    server_name ${NAMES[*]};
    root $WEBROOT/public;
    location / { try_files \$uri \$uri/ =404; }
}
EOF
  sudo ln -sf /etc/nginx/sites-available/$SITE /etc/nginx/sites-enabled/$SITE
  sudo nginx -t && sudo systemctl reload nginx
  args=(); for n in "${NAMES[@]}"; do args+=(-d "$n"); done
  sudo certbot certonly --webroot -w "$WEBROOT/public" --cert-name "$SITE" \
       "${args[@]}" --email "$EMAIL" --agree-tos --no-eff-email --non-interactive
fi
if [ ! -f /etc/letsencrypt/options-ssl-nginx.conf ]; then
  echo "options-ssl-nginx.conf missing, writing a sane default"
  sudo tee /etc/letsencrypt/options-ssl-nginx.conf >/dev/null <<'EOF'
ssl_session_cache shared:le_nginx_SSL:10m;
ssl_session_timeout 1440m;
ssl_session_tickets off;
ssl_protocols TLSv1.2 TLSv1.3;
ssl_prefer_server_ciphers off;
EOF
fi
sudo cp "$WEBROOT/deploy/nginx.conf" /etc/nginx/sites-available/$SITE
sudo ln -sf /etc/nginx/sites-available/$SITE /etc/nginx/sites-enabled/$SITE
sudo nginx -t && sudo systemctl reload nginx

say "checks"
for u in "https://$SITE/" "https://$SITE/en/" "https://www.$SITE/" "http://$ALIAS/" "https://$ALIAS/en/" "https://www.$ALIAS/"; do
  printf '  %-36s ' "$u"; curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' "$u"
done
echo
echo "Done. Deploy updates with: git -C $WEBROOT pull"
