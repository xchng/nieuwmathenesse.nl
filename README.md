# nieuwmathenesse.nl

Independent bilingual (NL/EN) info site about the new Glasbuurt / Nieuw-Mathenesse neighbourhood
(Schiedam) and neighbouring Merwehaven (M4H, Rotterdam). Also advertises the domains for sale.

- `public/` is the webroot (static, no build step on the server)
- `src/build.py` generates `public/index.html`, `public/en/index.html`, `404.html`, sitemap etc. All copy lives in `CONTENT` there.
- Colours: `src/tokens.py` generates `public/assets/tokens.css` (Material 3 style `--md-sys-color-*` tokens, light + dark scheme) from four seed colours with Google's Material Color Utilities (`pip install materialyoucolor`). Change a seed there and rebuild.
- `public/assets/site.css` is hand-written and only uses the tokens; `site.js` only toggles the mobile menu
- Fonts: Archivo variable (OFL), self-hosted woff2. Images: inline SVG. Social previews: `og-nl|og-en .jpg/.webp`, rendered from the skyline by `src/og.py` (JPEG is used in og:image because not every share crawler renders WebP; bump `OG_V` in build.py after regenerating).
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
- One-time setup: `bash deploy/setup.sh` (waits for DNS, Let's Encrypt, nginx)
- DNS (mijn.host panel): A `@` and `*` -> VPS on both domains, AAAA removed
- Mail: info@ on the main domain is a free mijn.host domain forwarder to the RAW Footage inbox (MX h52.mijn.host)

## Bezoekersstatistieken (Umami)

Cookieless, self-hosted. Dashboard op https://stats.nieuwmathenesse.nl, tracker first-party via `/u.js` en `/api/send` (geproxied in `deploy/nginx.conf`, dus geen extra host in de CSP).

1. DNS: A-record `stats.nieuwmathenesse.nl` -> 159.195.77.97.
2. VPS: `git -C /var/www/nieuwmathenesse.nl pull && bash /var/www/nieuwmathenesse.nl/deploy/umami/setup.sh`
3. Inloggen met admin / umami, wachtwoord direct wijzigen, website `nieuwmathenesse.nl` toevoegen.
4. Website-id in `UMAMI_ID` in `src/build.py` zetten en builden: de tag en de privacytekst schakelen dan mee.
5. Voor geïnteresseerde kopers: Share URL aanzetten bij de website (alleen-lezen dashboard).

### Alle gehoste sites (stats.rawfootage.nl)

Dezelfde Umami telt ook de andere sites op de VPS, onder `stats.rawfootage.nl`. `deploy/umami/all-sites.sh`
maakt per domein uit `deploy/umami/sites.txt` een website in het team "RAW Footage hosting", een view-only
gebruiker `office` met API-key voor office.rawfootage.nl, en laat nginx de tracker in elke pagina zetten
(`sub_filter` op `</head>`, hostnaam → tag via `conf.d/umami-sites.conf`). Opnieuw draaien na een nieuwe site in
`sites.txt` is veilig.
