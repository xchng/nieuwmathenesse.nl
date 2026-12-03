/* Map data for nieuwmathenesse.nl
   Area outlines: Schiedam sub-areas traced from the municipality's area map (schiedam.nl) and checked against PDOK aerial photos; Rotterdam from CBS Wijken en Buurten 2023 (via PDOK). Merwehaven outline is indicative.
   Points: OpenStreetMap (Nominatim/Overpass) and PDOK Locatieserver, checked against PDOK aerial photos; transit lines from OSM route relations, Dec 2026. Edit texts here; no build step needed. */
window.NM_MAP = {
  center: [51.9085, 4.4215],
  zoom: 15,
  areas: [
    {
      id: "gw", color: "#2c6e5f",
      coords: [[51.91347,4.40122],[51.91404,4.40275],[51.9141,4.40866],[51.91174,4.40866],[51.91166,4.40802],[51.91203,4.40789],[51.91183,4.40606],[51.91269,4.40496],[51.9126,4.40431]],
      nl: {"name": "Glasbuurt-West", "city": "Schiedam", "status": "In aanbouw", "facts": ["738 woningen, waarvan 84 in ENTREE (appartementen, herenhuizen en gezinswoningen)", "Minimaal 30% sociale huur, o.a. 137 woningen van Woonplus", "Circa 23.000 m² voor bedrijven en horeca", "Monumentale gebouwen van de glasfabriek blijven staan; hotel bij de silo's in onderzoek", "Ontwikkeld als De Glasfabriek door Blauwhoed en Dudok"], "next": "ENTREE in aanbouw, KAFT in verkoop, GLOED in voorbereiding.", "links": [["De Glasfabriek", "https://www.deglasfabriek.com/"], ["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]},
      en: {"name": "Glasbuurt-West", "city": "Schiedam", "status": "Under construction", "facts": ["738 homes, 84 of them in ENTREE (apartments, townhouses and family homes)", "At least 30% social rent, including 137 Woonplus homes", "About 23,000 m² for business and food and drink", "The listed glass factory buildings stay; a hotel at the silos is being studied", "Developed as De Glasfabriek by Blauwhoed and Dudok"], "next": "ENTREE under construction, KAFT on sale, GLOED in preparation.", "links": [["De Glasfabriek", "https://www.deglasfabriek.com/"], ["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]}
    },
    {
      id: "go", color: "#7fb8a6",
      coords: [[51.91408,4.40888],[51.91398,4.41209],[51.91309,4.41201],[51.91263,4.41067],[51.91192,4.40913],[51.91175,4.40873]],
      nl: {"name": "Glasbuurt-Oost", "city": "Schiedam", "status": "Planfase", "facts": ["500 tot 580 woningen, vooral appartementen", "Minimaal 30% sociale huur en 80 seniorenwoningen met zorg", "14.000 m² voor gemengde bedrijvigheid en voorzieningen", "Gemeente heeft voorkeursrecht op de grond (sinds 2025)"], "next": "In 2027 zoekt de gemeente een ontwikkelaar. Daarna worden omwonenden en ondernemers bij de planvorming betrokken.", "links": [["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]},
      en: {"name": "Glasbuurt-Oost", "city": "Schiedam", "status": "Planning stage", "facts": ["500 to 580 homes, mainly apartments", "At least 30% social rent and 80 senior homes with care", "14,000 m² for mixed business use and amenities", "The municipality holds a pre-emption right on the land (since 2025)"], "next": "In 2027 the municipality looks for a developer. Local residents and businesses are then involved in the plans.", "links": [["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]}
    },
    {
      id: "dc", color: "#cbb79a",
      coords: [[51.9126,4.40431],[51.91269,4.40496],[51.91183,4.40606],[51.91203,4.40789],[51.91166,4.40802],[51.91175,4.40873],[51.91128,4.40896],[51.91005,4.40941],[51.9086,4.4104],[51.90674,4.41193],[51.90576,4.40854],[51.90719,4.40823],[51.90878,4.40747],[51.91,4.40668],[51.91107,4.40564],[51.91207,4.4046]],
      nl: {"name": "Distilleercluster", "city": "Schiedam", "status": "Blijft werkgebied", "facts": ["Onderdeel van het Dutch Distillers District, langs de Buitenhaven, Lange Haven en Schie", "Zeven Schiedamse distillateurs zitten hier of aan de Buitenhaven, o.a. De Kuyper", "De Distillers Academy organiseert rondleidingen, workshops en proeverijen"], "next": "De gemeente wil het cluster behouden, de arrangementen uitbreiden en ruimte geven aan passende evenementen.", "links": [["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]},
      en: {"name": "Distillery cluster", "city": "Schiedam", "status": "Remains a work area", "facts": ["Part of the Dutch Distillers District, along the Buitenhaven, Lange Haven and Schie", "Seven Schiedam distillers are based or produce here or on the Buitenhaven, including De Kuyper", "The Distillers Academy runs tours, workshops and tastings"], "next": "The municipality wants to keep the cluster, expand what is on offer and make room for suitable events.", "links": [["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]}
    },
    {
      id: "gu", color: "#8aa0b0",
      coords: [[51.90965,4.41005],[51.91019,4.41157],[51.90784,4.41339],[51.90714,4.41321],[51.90678,4.41193],[51.90794,4.41102]],
      nl: {"name": "Gusto", "city": "Schiedam", "status": "Blijft werkgebied", "facts": ["Bedrijventerrein aan de Gustoweg, langs de Wilhelminahaven", "Wordt een modern, duurzaam bedrijventerrein: verdichten, verduurzamen en een mooiere openbare ruimte"], "next": "Uitwerking in het Ruimtelijk Raamwerk Nieuw-Mathenesse fase 2, opgesteld met omwonenden en ondernemers.", "links": [["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]},
      en: {"name": "Gusto", "city": "Schiedam", "status": "Remains a work area", "facts": ["Business park on the Gustoweg, along the Wilhelminahaven", "Becoming a modern, sustainable business park: denser, greener and with better public space"], "next": "Worked out in Spatial Framework Nieuw-Mathenesse phase 2, drawn up with residents and businesses.", "links": [["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]}
    },
    {
      id: "nm", color: "#9bb89a",
      coords: [[51.9057,4.40865],[51.90671,4.41193],[51.90705,4.41321],[51.9055,4.41521],[51.90371,4.41289],[51.9028,4.41155],[51.90207,4.41058],[51.90176,4.40862]],
      nl: {"name": "Nieuwe Maas", "city": "Schiedam", "status": "Blijft werkgebied", "facts": ["Bedrijventerrein aan de rivier, ten zuiden van het distilleercluster", "Wordt een modern, duurzaam bedrijventerrein: verdichten, verduurzamen en een mooiere openbare ruimte"], "next": "Uitwerking in het Ruimtelijk Raamwerk Nieuw-Mathenesse fase 2, opgesteld met omwonenden en ondernemers.", "links": [["Gemeente Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]},
      en: {"name": "Nieuwe Maas", "city": "Schiedam", "status": "Remains a work area", "facts": ["Business park on the river, south of the distillery cluster", "Becoming a modern, sustainable business park: denser, greener and with better public space"], "next": "Worked out in Spatial Framework Nieuw-Mathenesse phase 2, drawn up with residents and businesses.", "links": [["Municipality of Schiedam", "https://www.schiedam.nl/a-tot-z/nieuw-mathenesse"]]}
    },
    {
      id: "rdam", color: "#b9482a",
      coords: [[51.91395,4.41353],[51.91392,4.41496],[51.91381,4.4168],[51.91352,4.42145],[51.91321,4.42649],[51.91312,4.42814],[51.91303,4.43007],[51.91243,4.43039],[51.91252,4.43164],[51.91244,4.43224],[51.91203,4.43273],[51.91165,4.43307],[51.91084,4.43355],[51.91034,4.43376],[51.91016,4.43424],[51.90954,4.43519],[51.90861,4.43654],[51.90791,4.43769],[51.90716,4.43883],[51.90633,4.44009],[51.90578,4.44084],[51.90536,4.43992],[51.90459,4.438],[51.90424,4.43727],[51.90385,4.4363],[51.90287,4.43578],[51.90196,4.43551],[51.90207,4.43442],[51.90218,4.43329],[51.9023,4.43145],[51.90241,4.42846],[51.90241,4.42626],[51.90234,4.42478],[51.90223,4.4233],[51.90207,4.42152],[51.90186,4.41984],[51.90148,4.41753],[51.90116,4.41581],[51.90076,4.41371],[51.90242,4.41234],[51.90503,4.41568],[51.90649,4.41406],[51.90728,4.4133],[51.90752,4.41341],[51.90854,4.41274],[51.91027,4.41135],[51.9099,4.41016],[51.91041,4.40954],[51.91205,4.40908],[51.91307,4.41183],[51.91329,4.4123],[51.91364,4.4125],[51.91387,4.41266]],
      nl: { name: "Nieuw-Mathenesse (M4H)", city: "Rotterdam-Delfshaven", status: "Transformatie",
        facts: ["Ooit een van de grootste fruithavens ter wereld", "Rotterdam Makers District: makers, ateliers, horeca en cultuur", "Ruim 1.200 bewoners (CBS 2023)", "Metro A, B en C en trams 1, 7, 8 en 11 via het Marconiplein"],
        next: "De Merwehaven is het eerste deel dat een woonwijk wordt.",
        links: [["Wonen in Rotterdam", "https://www.woneninrotterdam.nl/delfshaven/nieuw-mathenesse/"]] },
      en: { name: "Nieuw-Mathenesse (M4H)", city: "Rotterdam-Delfshaven", status: "Transformation",
        facts: ["Once one of the world's largest fruit harbours", "Rotterdam Makers District: makers, studios, food and drink, culture", "Just over 1,200 residents (CBS 2023)", "Metro A, B and C and trams 1, 7, 8 and 11 via Marconiplein"],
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
    { id: "horeca", color: "#d18a00", nl: "Eten, drinken & uitgaan", en: "Food, drink & nightlife" },
    { id: "winkels", color: "#8a5a9e", nl: "Winkels", en: "Shops" },
    { id: "voorz", color: "#b9482a", nl: "Voorzieningen", en: "Amenities" },
    { id: "groen", color: "#4c8a3c", nl: "Groen", en: "Green" },
    { id: "ov", color: "#1f6fb2", nl: "OV", en: "Transit" }
  ],
  points: [
    // Wonen
    { cat: "wonen", ll: [51.91257, 4.40700], nl: ["De Glasfabriek, verkoopkantoor", "Buitenhavenweg 116. Informatie over ENTREE, KAFT en GLOED."], en: ["De Glasfabriek sales office", "Buitenhavenweg 116. Information on ENTREE, KAFT and GLOED."], web: "https://www.deglasfabriek.com/" },

    // Werk & makers
    { cat: "werk", ll: [51.91178, 4.40607], nl: ["De Kuyper", "Distilleerderij aan de Buitenhavenweg, sinds 1911 in Schiedam."], en: ["De Kuyper", "Distillery on the Buitenhavenweg, in Schiedam since 1911."], addr: "Buitenhavenweg 98, 3113 BE Schiedam", web: "https://www.dekuyper.com/", tel: "+31 10 427 9700" },
    { cat: "werk", ll: [51.90766, 4.40768], nl: ["Nolet", "Distilleerderij aan de Hoofdstraat, met de Noletmolen ernaast."], en: ["Nolet", "Distillery on the Hoofdstraat, next to the Nolet windmill."], addr: "Hoofdstraat 14, 3114 GG Schiedam", web: "https://www.noletdistillery.com/", tel: "+31 10 246 2929" },
    { cat: "werk", ll: [51.90958, 4.43488], nl: ["Studio Roosegaarde", "Vierhavensstraat 52. De Droomfabriek, in een glasfabriek uit 1937."], en: ["Studio Roosegaarde", "Vierhavensstraat 52. The Dream Factory, in a 1937 glass factory."], addr: "Vierhavensstraat 52, Rotterdam", web: "https://www.studioroosegaarde.net/" },
    { cat: "werk", ll: [51.90924, 4.43125], nl: ["Atelier Van Lieshout", "Keileweg 18. Atelier en beeldentuin van Joep van Lieshout."], en: ["Atelier Van Lieshout", "Keileweg 18. Joep van Lieshout's studio and sculpture garden."], addr: "Keileweg 18, 3029 BS Rotterdam", web: "https://www.ateliervanlieshout.com/", tel: "+31 10 244 0971" },
    { cat: "werk", ll: [51.90856, 4.43417], nl: ["Keilewerf", "Keilestraat 5. Broedplaats met ateliers en werkplaatsen."], en: ["Keilewerf", "Keilestraat 5. Creative hub with studios and workshops."], addr: "Keilestraat 5a, 3029 BP Rotterdam" },
    { cat: "werk", ll: [51.91195, 4.42978], nl: ["Rotterdam Science Tower", "Marconistraat 16. Labs en kantoren voor life sciences en tech."], en: ["Rotterdam Science Tower", "Marconistraat 16. Labs and offices for life sciences and tech."], addr: "Marconistraat 16, 3029 AE Rotterdam", web: "https://www.rotterdamsciencetower.nl/" },

    // Eten, drinken & uitgaan
    { cat: "horeca", ll: [51.91162, 4.42422], nl: ["Stadshaven Brouwerij & Gastropub", "Galileïstraat 24. Grote craftbrouwerij in een oude fruitloods, met gastropub, rondleidingen en proeverijen."], en: ["Stadshaven Brewery & Gastropub", "Galileïstraat 24. Large craft brewery in a former fruit warehouse, with gastropub, tours and tastings."], addr: "Galileïstraat 24, 3029 AM Rotterdam", web: "https://stadshavenbrouwerij.nl/", hours: "Mo-Tu off; We-Th 15:00-22:00; Fr 15:00-23:00; Sa 12:00-23:00; Su 12:00-21:00" },
    { cat: "horeca", ll: [51.91020, 4.42395], nl: ["Eaux Posse", "Galileïstraat 15, in het Steurgebouw. Frans-Baskische keuken, donderdag t/m zondag."], en: ["Eaux Posse", "Galileïstraat 15, in the Steurgebouw. French and Basque cooking, Thursday to Sunday."], addr: "Galileïstraat 15, Rotterdam", web: "https://eauxposse.nl/" },
    { cat: "horeca", ll: [51.90817, 4.43270], nl: ["Cult=Us", "Keilestraat 7A, in het Keilepand. Restobar met terras aan de Voedseltuin."], en: ["Cult=Us", "Keilestraat 7A, in the Keilepand. Resto-bar with a terrace by the food garden."], addr: "Keilestraat 7A, 3029 BP Rotterdam", web: "https://cultisus.nl/" },
    { cat: "horeca", ll: [51.90903, 4.43534], nl: ["Keilecafé", "Vierhavensstraat 56. Buitencafé met pizza en dj's, vooral in het seizoen (vanaf eind maart)."], en: ["Keilecafé", "Vierhavensstraat 56. Open-air café with pizza and DJs, mainly in season (from late March)."], addr: "Keilestraat, 3029 BP Rotterdam", web: "https://www.keilecafe.nl/", tel: "+31 6 4493 0419" },
    { cat: "horeca", ll: [51.90799, 4.43318], nl: ["Kaapse Brouwers", "Keilestraat 9F. Brouwerij en kantoor; proeverijen op afspraak. Het proeflokaal zit op Katendrecht."], en: ["Kaapse Brouwers", "Keilestraat 9F. Brewery and office; tastings by appointment. The taproom is on Katendrecht."], addr: "Keilestraat 9F, 3029 BP Rotterdam", web: "https://www.kaapsebrouwers.nl/" },
    { cat: "horeca", ll: [51.90826, 4.43305], nl: ["Export", "Keilestraat 7E, in de kelder van het Keilepand. Nachtclub met een 24-uursvergunning."], en: ["Export", "Keilestraat 7E, in the basement of the Keilepand. Nightclub with a 24-hour licence."], addr: "Keilestraat 7E, 3029 BP Rotterdam" },
    { cat: "horeca", ll: [51.90966, 4.43230], nl: ["Roodkapje West", "Keileweg 10A. Kunst, muziek en eten; sinds maart 2026 in M4H."], en: ["Roodkapje West", "Keileweg 10A. Art, music and food; in M4H since March 2026."], addr: "Keileweg 10A, 3029 BS Rotterdam", web: "https://roodkapje.org/" },
    { cat: "horeca", ll: [51.90954, 4.43203], nl: ["Brutus", "Keileweg 10B. Kunstruimte met tentoonstellingen en avondprogramma."], en: ["Brutus", "Keileweg 10B. Art space with exhibitions and evening events."], addr: "Keileweg 10B, 3029 BS Rotterdam", web: "https://brutus.nl/nl", hours: "Th-Su 12:00-18:00" },
    { cat: "horeca", ll: [51.91470, 4.40180], nl: ["Horeca Schiedam-centrum", "Rond Koemarkt, Broersvest en Lange Haven: restaurants, cafés en proeflokalen op een paar minuten lopen van de Glasbuurt."], en: ["Schiedam centre food & drink", "Around Koemarkt, Broersvest and Lange Haven: restaurants, cafés and tasting rooms a few minutes' walk from the Glasbuurt."], approx: true },
    { cat: "horeca", ll: [51.91200, 4.43760], nl: ["Schiedamseweg", "Winkel- en horecastraat in Bospolder met cafés, eethuizen en bakkers."], en: ["Schiedamseweg", "Shopping and food street in Bospolder with cafés, eateries and bakeries."], approx: true },

    // Winkels
    { cat: "winkels", ll: [51.91268, 4.41411], nl: ["Floating Farm", "Drijvende stadsboerderij aan de kop van de Merwehaven. Sinds 2026 zonder eigen koeien: nu kaas, kefir, pesto, thee en zoutmengsels met kruiden en bloemen uit eigen teelt, plus zuivel van een boerderij bij Rotterdam. De ligplaats loopt volgens berichten tot begin 2028."], en: ["Floating Farm", "Floating urban farm at the head of Merwehaven. No cows of its own since 2026: it now sells cheese, kefir, pesto, tea and salt blends made with home-grown herbs and flowers, plus dairy from a farm near Rotterdam. Its mooring reportedly runs until early 2028."], addr: "Marconistraat, Rotterdam (kop Merwehaven)", web: "https://floatingfarm.nl/" },
    { cat: "winkels", ll: [51.90953, 4.43625], nl: ["Albert Heijn Vierhavensstraat", "Vierhavensstraat 147, onder het Dakpark. Dichtstbijzijnde supermarkt voor M4H."], en: ["Albert Heijn Vierhavensstraat", "Vierhavensstraat 147, under the Dakpark. Nearest supermarket to M4H."], addr: "Vierhavensstraat 147, 3029 BB Rotterdam", web: "https://www.ah.nl/winkel/1654", tel: "+31 10 425 3081", hours: "Mo-Sa 08:00-22:00; Su 09:00-22:00" },
    { cat: "winkels", ll: [51.91122, 4.43904], nl: ["Dirk Schiedamseweg", "Schiedamseweg 204. Supermarkt."], en: ["Dirk Schiedamseweg", "Schiedamseweg 204. Supermarket."], addr: "Schiedamseweg 204, 3025 AM Rotterdam", web: "https://www.dirk.nl/winkels/rotterdam/schiedamseweg/88", tel: "+31 88 313 4675", hours: "Mo-Sa 07:00-22:00; Su 09:00-22:00" },
    { cat: "winkels", ll: [51.90754, 4.40200], nl: ["Albert Heijn Hagastraat", "Hagastraat 1, Schiedam. Supermarkt ten zuiden van de Glasbuurt."], en: ["Albert Heijn Hagastraat", "Hagastraat 1, Schiedam. Supermarket south of the Glasbuurt."], addr: "Hagastraat 1, 3114 NC Schiedam", web: "https://www.ah.nl/winkel/8771", tel: "+31 10 473 1422", hours: "Mo-Sa 08:00-20:00; Su 10:00-18:00" },
    { cat: "winkels", ll: [51.91574, 4.40130], nl: ["Dirk Broersveld", "Broersveld 24, Schiedam. Supermarkt in het centrum."], en: ["Dirk Broersveld", "Broersveld 24, Schiedam. Supermarket in the centre."], addr: "Broersveld 24, 3111 LJ Schiedam", web: "https://www.dirk.nl/winkels/schiedam/broersveld/85", tel: "+31 88 313 4660", hours: "Mo-Sa 07:00-22:00; Su 09:00-22:00" },
    { cat: "winkels", ll: [51.91490, 4.39950], nl: ["Hoogstraat, Schiedam", "Winkelstraat in de historische binnenstad, op loopafstand."], en: ["Hoogstraat, Schiedam", "Shopping street in the historic centre, within walking distance."] },
    { cat: "winkels", ll: [51.91688, 4.44551], nl: ["Mathenesserplein", "Winkelplein aan de Rotterdamse kant."], en: ["Mathenesserplein", "Shopping square on the Rotterdam side."] },

    // Voorzieningen
    { cat: "voorz", ll: [51.91815, 4.40362], nl: ["Stadskantoor Schiedam", "Stadserf 1. Gemeente, telefoon 14 010."], en: ["Schiedam city office", "Stadserf 1. Municipality, phone 14 010."], addr: "Stadserf 1, 3112 DZ Schiedam", web: "https://www.schiedam.nl/", tel: "14 010" },

    // Groen
    { cat: "groen", ll: [51.90855, 4.43230], nl: ["Voedseltuin Rotterdam", "Moestuin van vrijwilligers tussen de havenloodsen. Ingang aan de Benjamin Franklinstraat."], en: ["Voedseltuin Rotterdam", "Volunteer-run food garden between the port warehouses. Entrance on Benjamin Franklinstraat."] },
    { cat: "groen", ll: [51.90863, 4.43859], nl: ["Dakpark", "Park op het dak van een winkelstrook langs de Vierhavensstraat."], en: ["Dakpark", "Rooftop park along the Vierhavensstraat."] },
    { cat: "groen", ll: [51.90791, 4.43040], nl: ["Getijdepark Keilehaven", "Negen getijdenterrassen in de Keilehaven: het water stijgt en daalt twee keer per dag zo'n anderhalve meter. Plek voor brakwaterplanten, vissen en vogels zoals lepelaars. Geopend in juli 2024."], en: ["Keilehaven Tidal Park", "Nine tidal terraces in the Keilehaven: the water rises and falls about 1.5 metres twice a day. Home to brackish-water plants, fish and birds such as spoonbills. Opened in July 2024."] },

    // OV (lijnen volgens OpenStreetMap/RET, december 2026)
    { cat: "ov", ll: [51.91340, 4.43250], nl: ["Marconiplein", "Metro A, B en C. Tram 1, 7, 8 en 11. Bus 42 en 456."], en: ["Marconiplein", "Metro A, B and C. Tram 1, 7, 8 and 11. Bus 42 and 456."] },
    { cat: "ov", ll: [51.91352, 4.42410], nl: ["Het Witte Dorp", "Tram 1 en 11. Dichtste tramhalte bij de Merwehaven en de Marconistraat."], en: ["Het Witte Dorp", "Tram 1 and 11. Nearest tram stop to Merwehaven and Marconistraat."] },
    { cat: "ov", ll: [51.91388, 4.41829], nl: ["Hogenbanweg", "Tram 1 en 11."], en: ["Hogenbanweg", "Tram 1 and 11."] },
    { cat: "ov", ll: [51.91458, 4.40924], nl: ["Rotterdamsedijk", "Tram 1 en 11. Halte aan de noordkant van de Glasbuurt."], en: ["Rotterdamsedijk", "Tram 1 and 11. Stop on the north side of the Glasbuurt."] },
    { cat: "ov", ll: [51.91506, 4.40295], nl: ["Koemarkt", "Tram 1 en 11. Bus 51, 54, 126 en 826."], en: ["Koemarkt", "Tram 1 and 11. Bus 51, 54, 126 and 826."] },
    { cat: "ov", ll: [51.91055, 4.40483], nl: ["Lange Nieuwstraat", "Bus 54, aan de zuidkant van de Glasbuurt."], en: ["Lange Nieuwstraat", "Bus 54, on the south side of the Glasbuurt."] },
    { cat: "ov", ll: [51.90992, 4.44570], nl: ["Delfshaven", "Metro A, B en C. Tram 8. Aan de oostkant van het Dakpark."], en: ["Delfshaven", "Metro A, B and C. Tram 8. At the east end of the Dakpark."] },
    { cat: "ov", ll: [51.91201, 4.42325], nl: ["Watertaxi Marconistraat / M4H", "Watertaxihalte 87 aan de Merwehaven."], en: ["Water taxi Marconistraat / M4H", "Water taxi stop 87 on the Merwehaven."] },
    { cat: "ov", ll: [51.92131, 4.40741], nl: ["Station Schiedam Centrum", "Trein, metro A, B en C, tram 1 en 11. Zo'n vijf minuten fietsen."], en: ["Schiedam Centrum station", "Train, metro A, B and C, tram 1 and 11. About five minutes by bike."] }
  ]
};
