# nieuwmathenesse.nl

Independent bilingual (NL/EN) info site about the new Glasbuurt / Nieuw-Mathenesse neighbourhood
(Schiedam) and neighbouring Merwehaven (M4H, Rotterdam). Also advertises the domains for sale.

- `public/` is the webroot (static, no build step on the server)
- `src/build.py` generates `public/index.html`, `public/en/index.html`, `404.html`, sitemap etc. All copy lives in `CONTENT` there.
- `public/assets/site.css` is hand-written, `site.js` only toggles the mobile menu
- Fonts: Archivo variable (OFL), self-hosted woff2. Images: inline SVG; `og.webp` for social previews.
- No cookies, no trackers, no third-party requests.

## Edit content
```
python3 src/build.py
git commit -am "..." && git push
# VPS
git -C /var/www/nieuwmathenesse.nl pull
```

## Hosting
- VPS 159.195.77.97, nginx vhost `deploy/nginx.conf`, root `/var/www/nieuwmathenesse.nl/public`
- `nieuw-mathenesse.nl` and `www.*` 301 to `https://nieuwmathenesse.nl`
- One-time setup: `bash deploy/setup.sh` (DNS via mijn.host API, Let's Encrypt, nginx)
- DNS only: `python3 deploy/mijnhost_dns.py` (dry run) / `--apply`
- Mail: `info@nieuwmathenesse.nl` is a forwarder to matthijs@rawfootage.nl on the mijn.host package
  (MX/SPF copied from roffanova.nl). `nieuw-mathenesse.nl` has no mail (SPF -all, DMARC reject).
