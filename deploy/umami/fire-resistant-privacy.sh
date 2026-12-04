#!/usr/bin/env bash
# fire-resistant.nl: drop Google Analytics (Site Kit + old UA code in theme options),
# publish a privacy statement at /privacy/ and link it in the footer copyright text.
# Dry run by default; APPLY=1 to change. Takes a DB backup first when applying.
set -euo pipefail
cd /var/www/fire-resistant.nl/public
WP() { wp "$@" 2>/dev/null; }
APPLY=${APPLY:-0}

echo "== theme options that hold a Google code or the copyright text"
WP eval '$o=get_option("INOVADO_options"); foreach((array)$o as $k=>$v){ if(is_string($v) && (preg_match("/UA-49|GT-5N|gtag|google-analytics/i",$v) || $k==="textarea_copyright")) echo "$k: ".substr(preg_replace("/\s+/"," ",$v),0,160)."\n"; }'
echo "== copyright template"; grep -rnE "Copyright.*Fire Resistant BV|Fire Resistant BV.*Copyright" wp-content/themes/inovado_child wp-content/themes/inovado 2>/dev/null | head -3; ls -l $(grep -rlE "Copyright.*Fire Resistant BV" wp-content/themes/inovado_child wp-content/themes/inovado 2>/dev/null | head -1) 2>/dev/null || true
echo "== existing privacy page"; WP post list --post_type=page --name=privacy --fields=ID,post_status --format=csv || true
[ "$APPLY" = 1 ] || { echo; echo "Dry run. Rerun with APPLY=1 to make the changes."; exit 0; }

b=~/backups/fire-resistant-$(date +%Y%m%d-%H%M).sql; mkdir -p ~/backups; WP db export "$b" >/dev/null && echo "backup: $b"
WP plugin deactivate google-site-kit && echo "Site Kit deactivated"
WP eval '$o=get_option("INOVADO_options"); if(!empty($o["textarea_trackingcode"])){ $o["textarea_trackingcode"]=""; update_option("INOVADO_options",$o); echo "cleared textarea_trackingcode\n"; }'
# The live footer text comes from the child theme template, not from textarea_copyright.
tpl=$(grep -rlE "Copyright.*Fire Resistant BV|Fire Resistant BV.*Copyright" wp-content/themes/inovado_child wp-content/themes/inovado 2>/dev/null | head -1 || true)
if [ -z "$tpl" ]; then echo "CHECK: copyright template not found, footer link not added"
elif grep -q '/privacy/' "$tpl"; then echo "footer link already in $tpl"
elif [ -w "$tpl" ]; then cp "$tpl" ~/backups/$(basename "$tpl").bak-$(date +%Y%m%d)
  perl -0pi -e 's{(Copyright.*?Fire Resistant BV)}{$1 | <a href="/privacy/">Privacy</a>}s' "$tpl" && echo "footer link added in $tpl"
else echo "CHECK: $tpl not writable for $(whoami); run: sudo -u www-data perl -0pi -e 's{(Copyright.*?Fire Resistant BV)}{\$1 | <a href=\"/privacy/\">Privacy</a>}s' $tpl"; fi

read -r -d '' BODY <<'HTML' || true
<p><em>Laatst bijgewerkt: 4 december 2026</em></p>
<p>Fire Resistant BV gaat zorgvuldig om met uw persoonsgegevens. Op deze pagina leest u welke gegevens wij via deze website verwerken, waarom, en welke rechten u heeft.</p>
<h2>Wie zijn wij</h2>
<p>Fire Resistant BV, Noordkade 42, 2741 EW Waddinxveen. Telefoon +31 (0)182 - 441460, e-mail <a href="mailto:info@fire-resistant.nl">info@fire-resistant.nl</a>. Wij zijn verantwoordelijk voor de verwerking van uw gegevens.</p>
<h2>Welke gegevens en waarom</h2>
<p>Deze website heeft geen contactformulier. Als u ons belt of mailt, gebruiken wij uw naam, contactgegevens en uw vraag alleen om u te antwoorden en, als u klant wordt, om uw bestelling of opdracht uit te voeren.</p>
<h2>Hoe lang bewaren wij gegevens</h2>
<p>Wij bewaren gegevens niet langer dan nodig. Gegevens die bij een bestelling of factuur horen, bewaren wij zeven jaar vanwege de fiscale bewaarplicht.</p>
<h2>Bezoekersstatistieken en cookies</h2>
<p>Wij tellen bezoeken aan deze website met Umami, zonder cookies, zonder IP-adressen op te slaan en zonder profielen van bezoekers. De gegevens staan op een server van onze webbeheerder en worden niet met derden gedeeld. Deze website plaatst geen tracking- of advertentiecookies.</p>
<p>Voor de vormgeving laadt de website lettertypen van Google, en op de contactpagina staat een kaart van Google Maps. Daarbij ziet Google het IP-adres van uw apparaat.</p>
<h2>Met wie delen wij gegevens</h2>
<p>Wij verkopen uw gegevens niet. Wij delen ze alleen als dat nodig is voor de uitvoering van een bestelling, of met onze webbeheerder, die de website en e-mail technisch verzorgt.</p>
<h2>Uw rechten</h2>
<p>U heeft het recht om uw gegevens in te zien, te laten corrigeren of te laten verwijderen, en om bezwaar te maken tegen het gebruik ervan. Stuur hiervoor een e-mail naar <a href="mailto:info@fire-resistant.nl">info@fire-resistant.nl</a>; wij reageren binnen een maand. Bent u niet tevreden over hoe wij met uw gegevens omgaan, dan kunt u een klacht indienen bij de <a href="https://autoriteitpersoonsgegevens.nl">Autoriteit Persoonsgegevens</a>.</p>
<h2>Beveiliging</h2>
<p>De website gebruikt een beveiligde verbinding (https). Wij nemen passende maatregelen om uw gegevens te beschermen tegen verlies en onbevoegd gebruik.</p>
HTML
id=$(WP post list --post_type=page --name=privacy --field=ID | head -1)
if [ -z "$id" ]; then id=$(WP post create --post_type=page --post_status=publish --post_title=Privacyverklaring --post_name=privacy --post_content="$BODY" --porcelain); echo "privacy page created: $id"; else echo "privacy page exists: $id (left alone)"; fi
WP cache flush >/dev/null || true
h=$(curl -s "https://www.fire-resistant.nl/?nc=$RANDOM")
grep -qE 'UA-49|GT-5N|googletagmanager' <<<"$h" && echo "CHECK: Google tag still present" || echo "check: no Google tags"
grep -q 'stats.rawfootage.nl' <<<"$h" && echo "check: Umami present"
grep -q '/privacy/' <<<"$h" && echo "check: footer link present" || echo "CHECK: footer link missing"
echo "check: /privacy/ -> $(curl -s -o /dev/null -w '%{http_code}' https://www.fire-resistant.nl/privacy/)"
