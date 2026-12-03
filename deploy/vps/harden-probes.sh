#!/usr/bin/env bash
# VPS-wide hardening against secret/config scanners (.env, .git, wp-config, phpinfo ...).
#  1. nginx: snippet that answers dotfile paths with 403, included in every enabled vhost
#     that serves an app (one include per server block). Backups + automatic rollback.
#  2. fail2ban: jail "nginx-probe" bans an IP for 24h after 3 such requests in 10 minutes.
# Safe to run more than once. Run as tiski:
#   bash /var/www/nieuwmathenesse.nl/deploy/vps/harden-probes.sh
set -euo pipefail
export PATH="$PATH:/usr/sbin:/sbin"
STAMP=$(date +%Y%m%d-%H%M%S)
BACKUP=~/backups/nginx-$STAMP
SNIPPET=/etc/nginx/snippets/deny-dotfiles.conf

echo "== 1. nginx snippet"
sudo tee "$SNIPPET" >/dev/null <<'NGX'
# Deny hidden files and directories (.env, .git, .aws ...) but keep ACME / .well-known working.
location ~ /\.(?!well-known/) { return 403; }
NGX

mkdir -p "$BACKUP"
sudo cp -a /etc/nginx/sites-available/. "$BACKUP/"
echo "   backup: $BACKUP"

changed=()
for f in /etc/nginx/sites-enabled/*; do
  real=$(readlink -f "$f")
  sudo grep -q 'deny-dotfiles.conf' "$real" && continue
  # skip vhosts that already deny dotfiles themselves
  sudo grep -qF 'location ~ /\.(?!well-known' "$real" && continue
  sudo grep -q 'server_name' "$real" || continue
  # include right after each server_name line, so it is the first regex location of every server block
  sudo sed -i -E "s|^([[:space:]]*)server_name[^;]*;|&\n\1include $SNIPPET;|" "$real"
  changed+=("$real")
done

if sudo nginx -t 2>/tmp/nginx-test.log; then
  sudo systemctl reload nginx
  echo "   included in ${#changed[@]} vhost(s):"; printf '     %s\n' "${changed[@]:-none}"
else
  echo "   nginx -t FAILED, rolling back"; cat /tmp/nginx-test.log
  for r in "${changed[@]}"; do sudo cp -a "$BACKUP/$(basename "$r")" "$r"; done
  sudo nginx -t && sudo systemctl reload nginx
  exit 1
fi

echo "== 2. fail2ban"
command -v fail2ban-client >/dev/null || sudo apt-get install -y fail2ban
sudo tee /etc/fail2ban/filter.d/nginx-probe.conf >/dev/null <<'F2B'
[Definition]
# fail2ban cuts the timestamp out before matching, leaving "[]", hence [^\]]* (zero or more)
failregex = ^<HOST> \S+ \S+ \[[^\]]*\] "(?:GET|POST|HEAD|PUT) /(?:[^" ]*/)?(?:\.env|\.git|\.svn|\.aws|\.npmrc|\.netrc|\.pypirc|\.docker|\.composer|\.config/gh|\.ssh|wp-config\.php[^" ]*|phpinfo(?:\.php)?|info\.php|_profiler/phpinfo|actuator/(?:env|configprops|threaddump|sessions)|\.DS_Store)[^" ]* HTTP/[\d.]+"
ignoreregex =
F2B
sudo tee /etc/fail2ban/jail.d/nginx-probe.local >/dev/null <<'JAIL'
[nginx-probe]
enabled  = true
port     = http,https
filter   = nginx-probe
logpath  = /var/log/nginx/*access.log
backend  = auto
maxretry = 3
findtime = 10m
bantime  = 24h
ignoreip = 127.0.0.1/8 ::1
JAIL
sudo fail2ban-client -t >/dev/null
sudo systemctl enable --now fail2ban
sudo systemctl restart fail2ban
sleep 2
echo "   filter test against current log:"
sudo fail2ban-regex /var/log/nginx/access.log /etc/fail2ban/filter.d/nginx-probe.conf | grep -E '^Lines|Failregex:' || true
sudo fail2ban-client status nginx-probe
echo "== done"
