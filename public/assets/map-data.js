/* Map data for nieuwmathenesse.nl
   Area outlines: CBS Wijken en Buurten 2023 (via PDOK), simplified. Merwehaven outline is indicative.
   Points: geocoded with PDOK Locatieserver. Edit texts here; no build step needed. */
window.NM_MAP = {
  center: [51.9085, 4.4215],
  zoom: 15,
  areas: [
    {
      id: "glas", color: "#2c6e5f",
      coords: [[51.91467,4.40414],[51.91458,4.4058],[51.91448,4.40744],[51.9143,4.40883],[51.9142,4.4104],[51.91401,4.41188],[51.91391,4.41274],[51.91374,4.41255],[51.91342,4.41245],[51.91327,4.41224],[51.91314,4.41203],[51.91208,4.40916],[51.9121,4.40879],[51.91185,4.40809],[51.91129,4.40791],[51.91083,4.40643],[51.91112,4.40624],[51.91183,4.4055],[51.91332,4.40379],[51.91368,4.403],[51.91394,4.40179],[51.91424,4.40193],[51.91431,4.40234],[51.91457,4.40313],[51.91467,4.40345],[51.9147,4.40377]],
      nl: { name: "Glasbuurt", city: "Schiedam", status: "In aanbouw",
        facts: ["~1.300 woningen: 738 in Glasbuurt-West, 500 tot 580 in Glasbuurt-Oost", "Minimaal 30% sociale huur, o.a. 137 woningen van Woonplus", "Circa 80 seniorenwoningen met zorg", "Zo'n 31.000 m² voor bedrijven, horeca, cultuur en diensten", "Glaspark, autoluw, parkeren in buurtgarages", "Monumentale fabrieksgebouwen en silo's blijven; hotel bij de silo's in onderzoek"],
        next: "ENTREE in aanbouw, KAFT in verkoop, GLOED in voorbereiding. Ontwikkelaar Glasbuurt-Oost wordt in 2027 gezocht.",
        links: [["De Glasfabriek", "https://www.deglasfabriek.com/"], ["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]] },
      en: { name: "Glasbuurt", city: "Schiedam", status: "Under construction",
        facts: ["~1,300 homes: 738 in Glasbuurt-West, 500 to 580 in Glasbuurt-Oost", "At least 30% social rent, including 137 Woonplus homes", "About 80 senior homes with care", "About 31,000 m² for business, food and drink, culture and services", "Glaspark, low-traffic, parking in neighbourhood garages", "Listed factory buildings and silos stay; a hotel at the silos is being studied"],
        next: "ENTREE under construction, KAFT on sale, GLOED in preparation. A developer for Glasbuurt-Oost will be selected in 2027.",
        links: [["De Glasfabriek", "https://www.deglasfabriek.com/"], ["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]] }
    },
    {
      id: "sdam", color: "#b49a74",
      coords: [[51.91205,4.40908],[51.91041,4.40954],[51.90985,4.41],[51.91027,4.41135],[51.90855,4.41274],[51.90768,4.41345],[51.90743,4.41337],[51.90688,4.41362],[51.90649,4.41406],[51.90535,4.41535],[51.90503,4.41568],[51.90242,4.41234],[51.90076,4.41371],[51.90011,4.41084],[51.89987,4.40976],[51.90165,4.40953],[51.90523,4.40879],[51.90578,4.4087],[51.90785,4.40846],[51.90918,4.40755],[51.91083,4.40643],[51.9112,4.40769],[51.91178,4.408],[51.9121,4.40879]],
      nl: { name: "Distilleercluster & werkgebied", city: "Schiedam", status: "Blijft werkgebied",
        facts: ["Zeven Schiedamse distilleerderijen", "Plannen voor rondleidingen, workshops, proeverijen en evenementen", "Werkgebieden Gusto en Nieuwe Maas worden gemoderniseerd en verduurzaamd"],
        next: "Uitwerking in het Ruimtelijk Raamwerk fase 2, samen met bedrijven en bewoners.",
        links: [["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]] },
      en: { name: "Distillery cluster & work area", city: "Schiedam", status: "Remains a work area",
        facts: ["Seven Schiedam distilleries", "Plans for tours, workshops, tastings and events", "Gusto and Nieuwe Maas work areas are being modernised and made more sustainable"],
        next: "Worked out in Spatial Framework phase 2, together with businesses and residents.",
        links: [["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]] }
    },
    {
      id: "rdam", color: "#b9482a",
      coords: [[51.91395,4.41353],[51.91392,4.41496],[51.91381,4.4168],[51.91352,4.42145],[51.91321,4.42649],[51.91312,4.42814],[51.91303,4.43007],[51.91243,4.43039],[51.91252,4.43164],[51.91244,4.43224],[51.91203,4.43273],[51.91165,4.43307],[51.91084,4.43355],[51.91034,4.43376],[51.91016,4.43424],[51.90954,4.43519],[51.90861,4.43654],[51.90791,4.43769],[51.90716,4.43883],[51.90633,4.44009],[51.90578,4.44084],[51.90536,4.43992],[51.90459,4.438],[51.90424,4.43727],[51.90385,4.4363],[51.90287,4.43578],[51.90196,4.43551],[51.90207,4.43442],[51.90218,4.43329],[51.9023,4.43145],[51.90241,4.42846],[51.90241,4.42626],[51.90234,4.42478],[51.90223,4.4233],[51.90207,4.42152],[51.90186,4.41984],[51.90148,4.41753],[51.90116,4.41581],[51.90076,4.41371],[51.90242,4.41234],[51.90503,4.41568],[51.90649,4.41406],[51.90728,4.4133],[51.90752,4.41341],[51.90854,4.41274],[51.91027,4.41135],[51.9099,4.41016],[51.91041,4.40954],[51.91205,4.40908],[51.91307,4.41183],[51.91329,4.4123],[51.91364,4.4125],[51.91387,4.41266]],
      nl: { name: "Nieuw-Mathenesse (M4H)", city: "Rotterdam-Delfshaven", status: "Transformatie",
        facts: ["Ooit een van de grootste fruithavens ter wereld", "Rotterdam Makers District: makers, ateliers, horeca en cultuur", "Ruim 1.200 bewoners (CBS 2023)", "Metro A, B en C en trams 21 en 24 via het Marconiplein"],
        next: "De Merwehaven is het eerste deel dat een woonwijk wordt.",
        links: [["Wonen in Rotterdam", "https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/"]] },
      en: { name: "Nieuw-Mathenesse (M4H)", city: "Rotterdam-Delfshaven", status: "Transformation",
        facts: ["Once one of the world's largest fruit harbours", "Rotterdam Makers District: makers, studios, food and drink, culture", "Just over 1,200 residents (CBS 2023)", "Metro A, B and C and trams 21 and 24 via Marconiplein"],
        next: "Merwehaven is the first part to become a residential area.",
        links: [["Wonen in Rotterdam", "https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/"]] }
    },
    {
      id: "merwe", color: "#e07a52", dashed: true,
      coords: [[51.91395,4.41353],[51.91392,4.41496],[51.91381,4.4168],[51.91352,4.42145],[51.9133,4.4240],[51.9023,4.4242],[51.90207,4.42152],[51.90186,4.41984],[51.90148,4.41753],[51.90116,4.41581],[51.90076,4.41371],[51.90242,4.41234],[51.90503,4.41568],[51.90649,4.41406],[51.90728,4.4133],[51.90752,4.41341],[51.90854,4.41274],[51.91027,4.41135],[51.9099,4.41016],[51.91041,4.40954],[51.91205,4.40908],[51.91307,4.41183],[51.91329,4.4123],[51.91364,4.4125],[51.91387,4.41266]],
      nl: { name: "Merwehaven", city: "Rotterdam", status: "Gepland",
        facts: ["Zo'n 2.500 woningen in alle prijsklassen", "Zo'n 30.000 m² voor kleine bedrijven", "Gepland: school, huisarts, park en buurtsupermarkt", "Groene wandel- en fietsroutes", "Floating Farm aan de kop van de haven"],
        next: "Eerste woningen in voorbereiding; prijzen en aantallen zijn nog indicatief.",
        links: [["Wonen in Rotterdam", "https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/"]],
        note: "Grens bij benadering" },
      en: { name: "Merwehaven", city: "Rotterdam", status: "Planned",
        facts: ["Around 2,500 homes in all price ranges", "About 30,000 m² for small businesses", "Planned: school, GP practice, park and neighbourhood supermarket", "Green walking and cycling routes", "Floating Farm at the head of the harbour"],
        next: "First homes in preparation; prices and numbers are still indicative.",
        links: [["Wonen in Rotterdam", "https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/"]],
        note: "Approximate boundary" }
    }
  ],
  categories: [
    { id: "wonen", color: "#2c6e5f", nl: "Wonen", en: "Housing" },
    { id: "werk", color: "#12202a", nl: "Werk & makers", en: "Work & makers" },
    { id: "winkels", color: "#8a5a9e", nl: "Winkels & horeca", en: "Shops & food" },
    { id: "voorz", color: "#b9482a", nl: "Voorzieningen", en: "Amenities" },
    { id: "groen", color: "#4c8a3c", nl: "Groen", en: "Green" },
    { id: "ov", color: "#1f6fb2", nl: "OV", en: "Transit" }
  ],
  points: [
    { cat: "wonen", ll: [51.91257, 4.40700], nl: ["De Glasfabriek, verkoopkantoor", "Buitenhavenweg 116. Informatie over ENTREE, KAFT en GLOED."], en: ["De Glasfabriek sales office", "Buitenhavenweg 116. Information on ENTREE, KAFT and GLOED."], url: "https://www.deglasfabriek.com/" },
    { cat: "werk", ll: [51.91178, 4.40607], nl: ["De Kuyper", "Distilleerderij aan de Buitenhavenweg, sinds 1911 in Schiedam."], en: ["De Kuyper", "Distillery on the Buitenhavenweg, in Schiedam since 1911."] },
    { cat: "werk", ll: [51.90765, 4.40763], nl: ["Nolet", "Distilleerderij aan de Hoofdstraat."], en: ["Nolet", "Distillery on the Hoofdstraat."] },
    { cat: "werk", ll: [51.90958, 4.43488], nl: ["Studio Roosegaarde", "De Droomfabriek, in een glasfabriek uit 1937."], en: ["Studio Roosegaarde", "The Dream Factory, in a 1937 glass factory."] },
    { cat: "werk", ll: [51.90924, 4.43125], nl: ["Atelier Van Lieshout & Brutus", "Atelier van Joep van Lieshout en tentoonstellingsruimte Brutus."], en: ["Atelier Van Lieshout & Brutus", "Joep van Lieshout's studio and the Brutus exhibition space."] },
    { cat: "werk", ll: [51.90850, 4.43466], nl: ["Keilewerf", "Broedplaats met ateliers en werkplaatsen."], en: ["Keilewerf", "Creative hub with studios and workshops."] },
    { cat: "winkels", ll: [51.91567, 4.39791], nl: ["Hoogstraat, Schiedam", "Winkelstraat in de historische binnenstad, op loopafstand."], en: ["Hoogstraat, Schiedam", "Shopping street in the historic centre, within walking distance."] },
    { cat: "winkels", ll: [51.91688, 4.44551], nl: ["Mathenesserplein", "Winkelplein aan de Rotterdamse kant."], en: ["Mathenesserplein", "Shopping square on the Rotterdam side."] },
    { cat: "voorz", ll: [51.91809, 4.40362], nl: ["Stadskantoor Schiedam", "Stadserf 1. Gemeente, telefoon 14 010."], en: ["Schiedam city office", "Stadserf 1. Municipality, phone 14 010."] },
    { cat: "groen", ll: [51.91030, 4.42927], nl: ["Voedseltuin Rotterdam", "Moestuin van vrijwilligers tussen de havenloodsen."], en: ["Voedseltuin Rotterdam", "Volunteer-run food garden between the port warehouses."] },
    { cat: "groen", ll: [51.91070, 4.44000], nl: ["Dakpark", "Park op het dak van een winkelstrook langs de Vierhavensstraat."], en: ["Dakpark", "Rooftop park along the Vierhavensstraat."] },
    { cat: "winkels", ll: [51.91268, 4.41411], nl: ["Floating Farm", "Drijvende stadsboerderij aan de kop van de Merwehaven. Sinds 2026 zonder eigen koeien: nu kaas, kefir, pesto, thee en zoutmengsels met kruiden en bloemen uit eigen teelt, plus zuivel van een boerderij bij Rotterdam. De ligplaats loopt volgens berichten tot begin 2028."], en: ["Floating Farm", "Floating urban farm at the head of Merwehaven. No cows of its own since 2026: it now sells cheese, kefir, pesto, tea and salt blends made with home-grown herbs and flowers, plus dairy from a farm near Rotterdam. Its mooring reportedly runs until early 2028."] },
    { cat: "groen", ll: [51.90620, 4.42720], nl: ["Getijdepark Keilehaven", "Negen getijdenterrassen in de Keilehaven: het water stijgt en daalt twee keer per dag zo'n anderhalve meter. Plek voor brakwaterplanten, vissen en vogels zoals lepelaars. Geopend in juli 2024."], en: ["Keilehaven Tidal Park", "Nine tidal terraces in the Keilehaven: the water rises and falls about 1.5 metres twice a day. Home to brackish-water plants, fish and birds such as spoonbills. Opened in July 2024."] },
    { cat: "ov", ll: [51.91365, 4.43312], nl: ["Marconiplein", "Metro A, B en C, trams 21 en 24."], en: ["Marconiplein", "Metro A, B and C, trams 21 and 24."] },
    { cat: "ov", ll: [51.92131, 4.40741], nl: ["Station Schiedam Centrum", "Trein, metro en tram. Zo'n vijf minuten fietsen."], en: ["Schiedam Centrum station", "Train, metro and tram. About five minutes by bike."] }
  ]
};
