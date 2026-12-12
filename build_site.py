#!/usr/bin/env python3
"""Generate Sopjani-tech static site pages."""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://sopjanitech.ch"
# Anciennes URLs .html → chemins canoniques (slash final). _redirects = 301 sur Cloudflare/Netlify.
LEGACY_REDIRECTS = {
    "prestations.html": "/prestations/",
    "contact.html": "/contact/",
    "mentions-legales.html": "/mentions-legales/",
    "politique-confidentialite.html": "/politique-confidentialite/",
}
PHONE = "+41799326862"
PHONE_DISP = "+41\u00a079\u00a0932\u00a068\u00a062"
EMAIL = "info@sopjanitech.ch"
WA = "https://wa.me/41799326862"
# --- MESURE DU TRAFIC (à renseigner puis régénérer : python3 build_site.py) ---
# GA4 : https://analytics.google.com → Admin → Flux de données Web → ID (G-XXXXXXXXXX)
GA4_MEASUREMENT_ID = "G-KXN3RQB89P"
# Microsoft Clarity : https://clarity.microsoft.com → Settings → Setup → project id
CLARITY_PROJECT_ID = "yrz84aaygw"
# Search Console : https://search.google.com/search-console → Propriété → Vérification → Balise HTML
GOOGLE_SITE_VERIFICATION = "ESyhz2gRqYIspy2MPXHOD9v4uMjd_KAdkQjRYWHWinw"
# Formulaire contact → info@sopjanitech.ch via FormSubmit (AJAX).
# 1ʳᵉ soumission : confirmer le lien reçu dans la boîte info@ (activation FormSubmit).
FORM_ENDPOINT = f"https://formsubmit.co/ajax/{EMAIL}"
FORM_SUBJECT = "Demande de devis — Sopjani-tech"
# Logos — variantes officielles Alpë → assets/brand/
# PRINCIPALE · RESPONSIVE · SUBMARK · FAVICON · grayscale · mono noir/blanc · couleur inversée
LOGO_HEADER = "/assets/brand/logo-responsive.svg"
LOGO_FOOTER = "/assets/brand/logo-responsive.svg"
LOGO_SUBMARK = "/assets/brand/logo-submark.svg"
LOGO_FULL = "/assets/logo-full.png"
FAVICON_PATH = "/assets/favicon.png"
FAVICON_SVG = "/assets/favicon.svg"
APPLE_TOUCH_ICON = "/assets/apple-touch-icon.png"
OG_IMAGE = f"{SITE}/assets/og-default.jpg"
OG_IMAGE_WIDTH = 1200
OG_IMAGE_HEIGHT = 630
OG_IMAGE_TYPE = "image/jpeg"
LOGO_SCHEMA = f"{SITE}/assets/og-logo.png"  # carré PRINCIPALE pour schema.org
FAVICON = f"{SITE}{FAVICON_PATH}"
THEME_COLOR = "#0B2545"
ADDRESS_STREET = "Rue Pierre de Savoie 9"
ADDRESS_POSTAL = "1680"
ADDRESS_LOCALITY = "Romont FR"
ADDRESS_FULL = "Rue Pierre de Savoie 9, 1680 Romont FR"
COMPANY_NAME = "Sopjani-tech Sàrl"  # raison sociale canonique (mentions légales / RC)
COMPANY_UID = "CHE-177.567.012"
PUBLICATION_MANAGER = "Shkodran Sopjani"
HOST_NAME = "GitHub, Inc. (GitHub Pages)"
HOST_ADDRESS = "88 Colin P. Kelly Jr. St, San Francisco, CA 94107, États-Unis"
# Horaires canoniques — HTML + JSON-LD (7j/7, 07:00–17:00)
HOURS = "Tous les jours, 7h00 – 17h00"
HOURS_OPENS = "07:00"
HOURS_CLOSES = "17:00"
MAP_URL = "https://www.google.com/maps/search/?api=1&query=Rue+Pierre+de+Savoie+9,+1680+Romont"
# Place ID Google (libellé fiche GBP « Sopjani-tech sàrl » — à aligner manuellement côté Google)
MAP_EMBED = "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d1481964.3806735645!2d5.895466104411914!3d46.67378415677807!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x9458f52305e1fe3%3A0x31fd51d876fffe44!2sSopjani-tech%20s%C3%A0rl!5e1!3m2!1sfr!2sch!4v1781214251877!5m2!1sfr!2sch"
GOOGLE_BUSINESS_URL = "https://maps.app.goo.gl/hWWQCXAZzrTCgjFr7"
LINKEDIN_URL = "https://www.linkedin.com/company/sopjanitech/"
SITE_DEV_CREDIT_URL = "https://www.linkedin.com/in/dibransop"
SITE_DEV_CREDIT_NAME = "Dibran Sopjani"
# robots Disallow (défense en profondeur). Ne pas lister des chemins junk déjà 404 —
# ça n'ajoute rien au crawl budget et révèle l'existence d'outils internes.
# Les .txt de vérification (GSC / IndexNow) restent hors de cette liste : Bing doit
# pouvoir télécharger la clé. Le noindex est posé par le Worker (X-Robots-Tag).
JUNK_DISALLOW_PATHS = (
    "/AGENTS.md",
    "/README.md",
    "/.gitignore",
    # Site projet GitHub Pages d'un autre dépôt, monté par erreur sur ce domaine.
    "/sopdibran-collab.github.io-gzimmo/",
)
# Fichiers de vérification Search Console : accessibles, mais X-Robots-Tag noindex via Worker
VERIFICATION_TXT_PATHS = (
    "/2a4c1f14188cf21440b6fdbad88d7e38.txt",
    "/4e83fba7d06a413e96b4abe69b2f5256.txt",
)
# Masqués en HTTP 404 par le Worker Cloudflare (outillage du repo, et le site
# projet Pages /sopdibran-collab.github.io-gzimmo/ publié depuis un autre dépôt).
WORKER_BLOCK_EXACT = (
    "/AGENTS.md",
    "/README.md",
    "/.gitignore",
    "/build_site.py",
    "/redirect-worker.mjs",
    "/wrangler.toml",
    "/skills-lock.json",
    "/_redirects",
    "/signature-mail-hostpoint.html",
    "/signature-mail-hostpoint-v2.html",
    "/signature-mail-hostpoint-v3.html",
)
WORKER_BLOCK_PREFIXES = (
    "/scripts/",
    "/.agents/",
    "/.cursor/",
    "/.github/",
    "/.wrangler/",
    "/sopdibran-collab.github.io-gzimmo/",
)

# Avis Google réels affichés sur le site (texte = source Google Business Profile)
GOOGLE_REVIEWS = [
    {
        "author": "Karl Gaming",
        "badge": "Local Guide",
        "rating": 5,
        "date_label": "il y a un mois",
        "date_published": "2026-07-09",
        "body": "Conseil rapide et efficace. Travail de qualité à prix plus que raisonnable ! Je ne peux que recommander.",
        "initial": "K",
    },
    {
        "author": "Sammy Crettenand",
        "badge": "",
        "rating": 5,
        "date_label": "il y a un mois",
        "date_published": "2026-07-09",
        "body": "Travail de qualité à un bon prix, prise en charge rapide de ma panne de chauffage.",
        "initial": "S",
    },
]
COPYRIGHT_YEAR = 2026
IMAGE_LICENSE_URL = f"{SITE}/mentions-legales/#propriete-intellectuelle"
IMAGE_ACQUIRE_LICENSE_URL = f"{SITE}/contact/"
IMAGE_COPYRIGHT_NOTICE = f"© {COPYRIGHT_YEAR} {COMPANY_NAME}"

CVCS_GROUP = "Chauffage, Ventilation, Climatisation, Sanitaire"
CVCS_PROSE = "chauffage, ventilation, climatisation et sanitaire"
CVCS_ALL_PROSE = "chauffage, ventilation, climatisation, sanitaire, dépannage SAV et sprinkler"

META_DESCRIPTIONS = {
    "home": "Chauffage, ventilation, climatisation et sanitaire en Suisse romande — de l'étude à la réalisation. Villas, immeubles et appels d'offres. Siège à Romont FR.",
    "prestations": "Installation, maintenance et dépannage : chauffage, ventilation, climatisation, sanitaire, sprinkler et SAV en Suisse romande. Devis gratuit et sans engagement.",
    "zones-intervention": f"{COMPANY_NAME} intervient près de vous en Suisse romande : Genève, Vaud, Valais, Fribourg, Romont, Neuchâtel et agglomérations. Siège à {ADDRESS_LOCALITY}.",
    "a-propos": f"{COMPANY_NAME} (siège à Romont FR) : chauffage, ventilation, climatisation et sanitaire de l'étude à la réalisation en Suisse romande. Pilotage technique de chantier, normes SIA.",
    "contact": f"Demandez un devis gratuit ou un dépannage urgent (chauffage, clim, ventilation, sanitaire) en Suisse romande. Réponse rapide — {PHONE_DISP}.",
    "depannage-sav": f"Panne de chauffage, clim, ventilation ou sanitaire ? Dépannage CVCS urgent en Suisse romande, 7j/7 de 7h à 17h. Appelez le {PHONE_DISP}.",
    "chauffage": "Chauffagiste en Suisse romande : étude et installation de pompes à chaleur et chaudières. Entretien et dépannage pour villas, PPE et immeubles. Devis sur demande.",
    "ventilation": "Entreprise de ventilation en Suisse romande : conception SIA, VMC simple/double flux, pose de réseaux et équilibrage. Villas, immeubles et AO. Devis gratuit.",
    "climatisation": "Étude et installation de climatisation split, multi-split et PAC air-air à Nyon, Lausanne et Genève. Entretien et diagnostic par Sopjani-tech.",
    "sprinkler-protection-incendie": "Réseaux sprinkler en sous-traitance spécialisée : étude et installation pour ERP, parkings et bâtiments industriels en Suisse romande. Normes AEAI respectées.",
    "sanitaire": "Installation et rénovation sanitaire en Suisse romande : conduites d'eau, robinetterie, chauffe-eau, recherche de fuites et dépannage. Contactez Sopjani-tech.",
    "geneve": "Chauffage, ventilation, climatisation et sanitaire à Genève. Prestations pour immeubles, PPE et bâtiments professionnels. Contactez Sopjani-tech.",
    "vaud": "Chauffage, ventilation, climatisation et sanitaire dans le canton de Vaud. Prestations de Sopjani-tech et repères sur le cadre énergétique cantonal.",
    "lausanne": "Chauffage, ventilation, climatisation et sanitaire à Lausanne. Prestations pour immeubles et bâtiments professionnels, dont ceux raccordés au chauffage à distance.",
    "nyon": "Chauffage, ventilation, climatisation et sanitaire à Nyon et sur La Côte. Prestations de Sopjani-tech, réseau ThermorésÔ et cadre énergétique vaudois.",
    "valais": "Chauffage, ventilation, climatisation et sanitaire en Valais. Prestations de Sopjani-tech et règles cantonales pour remplacer une installation de chauffage.",
    "fribourg": "Chauffage, ventilation, climatisation et sanitaire dans le canton de Fribourg. Prestations de Sopjani-tech et repères sur les règles énergétiques cantonales.",
    "romont": f"Siège de {COMPANY_NAME} à Romont FR : chauffage, ventilation, climatisation et sanitaire dans toute la Suisse romande. Contactez-nous pour votre projet.",
    "neuchatel": "Chauffage, ventilation, climatisation et sanitaire dans le canton de Neuchâtel. Prestations de Sopjani-tech et particularités du littoral et des Montagnes.",
    "mentions-legales": f"Mentions légales de {COMPANY_NAME} : raison sociale, siège à {ADDRESS_FULL}, UID {COMPANY_UID} et contact.",
    "politique-confidentialite": f"Politique de confidentialité de {COMPANY_NAME} : traitement des données, cookies et droits selon la nLPD suisse.",
    "plan-du-site": f"Plan du site {COMPANY_NAME} : accès à toutes les pages prestations, zones d'intervention et contact en Suisse romande.",
    "realisations": "Cas chantiers réels : centrale sprinkler, poste d'alarme sous air, conduits de ventilation, locaux techniques sanitaires. Photos de nos interventions en Suisse romande.",
    "merci": f"Votre demande a bien été envoyée à {COMPANY_NAME}. Nous vous recontacterons dans les meilleurs délais.",
    "404": (
        f"Page introuvable (404). {COMPANY_NAME} — réparation et maintenance CVCS "
        "et systèmes Sprinkler en Suisse romande."
    ),
}

# H1 des pages de zones — seule /chauffage/ garde « Chauffagiste en Suisse romande ».
ZONE_H1 = {
    "geneve": "Chauffagiste à Genève",
    "vaud": "Chauffagiste dans le canton de Vaud",
    "lausanne": "Chauffagiste à Lausanne",
    "nyon": "Chauffagiste à Nyon",
    "valais": "Chauffage, ventilation, climatisation et sanitaire en Valais",
    "fribourg": "Chauffagiste dans le canton de Fribourg",
    "romont": "Chauffage, ventilation, climatisation et sanitaire à Romont",
    "neuchatel": "Chauffage, ventilation, climatisation et sanitaire dans le canton de Neuchâtel",
}

# Titles des pages zones (brief SEO V2 — marque « Sopjani-tech », pas la raison sociale Sàrl).
ZONE_PAGE_TITLES = {
    "geneve": "Chauffagiste à Genève | Chauffage, ventilation & sanitaire",
    "lausanne": "Chauffagiste à Lausanne | Chauffage, ventilation & sanitaire",
    "vaud": "Chauffagiste dans le canton de Vaud | Sopjani-tech",
    "nyon": "Chauffagiste à Nyon | Chauffage, climatisation & sanitaire",
    "valais": "Chauffagiste en Valais | Chauffage & installations CVCS",
    "fribourg": "Chauffagiste dans le canton de Fribourg | Sopjani-tech",
    "romont": "Chauffagiste à Romont FR | Sopjani-tech",
    "neuchatel": "Chauffagiste dans le canton de Neuchâtel | Sopjani-tech",
}

# Locatif visible (disponibilité, bandeau, actions). Les villes gardent « à ».
ZONE_PLACE = {
    "geneve": "à Genève",
    "vaud": "dans le canton de Vaud",
    "lausanne": "à Lausanne",
    "nyon": "à Nyon",
    "valais": "en Valais",
    "fribourg": "dans le canton de Fribourg",
    "romont": "à Romont",
    "neuchatel": "dans le canton de Neuchâtel",
}

PAGE_TITLES = {
    "home": "Chauffage, ventilation, climatisation et sanitaire en Suisse romande | Sopjani-tech Sàrl",
    "a-propos": "Sopjani-tech Sàrl — chauffage, ventilation, clim et sanitaire | Romont",
    "contact": "Devis gratuit & dépannage CVCS | Sopjani-tech Sàrl",
    "prestations": "Prestations CVCS & sprinkler — Suisse romande | Sopjani-tech",
    "zones-intervention": "Zones d'intervention | Suisse romande | Sopjani-tech Sàrl",
    "plan-du-site": "Plan du site | Sopjani-tech Sàrl",
    "chauffage": "Chauffagiste en Suisse romande | PAC, chaudières & dépannage",
    "ventilation": "Entreprise de ventilation en Suisse romande | Sopjani-tech",
    "climatisation": "Climatisation à Nyon, Lausanne & Genève | Sopjani-tech",
    "depannage-sav": "Dépannage CVCS urgent en Suisse romande | Sopjani-tech",
    "sanitaire": "Installations sanitaires en Suisse romande | Sopjani-tech",
    "sprinkler-protection-incendie": "Sprinkler & protection incendie en Suisse romande | Sopjani-tech",
    "geneve": ZONE_PAGE_TITLES["geneve"],
    "vaud": ZONE_PAGE_TITLES["vaud"],
    "lausanne": ZONE_PAGE_TITLES["lausanne"],
    "nyon": ZONE_PAGE_TITLES["nyon"],
    "valais": ZONE_PAGE_TITLES["valais"],
    "fribourg": ZONE_PAGE_TITLES["fribourg"],
    "romont": ZONE_PAGE_TITLES["romont"],
    "neuchatel": ZONE_PAGE_TITLES["neuchatel"],
    "realisations": "Nos réalisations CVCS & sprinkler — Sopjani-tech Sàrl",
    "merci": f"Demande envoyée | {COMPANY_NAME}",
    "404": f"404 — Mauvais tuyau | {COMPANY_NAME}",
}

SERVICES = [
    ("chauffage", "Chauffage", "Chaudières, pompes à chaleur, réseaux, radiateurs et plancher chauffant. Neuf ou rénovation."),
    ("ventilation", "Ventilation", "Gaines, monoblocs, équilibrage des débits."),
    ("climatisation", "Climatisation", "Split, multi-split et pompes à chaleur air-air."),
    ("sanitaire", "Sanitaire", "Conduites, robinetterie, chauffe-eau. Aussi les fuites et les bouchons."),
    ("depannage-sav", "Dépannage SAV", "Panne de chauffage, de ventilation, de clim ou de sanitaire. Tous les jours, de 7h à 17h."),
    ("sprinkler-protection-incendie", "Sprinkler / protection incendie", "Pose de réseaux en sous-traitance, d'après les plans du mandant."),
]

# Icônes SVG identiques sur desktop, mobile et pages prestations (Lucide, stroke linéaire).
SERVICE_SVGS = {
    "chauffage": (
        '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'
    ),
    "ventilation": (
        '<path d="M17.7 7.7a2.5 2.5 0 1 1 1.8 4.3H2"/>'
        '<path d="M9.6 4.6A2 2 0 1 1 11 8H2"/>'
        '<path d="M12.6 19.4A2 2 0 1 0 14 16H2"/>'
    ),
    "climatisation": (
        '<path d="M12 2v20"/><path d="M2 12h20"/>'
        '<path d="m4.93 4.93 14.14 14.14"/><path d="m19.07 4.93-14.14 14.14"/>'
    ),
    "sanitaire": (
        '<path d="M7 3v2"/><path d="M17 3v2"/><path d="M7 5h10"/>'
        '<path d="M12 5v7"/><path d="M9 20h6"/><path d="M10 12h4"/>'
    ),
    "depannage-sav": (
        '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>'
    ),
    "sprinkler-protection-incendie": (
        '<path d="M12 3v3"/><path d="M8 6h8"/>'
        '<path d="M12 9v5"/><path d="M9 20h6"/>'
        '<path d="M10 14h4"/><path d="M8 17h8"/>'
    ),
}


def service_icon(slug, variant="card"):
    paths = SERVICE_SVGS.get(slug, "")
    svg = (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        f"{paths}</svg>"
    )
    if variant in ("nav", "card", "hero", "urgence"):
        badge_mod = {"card": "--card", "hero": "--hero", "urgence": "--urgence"}.get(variant, "")
        badge_cls = f"svc-icon__badge{' svc-icon__badge' + badge_mod if badge_mod else ''}"
        inner = f'<span class="{badge_cls}">{svg}</span>'
    else:
        inner = svg
    return (
        f'<span class="svc-icon svc-icon--{slug} svc-icon--{variant}" aria-hidden="true">'
        f"{inner}</span>"
    )


def service_nav_link(slug, label, submenu=False):
    role = ' role="menuitem"' if submenu else ""
    return f'<a href="/{slug}/"{role}>{service_icon(slug, "nav")}<span>{label}</span></a>'


def hub_card(slug, name, desc, cta="En savoir plus →"):
    return (
        f'<a class="hub-card" data-svc="{slug}" href="/{slug}/">'
        f'{service_icon(slug, "card")}'
        f"<h3>{name}</h3><p>{desc}</p><span class=\"link-arrow\">{cta}</span></a>"
    )

ZONES = [
    ("geneve", "Genève", "la région de Genève"),
    ("vaud", "Vaud", "le canton de Vaud"),
    ("lausanne", "Lausanne", "Lausanne et environs"),
    ("nyon", "Nyon", "la région de Nyon"),
    ("valais", "Valais", "le canton du Valais"),
    ("fribourg", "Fribourg", "le canton de Fribourg"),
    ("romont", "Romont", "Romont et la Glâne"),
    ("neuchatel", "Neuchâtel", "le canton de Neuchâtel"),
]

# Couverture affichée sur les pages prestations (cantons + villes représentatives).
CANTON_ZONE_SLUGS = ("geneve", "vaud", "valais", "fribourg", "neuchatel")
CITY_COVERAGE_LINKS = (
    ("Genève", "/geneve/"),
    ("Lausanne", "/lausanne/"),
    ("Nyon", "/nyon/"),
    ("Morges", "/vaud/"),
    ("Vevey", "/vaud/"),
    ("Yverdon-les-Bains", "/vaud/"),
    ("Sion", "/valais/"),
    ("Martigny", "/valais/"),
    ("Monthey", "/valais/"),
    ("Sierre", "/valais/"),
    ("Fribourg", "/fribourg/"),
    ("Bulle", "/fribourg/"),
    ("Romont", "/romont/"),
    ("Neuchâtel", "/neuchatel/"),
    ("La Chaux-de-Fonds", "/neuchatel/"),
)

ALL_ZONE_SLUGS = tuple(z for z, _, _ in ZONES)


def service_zones_block():
    """Cantons + villes — bloc dense (hub zones / usages ponctuels)."""
    cantons = "".join(
        f'<a class="zone-pill" href="/{z}/">{n}</a>'
        for z, n, _ in ZONES if z in CANTON_ZONE_SLUGS
    )
    cities = "".join(
        f'<a class="zone-pill zone-pill--city" href="{href}">{label}</a>'
        for label, href in CITY_COVERAGE_LINKS
    )
    return f"""<div class="zone-coverage">
  <p class="zone-coverage__label">Cantons</p>
  <div class="zone-links">{cantons}</div>
  <p class="zone-coverage__label">Villes &amp; agglomérations</p>
  <div class="zone-links">{cities}</div>
</div>"""


def service_zones_compact(zone_slugs=None):
    """Version allégée pour pages prestations : liens texte + hub (SEO sans pastilles)."""
    parts = []
    seen = set()
    # Cantons (signal SEO principal)
    for z, n, _ in ZONES:
        if z not in CANTON_ZONE_SLUGS or z in seen:
            continue
        seen.add(z)
        parts.append(f'<a href="/{z}/">{n}</a>')
    # Villes / zones locales du service (ex. Nyon, Lausanne)
    if zone_slugs:
        for z, n, _ in ZONES:
            if z not in zone_slugs or z in seen:
                continue
            seen.add(z)
            parts.append(f'<a href="/{z}/">{n}</a>')
    joined = ", ".join(parts)
    return f"""<p class="zones-compact">Couverture : {joined}. Vérifiez la disponibilité pour votre commune sur la page zones.</p>
<p class="svc-section__link"><a href="/zones-intervention/" class="text-link">Toutes les zones</a></p>"""


def service_area_served_schema(zone_slugs=None):
    """areaServed JSON-LD détaillé — signal SEO sans UI lourde."""
    areas = [{"@type": "AdministrativeArea", "name": "Suisse romande"}]
    seen = {"Suisse romande"}
    for z, n, _ in ZONES:
        include = z in CANTON_ZONE_SLUGS or (zone_slugs and z in zone_slugs)
        if not include or n in seen:
            continue
        seen.add(n)
        areas.append({"@type": "AdministrativeArea", "name": n, "url": f"{SITE}/{z}/"})
    for label, href in CITY_COVERAGE_LINKS:
        if label in seen:
            continue
        seen.add(label)
        areas.append({"@type": "City", "name": label, "url": f"{SITE}{href}"})
    return areas

ORG_SCHEMA = {
    "@type": ["HVACBusiness", "LocalBusiness"],
    "@id": f"{SITE}/#organization",
    "name": COMPANY_NAME,
    "legalName": COMPANY_NAME,
    "url": SITE,
    "description": f"{CVCS_GROUP}, dépannage SAV et sprinkler en Suisse romande.",
    "telephone": PHONE,
    "email": EMAIL,
    "address": {
        "@type": "PostalAddress",
        "streetAddress": ADDRESS_STREET,
        "postalCode": ADDRESS_POSTAL,
        "addressLocality": ADDRESS_LOCALITY,
        "addressRegion": "FR",
        "addressCountry": "CH",
    },
    "geo": {
        "@type": "GeoCoordinates",
        "latitude": 46.6917,
        "longitude": 6.9119,
        "addressCountry": "CH",
        "addressLocality": ADDRESS_LOCALITY,
        "postalCode": ADDRESS_POSTAL,
    },
    "hasMap": MAP_URL,
    "contactPoint": [{
        "@type": "ContactPoint",
        "telephone": PHONE,
        "email": EMAIL,
        "contactType": "customer service",
        "areaServed": "CH",
        "availableLanguage": ["French"],
        "hoursAvailable": {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": HOURS_OPENS,
            "closes": HOURS_CLOSES,
        },
    }],
    "openingHoursSpecification": [{
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "opens": HOURS_OPENS,
        "closes": HOURS_CLOSES,
    }],
    "areaServed": [
        {"@type": "AdministrativeArea", "name": n} for _, n, _ in ZONES
    ] + [{"@type": "AdministrativeArea", "name": "Suisse romande"}],
    "priceRange": "$$",
    "currenciesAccepted": "CHF",
    "inLanguage": "fr-CH",
    "logo": LOGO_SCHEMA,
    "image": OG_IMAGE,
    "sameAs": [GOOGLE_BUSINESS_URL, LINKEDIN_URL],
}

WEBSITE_SCHEMA = {
    "@type": "WebSite",
    "@id": f"{SITE}/#website",
    "url": SITE,
    "name": COMPANY_NAME,
    "description": f"{CVCS_GROUP} et dépannage en Suisse romande.",
    "publisher": {"@id": f"{SITE}/#organization"},
    "inLanguage": "fr-CH",
    "potentialAction": {
        "@type": "CommunicateAction",
        "name": "Demander un devis",
        "target": SITE + "/contact/",
    },
}

QUI_SOMMES_NOUS_HTML = f"""
<p>{COMPANY_NAME} pose, entretient et dépanne le chauffage, la ventilation, la climatisation et le sanitaire en Suisse romande. Nous posons aussi des réseaux sprinkler, en sous-traitance. Siège : {ADDRESS_FULL}.</p>
<p>Chantiers neufs et rénovations. Pas d'agence dans les autres cantons : on part de Romont. Pour une commune, appelez.</p>
<div class="cert-block" style="margin:28px 0;">
  <div class="cert-title">Nos engagements</div>
  <ul class="bullet-list">
    <li>Devis gratuit, sans engagement</li>
    <li>Le prix et les travaux sont dits avant l'intervention, sauf panne qui ne peut pas attendre</li>
    <li>Sàrl inscrite au registre du commerce (UID {COMPANY_UID}, <a href="https://www.zefix.ch" target="_blank" rel="noopener noreferrer">Zefix</a>)</li>
  </ul>
  <p style="margin-top:20px;"><a href="{GOOGLE_BUSINESS_URL}" class="text-link track-google" target="_blank" rel="noopener noreferrer">Fiche Google et avis</a></p>
</div>
<p>Demande en {CVCS_PROSE}, en dépannage ou en sprinkler : <a href="/contact/">écrivez</a> ou appelez le {PHONE_DISP}.</p>
"""

HOME_ABOUT_TEASER = f"""
<p>{COMPANY_NAME} pose, entretient et dépanne le CVCS en Suisse romande, et pose des réseaux sprinkler en sous-traitance. Siège à Romont.</p>
<p><a href="/a-propos/" class="text-link">Présentation</a></p>
"""


def hero_side_panel():
    zone_links = "".join(f'<a class="zone-pill" href="/{z}/">{n}</a>' for z, n, _ in ZONES[:4])
    return f"""<aside class="hero-panel" aria-label="Contact et zones d'intervention">
  <div class="panel-header"><span class="panel-header-text">Interventions près de vous</span></div>
  <div class="panel-body">
    <div class="panel-item">
      <div>
        <div class="pi-name">Siège, {ADDRESS_LOCALITY}</div>
        <p class="pi-desc">{ADDRESS_FULL}</p>
      </div>
    </div>
    <div class="panel-item">
      <div>
        <div class="pi-name"><a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a></div>
        <p class="pi-desc"><a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a></p>
      </div>
    </div>
    <div class="panel-item">
      <div>
        <div class="pi-name">Zones prioritaires</div>
        <div class="zone-links" style="margin-top:8px;">{zone_links}</div>
        <p class="pi-desc" style="margin-top:8px;"><a href="/zones-intervention/">Toutes les zones →</a></p>
      </div>
    </div>
  </div>
</aside>"""


def geo_presence_block(compact=False):
    zones = "".join(f'<a class="zone-pill" href="/{z}/">{n}</a>' for z, n, _ in ZONES)
    lead = (
        f"Siège à {ADDRESS_FULL}. Pose, entretien et dépannage CVCS, plus la pose de réseaux sprinkler. Neuf et rénovation."
        if not compact else
        f"Siège à {ADDRESS_LOCALITY}. Interventions en Suisse romande."
    )
    return f"""<section class="geo-presence content-section{' alt' if not compact else ''}" aria-labelledby="geo-title">
  <div class="container">
    <span class="label">Proximité</span>
    <div class="rule"></div>
    <h2 class="section-title" id="geo-title">Interventions en Suisse romande</h2>
    <p class="section-lead">{lead} Appelez avec la commune.</p>
    <div class="zone-links">{zones}</div>
    <p style="margin-top:16px;"><a href="/contact/" class="text-link">Devis ou dépannage</a></p>
  </div>
</section>"""


def urgence_band():
    return f"""<section class="urgence-band" aria-label="Dépannage urgent">
  <div class="container urgence-band__inner">
    <div class="urgence-band__content">
      {service_icon("depannage-sav", "urgence")}
      <div>
        <p class="urgence-band__label">Dépannage urgent</p>
        <p class="urgence-band__text">Panne de {CVCS_PROSE} ? Appelez, dites la commune et ce qui est à l'arrêt.</p>
      </div>
    </div>
    <div class="urgence-band__actions">
      <a href="tel:{PHONE}" class="btn btn-urgence track-phone">Appeler · {PHONE_DISP}</a>
      <a href="{WA}" class="btn btn-secondary track-whatsapp" target="_blank" rel="noopener noreferrer">WhatsApp</a>
    </div>
  </div>
</section>"""


def zone_aeo_faq(name, region):
    """FAQ locale compacte, au même ton que les pages de zones."""
    place = next((ZONE_PLACE[z] for z, n, _ in ZONES if n == name), f"à {name}")
    return [
        (
            f"Quelles règles sur l'énergie s'appliquent {place} ?",
            "Les règles sont celles du canton. Cette page les résume et renvoie vers le "
            '<a href="/chauffage/">chauffage</a>. Pour savoir si nous intervenons, appelez-nous au '
            f"{PHONE_DISP}.",
        ),
        (
            f"Qui appeler pour un dépannage {place} ?",
            f"Appelez-nous au {PHONE_DISP}, écrivez à {EMAIL} ou envoyez un WhatsApp. "
            "Indiquez votre commune, le type de bâtiment et la panne.",
        ),
        (
            f"Comment obtenir un devis {place} ?",
            f"Appelez le {PHONE_DISP} ou passez par la page contact. Décrivez le bâtiment, "
            "le lieu et les travaux : installation, entretien ou dépannage.",
        ),
    ]


def chauffagiste_local_block():
    """Maillage interne pour requêtes « chauffagiste + ville » (GSC)."""
    links = (
        ("Nyon", "/nyon/"),
        ("Lausanne", "/lausanne/"),
        ("Genève", "/geneve/"),
        ("Fribourg", "/fribourg/"),
        ("Romont", "/romont/"),
        ("Valais", "/valais/"),
        ("Vaud", "/vaud/"),
        ("Neuchâtel", "/neuchatel/"),
    )
    pills = "".join(f'<a class="zone-pill" href="{href}">{label}</a>' for label, href in links)
    return f"""<h3>Chauffagiste près de chez vous</h3>
<p>Chauffagiste à Nyon, Lausanne, Genève, Romont, et ailleurs en Suisse romande pour la pose, l'entretien et le dépannage : pompes à chaleur, chaudières, réseaux.</p>
<div class="zone-links">{pills}</div>
<p style="margin-top:16px;"><a href="/climatisation/" class="text-link">Climatisation (Nyon, Lausanne, Genève)</a></p>"""


# Photos de chantiers réels (fichier, largeur, hauteur, alt SEO, catégorie, légende)
REALISATIONS = [
    ("sprinkler-poste-controle.jpg", 960, 1280, "Poste de contrôle sprinkler avec tuyauterie rouge, vannes bleues et manomètres installé par Sopjani-tech Sàrl", "sprinkler", "Poste de contrôle sprinkler"),
    ("sprinkler-technicien-brasure.jpg", 720, 1280, "Technicien de Sopjani-tech Sàrl soude au TIG sous station de chauffage à distance sur chantier", "sprinkler", "Soude au TIG sous station chauffage à distance"),
    ("sprinkler-vanne-arret-secteur.jpg", 720, 1280, "Poste d'alarme sous eau d'un réseau sprinkler avec manomètres de contrôle, par Sopjani-tech Sàrl", "sprinkler", "Poste d'alarme sous eau"),
    ("sprinkler-collecteur-rouges.jpg", 1280, 720, "Centrale sprinkler sous eau avec tuyauterie rouge et vannes en local technique, par Sopjani-tech Sàrl", "sprinkler", "Centrale sprinkler sous eau"),
    ("sprinkler-vanne-seche-victaulic.jpg", 720, 1280, "Poste d'alarme sous air pour installation sprinkler, station Parking Nord, par Sopjani-tech Sàrl", "sprinkler", "Poste d'alarme sous air"),
    ("sprinkler-vanne-alarme-humide.jpg", 720, 1280, "Poste d'alarme sous eau avec pompe de suppression et vanne d'arrêt générale d'un réseau sprinkler, par Sopjani-tech Sàrl", "sprinkler", "Poste d'alarme sous eau avec pompe de suppression"),
    ("sanitaire-collecteur-galvanise.jpg", 1280, 720, "Test de débit sprinkler sur collecteur en acier galvanisé avec raccords laiton et vannes, par Sopjani-tech Sàrl", "sprinkler", "Test débit sprinkler"),
    ("ventilation-unite-hvac-gaine.jpg", 1280, 720, "Unité de ventilation HVAC raccordée à une gaine souple par Sopjani-tech Sàrl", "ventilation", "Unité de ventilation HVAC"),
    ("ventilation-conduit-galvanise-chantier.jpg", 1280, 720, "Conduit de ventilation en acier galvanisé installé sur chantier par Sopjani-tech Sàrl", "ventilation", "Conduit de ventilation galvanisé"),
    ("ventilation-sanitaire-local-technique.jpg", 720, 1280, "Ventilation et pompe à chaleur installées en local technique par Sopjani-tech Sàrl", "ventilation", "Ventilation pompe à chaleur"),
    ("tuyauterie-fabrication-atelier.jpg", 720, 1280, "Fabrication en atelier d'un assemblage de tuyauterie de chauffage par Sopjani-tech Sàrl", "chauffage", "Fabrication de tuyauterie chauffage en atelier"),
    ("sanitaire-tuyauterie-plafond-collecteurs.jpg", 1600, 1200, "Tuyauterie sanitaire au plafond avec collecteurs en laiton installés par Sopjani-tech Sàrl", "sanitaire", "Tuyauterie plafond et collecteurs sanitaires"),
    ("sanitaire-reseau-plafond-tableau.jpg", 1600, 1200, "Réseau technique au plafond et tableau de distribution sur chantier sanitaire Sopjani-tech Sàrl", "sanitaire", "Réseau plafond et tableau technique"),
    ("sanitaire-collecteurs-laiton-isoles.jpg", 1600, 1200, "Collecteurs sanitaires en laiton avec tuyaux isolés raccordés au plafond par Sopjani-tech Sàrl", "sanitaire", "Collecteurs laiton et tuyaux isolés"),
    ("sanitaire-local-technique-collecteurs.jpg", 1200, 1600, "Local technique avec collecteurs sanitaires et réseaux métalliques par Sopjani-tech Sàrl", "sanitaire", "Local technique collecteurs sanitaires"),
    ("sanitaire-reseaux-sol-chantier.jpg", 1600, 1200, "Pose de réseaux sanitaires au sol sur chantier par Sopjani-tech Sàrl", "sanitaire", "Réseaux sanitaires au sol"),
    ("sanitaire-tuyauterie-sol-raccords.jpg", 1600, 1200, "Tuyauterie sanitaire au sol avec raccords et supportage sur chantier Sopjani-tech Sàrl", "sanitaire", "Tuyauterie sanitaire au sol"),
    ("sanitaire-bati-support-geberit.jpg", 1600, 1200, "Bâti-support sanitaire Geberit avec réseaux eau et évacuation installé par Sopjani-tech Sàrl", "sanitaire", "Bâti-support sanitaire Geberit"),
    ("sanitaire-collecteur-bati-metallique.jpg", 1200, 1600, "Collecteur sanitaire sur bâti métallique avec tuyaux isolés par Sopjani-tech Sàrl", "sanitaire", "Collecteur sur bâti métallique"),
    ("sanitaire-bati-technique-boitier.jpg", 1200, 1600, "Bâti technique sanitaire avec boîtier de distribution et raccords laiton par Sopjani-tech Sàrl", "sanitaire", "Bâti technique sanitaire"),
    ("sanitaire-percements-gaines.jpg", 1600, 1200, "Percements béton et gaines pour réseaux sanitaires installés par Sopjani-tech Sàrl", "sanitaire", "Percements et gaines sanitaires"),
    ("sanitaire-bati-wc-geberit-sigma.jpg", 1600, 1200, "Bâti-support WC Geberit Sigma avec colonne d'évacuation installé par Sopjani-tech Sàrl", "sanitaire", "Bâti-support WC Geberit"),
    ("sanitaire-local-technique-tuyauterie.jpg", 1600, 1200, "Local technique sanitaire avec tuyauterie, manomètre et réseaux suspendus par Sopjani-tech Sàrl", "sanitaire", "Local technique sanitaire"),
    ("sanitaire-collecteur-vannes-filtre.jpg", 1200, 1600, "Collecteur sanitaire avec vannes, filtre et compteur d'eau installé par Sopjani-tech Sàrl", "sanitaire", "Collecteur, vannes et filtre"),
]

REALISATIONS_BY_CAT = {}
for _fn, _w, _h, _alt, _cat, _cap in REALISATIONS:
    REALISATIONS_BY_CAT.setdefault(_cat, []).append((_fn, _w, _h, _alt, _cap))

# Cas chantiers — titres concrets (lieux réels uniquement quand connus dans les légendes)
CASE_STUDIES = [
    {
        "title": "Centrale sprinkler sous eau",
        "location": "Suisse romande",
        "service": "Sprinkler",
        "href": "/sprinkler-protection-incendie/",
        "summary": "Collecteurs rouges, postes d'alarme et manomètres en local technique.",
        "image": "sprinkler-collecteur-rouges.jpg",
    },
    {
        "title": "Poste d'alarme sous air",
        "location": "Parking Nord",
        "service": "Sprinkler",
        "href": "/sprinkler-protection-incendie/",
        "summary": "Station sprinkler sous air avec vanne et contrôles d'alarme.",
        "image": "sprinkler-vanne-seche-victaulic.jpg",
    },
    {
        "title": "Conduits de ventilation galvanisés",
        "location": "Suisse romande",
        "service": "Ventilation",
        "href": "/ventilation/",
        "summary": "Pose de gaines en acier galvanisé.",
        "image": "ventilation-conduit-galvanise-chantier.jpg",
    },
    {
        "title": "Local technique sanitaire",
        "location": "Suisse romande",
        "service": "Sanitaire",
        "href": "/sanitaire/",
        "summary": "Collecteurs, réseaux métalliques et distribution en local technique.",
        "image": "sanitaire-local-technique-collecteurs.jpg",
    },
    {
        "title": "Tuyauterie sanitaire plafond",
        "location": "Suisse romande",
        "service": "Sanitaire",
        "href": "/sanitaire/",
        "summary": "Réseaux au plafond avec collecteurs laiton et supportage.",
        "image": "sanitaire-tuyauterie-plafond-collecteurs.jpg",
    },
    {
        "title": "Fabrication tuyauterie chauffage",
        "location": "Atelier",
        "service": "Chauffage",
        "href": "/chauffage/",
        "summary": "Assemblage de tuyauterie de chauffage préparé en atelier.",
        "image": "tuyauterie-fabrication-atelier.jpg",
    },
    {
        "title": "Unité de ventilation HVAC",
        "location": "Suisse romande",
        "service": "Ventilation",
        "href": "/ventilation/",
        "summary": "Unité HVAC raccordée à une gaine souple en local technique.",
        "image": "ventilation-unite-hvac-gaine.jpg",
    },
    {
        "title": "Bâti-support WC Geberit",
        "location": "Suisse romande",
        "service": "Sanitaire",
        "href": "/sanitaire/",
        "summary": "Installation bâti-support Geberit Sigma avec colonne d'évacuation.",
        "image": "sanitaire-bati-wc-geberit-sigma.jpg",
    },
]


def case_card_html(case, *, heading="h3"):
    img = case["image"]
    title = case["title"]
    loc = case["location"]
    svc = case["service"]
    summary = case["summary"]
    href = case["href"]
    return f"""<article class="case-card">
  <a class="case-card__media" href="/realisations/#cas-chantiers" tabindex="-1">
    {responsive_img(f"/assets/realisations/{img}", f"{title}, {svc}, {loc}", 640, 480, sizes=CARD_SIZES)}
  </a>
  <div class="case-card__body">
    <p class="case-card__meta"><span>{svc}</span> · <span>{loc}</span></p>
    <{heading} class="case-card__title"><a href="{href}">{title}</a></{heading}>
    <p class="case-card__summary">{summary}</p>
  </div>
</article>"""


def case_studies_grid(cases, *, limit=None, heading="h3"):
    items = cases[:limit] if limit else cases
    cards = "".join(case_card_html(c, heading=heading) for c in items)
    return f'<div class="case-grid">{cards}</div>'


def image_object_ld(fn, w, h, alt, cap):
    return {
        "@type": "ImageObject",
        "contentUrl": f"{SITE}/assets/realisations/{fn}",
        "url": f"{SITE}/assets/realisations/{fn}",
        "name": cap,
        "description": alt,
        "width": w,
        "height": h,
        "creditText": COMPANY_NAME,
        "creator": {"@type": "Organization", "name": COMPANY_NAME},
        "copyrightHolder": {"@type": "Organization", "name": COMPANY_NAME},
        "copyrightNotice": IMAGE_COPYRIGHT_NOTICE,
        "license": IMAGE_LICENSE_URL,
        "acquireLicensePage": IMAGE_ACQUIRE_LICENSE_URL,
    }


def gallery_html(images, cols=3):
    cards = []
    for fn, w, h, alt, cap in images:
        cards.append(f"""<figure class="gallery-card">
  {responsive_img(f"/assets/realisations/{fn}", alt, w, h, sizes=GALLERY_SIZES)}
  <figcaption>{cap}</figcaption>
</figure>""")
    return f'<div class="gallery gallery-cols-{cols}">{"".join(cards)}</div>'


def realisations_section(cat, limit=None):
    imgs = REALISATIONS_BY_CAT.get(cat, [])
    if limit:
        imgs = imgs[:limit]
    if not imgs:
        return ""
    return gallery_html(imgs, cols=3)


# Categories d'images pour le carousel magnétique par prestation.
SERVICE_CAROUSEL_CATS = {
    "chauffage": ["chauffage", "ventilation"],
    "ventilation": ["ventilation"],
    "climatisation": [],  # pas de photos dédiées pour l'instant (voir /realisations/)
    "sanitaire": ["sanitaire"],
    "depannage-sav": ["chauffage", "ventilation", "sanitaire"],
    "sprinkler-protection-incendie": ["sprinkler"],
}


def carousel_images_for_service(slug, gallery_cat=None, limit=8):
    """Images chantier pour le carousel (catégorie dédiée, sinon fallback)."""
    preferred = list(SERVICE_CAROUSEL_CATS.get(slug, []))
    if gallery_cat:
        cats = [gallery_cat] + [c for c in preferred if c != gallery_cat]
    else:
        cats = preferred
    seen = set()
    out = []
    for cat in cats:
        for item in REALISATIONS_BY_CAT.get(cat, []):
            fn = item[0]
            if fn in seen:
                continue
            seen.add(fn)
            out.append(item)
            if len(out) >= limit:
                return out
    return out


def magnetic_carousel_html(images, service_name):
    """Carousel magnétique type dock macOS — HTML sémantique, JS dans main.js."""
    if not images:
        return ""
    bars = []
    for i, (fn, w, h, alt, cap) in enumerate(images):
        safe_cap = cap.replace('"', "&quot;")
        photo = f"/assets/realisations/{fn}"
        bars.append(
            f'<button type="button" class="magnetic-bar" data-index="{i}" '
            f'data-src="{largest_variant_url(photo)}" '
            f'aria-label="{safe_cap}" aria-expanded="false" '
            f'style="background-image:url(\'{largest_variant_url(photo)}\')">'
            f'{responsive_img(photo, alt, w, h, sizes=CAROUSEL_SIZES, cls="magnetic-bar__img")}</button>'
        )
    return (
        f'<div class="magnetic-carousel" role="group" '
        f'aria-label="Galerie réalisations : {service_name}">'
        f'<div class="magnetic-carousel__track">{"".join(bars)}</div>'
        f'<div class="magnetic-carousel__backdrop" hidden aria-hidden="true"></div>'
        f"</div>"
    )


def extract_css():
    css_path = ROOT / "css" / "main.css"
    if css_path.exists() and ":root" in css_path.read_text(encoding="utf-8"):
        return
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<style>(.*?)</style>", idx, re.DOTALL)
    css = m.group(1).strip() if m else ""
    if not css:
        import subprocess
        try:
            old = subprocess.check_output(["git", "show", "HEAD:index.html"], text=True, cwd=ROOT)
            m2 = re.search(r"<style>(.*?)</style>", old, re.DOTALL)
            css = m2.group(1).strip() if m2 else ""
        except Exception:
            css = ""
    extra = """
.breadcrumbs { padding: 16px 0 0; font-size: 13px; color: var(--c-muted); }
.breadcrumbs ol { list-style: none; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.breadcrumbs li + li::before { content: "/"; margin-right: 6px; color: var(--c-faint); }
.breadcrumbs a:hover { color: var(--c-accent); }
.page-hero { padding: 56px 0 48px; }
.page-hero .hero-sub { max-width: 640px; }
.hub-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--c-border); border: 1px solid var(--c-border); border-radius: var(--radius); overflow: hidden; margin-top: 40px; }
.hub-card { background: var(--c-surface); padding: 28px 24px; display: flex; flex-direction: column; gap: 12px; transition: background .2s; }
.hub-card:hover { background: var(--c-bg3); }
.hub-card h3 { font-family: var(--font-display); font-size: 20px; font-weight: 700; color: var(--c-text); }
.hub-card p { font-size: 14px; color: var(--c-muted); line-height: 1.65; flex: 1; }
.hub-card .link-arrow { font-size: 13px; font-weight: 600; color: var(--c-accent); }
.content-section { padding: 64px 0; }
.content-section.alt { background: var(--c-bg3); }
.prose-block { max-width: 720px; }
.prose-block p { margin-bottom: 16px; color: var(--c-muted); font-size: 16px; line-height: 1.7; }
.prose-block h3 { font-family: var(--font-display); font-size: 20px; font-weight: 700; color: var(--c-text); margin: 28px 0 12px; }
.bullet-list { list-style: none; display: grid; gap: 10px; margin-top: 16px; }
.bullet-list li { padding-left: 18px; position: relative; color: var(--c-muted); font-size: 15px; line-height: 1.65; }
.bullet-list li::before { content: ""; position: absolute; left: 0; top: 11px; width: 8px; height: 2px; background: var(--c-accent); border-radius: 2px; }
.cta-band { background: var(--c-dark); color: #fff; padding: 48px 0; text-align: center; }
.cta-band h2 { font-family: var(--font-display); font-size: clamp(24px, 3vw, 36px); font-weight: 700; margin-bottom: 12px; }
.cta-band p { color: rgba(255,255,255,.75); margin-bottom: 24px; max-width: 520px; margin-left: auto; margin-right: auto; }
.cta-band .btn-primary { margin: 0 6px 8px; }
.zone-links { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }
.zone-pill { display: inline-flex; padding: 10px 18px; background: var(--c-surface); border: 1px solid var(--c-border); border-radius: var(--radius); font-size: 14px; font-weight: 600; transition: border-color .2s; }
.zone-pill:hover { border-color: var(--c-accent); color: var(--c-accent); }
.contact-form { display: grid; gap: 16px; max-width: 520px; margin-top: 24px; }
.contact-form label { display: block; font-size: 13px; font-weight: 600; color: var(--c-text); margin-bottom: 6px; }
.contact-form input, .contact-form select, .contact-form textarea { width: 100%; padding: 12px 14px; border: 1px solid var(--c-border); border-radius: var(--radius); font-family: var(--font-body); font-size: 15px; background: var(--c-surface); }
.contact-form textarea { min-height: 120px; resize: vertical; }
header .header-inner { height: 56px; gap: 16px; }
header .logo-wrap img { width: 48px !important; height: auto; }
header .logo-text { font-size: 15px; }
header .logo-sub { font-size: 9px; }
header .header-cta { gap: 8px; }
header .tel-btn { font-size: 13px; gap: 6px; }
header .header-cta .btn-primary { padding: 9px 14px; font-size: 11px; letter-spacing: 0.06em; }
header .nav-main { display: flex; align-items: center; gap: 18px; }
header .nav-item { position: relative; }
header .nav-main > a, header .nav-trigger {
  font-family: var(--font-display); font-size: 12px; font-weight: 600; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--c-muted); transition: color 0.2s; white-space: nowrap;
}
header .nav-main > a { padding: 6px 0; }
header .nav-trigger {
  background: none; border: none; cursor: pointer; padding: 6px 0;
  display: inline-flex; align-items: center; gap: 5px;
}
header .nav-trigger::after {
  content: ""; width: 0; height: 0; border-left: 3px solid transparent; border-right: 3px solid transparent;
  border-top: 4px solid currentColor; margin-top: 1px; opacity: 0.65; transition: transform 0.2s;
}
header .nav-item.is-open .nav-trigger::after { transform: rotate(180deg); }
header .nav-main > a:hover, header .nav-trigger:hover, header .nav-item.is-open .nav-trigger { color: var(--c-accent); }
header .nav-submenu {
  display: none; position: absolute; top: calc(100% + 6px); left: 0; min-width: 220px;
  background: var(--c-bg2); border: 1px solid var(--c-border); border-radius: var(--radius);
  box-shadow: 0 8px 24px rgba(16, 32, 43, 0.1); padding: 6px 0; z-index: 300;
}
header .nav-item.is-open .nav-submenu { display: block; }
header .nav-submenu a {
  display: block; padding: 8px 14px; font-family: var(--font-body); font-size: 13px; font-weight: 500;
  letter-spacing: normal; text-transform: none; color: var(--c-muted);
}
header .nav-submenu a:hover { background: var(--c-bg3); color: var(--c-accent); }
header .nav-submenu-all { font-weight: 600; border-bottom: 1px solid var(--c-border2); margin-bottom: 2px; padding-bottom: 8px; }
.mobile-nav-group { border-bottom: 1px solid var(--c-border2); }
.mobile-nav-toggle {
  width: 100%; display: flex; align-items: center; justify-content: space-between;
  font-family: var(--font-display); font-size: 14px; font-weight: 600; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--c-muted); background: none; border: none; cursor: pointer;
  padding: 12px 0; text-align: left;
}
.mobile-nav-toggle::after {
  content: ""; width: 0; height: 0; border-left: 4px solid transparent; border-right: 4px solid transparent;
  border-top: 5px solid currentColor; opacity: 0.6; transition: transform 0.2s;
}
.mobile-nav-group.is-open .mobile-nav-toggle { color: var(--c-accent); }
.mobile-nav-group.is-open .mobile-nav-toggle::after { transform: rotate(180deg); }
.mobile-nav-panel { display: none; padding: 0 0 10px 10px; }
.mobile-nav-group.is-open .mobile-nav-panel { display: flex; flex-direction: column; gap: 2px; }
.mobile-nav-panel a {
  font-size: 13px !important; text-transform: none !important; letter-spacing: normal !important;
  padding: 8px 0 !important; border-bottom: none !important; color: var(--c-muted);
}
.mobile-nav-panel a:hover { color: var(--c-accent); }
@media (max-width: 1024px) { header .nav-main { display: none !important; } .hub-grid { grid-template-columns: 1fr 1fr; } }
@media (max-width: 768px) { .hub-grid { grid-template-columns: 1fr; } .page-hero { padding: 40px 0 32px; } }
"""
    (ROOT / "css" / "main.css").write_text(css + extra, encoding="utf-8")


def schema_json(graph):
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


def webpage_schema(title, description, url):
    return {
        "@type": "WebPage",
        "@id": f"{url}#webpage",
        "url": url,
        "name": title,
        "description": description,
        "isPartOf": {"@id": f"{SITE}/#website"},
        "about": {"@id": f"{SITE}/#organization"},
        "inLanguage": "fr-CH",
    }


def faq_schema(items):
    """FAQPage JSON-LD — plain text only (strip markup from answers used also in HTML)."""
    def plain(text):
        return re.sub(r"<[^>]+>", "", text)
    return {
        "@type": "FAQPage",
        "mainEntity": [{
            "@type": "Question",
            "name": plain(q),
            "acceptedAnswer": {"@type": "Answer", "text": plain(a)},
        } for q, a in items],
    }


def base_graph(title, description, url, crumbs=None, faq=None, extra=None):
    graph = [ORG_SCHEMA, WEBSITE_SCHEMA, webpage_schema(title, description, url)]
    if crumbs:
        graph.append(breadcrumb_schema(crumbs))
    if faq:
        graph.append(faq_schema(faq))
    if extra:
        graph.extend(extra if isinstance(extra, list) else [extra])
    return graph


def breadcrumbs_html(items):
    lis = []
    for i, (label, url) in enumerate(items):
        if i < len(items) - 1:
            lis.append(f'<li><a href="{url}">{label}</a></li>')
        else:
            lis.append(f"<li aria-current=\"page\">{label}</li>")
    return f'<nav class="breadcrumbs" aria-label="Fil d\'Ariane"><ol>{"".join(lis)}</ol></nav>'


def mobile_quick_bar(*, sticky=False):
    cls = "mobile-quick-bar mobile-quick-bar--sticky" if sticky else "mobile-quick-bar"
    wa_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" '
        'aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.435 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413"/></svg>'
    )
    return f"""<div class="{cls}" id="mobileStickyBar" role="group" aria-label="Actions de contact rapides">
  <a href="{WA}" class="mobile-sticky-wa track-whatsapp" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{wa_svg}</a>
  <a href="tel:{PHONE}" class="mobile-sticky-call track-phone">Appeler</a>
  <a href="/contact/#contact-form" class="mobile-sticky-devis track-devis">Devis</a>
</div>"""


def header(*, show_seat=True):
    svc_sub = '<a href="/prestations/" class="nav-submenu-all">Toutes les prestations</a>' + "".join(
        service_nav_link(s, n, submenu=True) for s, n, _ in SERVICES
    )
    zone_sub = '<a href="/zones-intervention/" class="nav-submenu-all">Toutes les zones</a>' + "".join(
        f'<a href="/{z}/" role="menuitem">{n}</a>' for z, n, _ in ZONES
    )
    mobile_svc_panel = '<a href="/prestations/">Toutes les prestations</a>' + "".join(
        service_nav_link(s, n) for s, n, _ in SERVICES
    )
    mobile_zones_panel = '<a href="/zones-intervention/">Toutes les zones</a>' + "".join(
        f'<a href="/{z}/">{n}</a>' for z, n, _ in ZONES
    )
    mobile_svc = f"""<div class="mobile-nav-group">
      <button type="button" class="mobile-nav-toggle" aria-expanded="false">Prestations</button>
      <div class="mobile-nav-panel">{mobile_svc_panel}</div>
    </div>"""
    mobile_zones = f"""<div class="mobile-nav-group">
      <button type="button" class="mobile-nav-toggle" aria-expanded="false">Zones d'intervention</button>
      <div class="mobile-nav-panel">{mobile_zones_panel}</div>
    </div>"""
    if show_seat:
        topbar_left = (
            f'Société basée à <a href="/romont/">{ADDRESS_LOCALITY}</a>. Interventions en Suisse romande'
        )
    else:
        topbar_left = "Interventions en Suisse romande"
    header_phone_svg = (
        '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        '<path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/>'
        "</svg>"
    )
    phone_aria = f"Appeler le {PHONE_DISP}"
    return f"""<div class="topbar" role="complementary" aria-label="Coordonnées">
  <div class="container topbar-inner">
    <p class="topbar-left">{topbar_left}</p>
    <p class="topbar-right">
      <a href="tel:{PHONE}" class="track-phone topbar-phone">{PHONE_DISP}</a>
      <span class="topbar-extra">
        <span aria-hidden="true">·</span>
        <a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a>
        <span aria-hidden="true">·</span>
        <span>Horaires&nbsp;: {HOURS}</span>
      </span>
    </p>
  </div>
</div>
<header class="site-header">
  <div class="container">
    <div class="header-inner">
      <a href="/" class="logo-wrap">
        <img class="logo-img logo-img--responsive" src="{LOGO_HEADER}" alt="{COMPANY_NAME}" width="160" height="78" loading="eager" decoding="async">
        <span class="sr-only"> – Accueil</span>
      </a>
      <nav class="nav-main" aria-label="Navigation principale">
        <a href="/">Accueil</a>
        <div class="nav-item">
          <button type="button" class="nav-trigger" aria-expanded="false" aria-haspopup="true">Prestations</button>
          <div class="nav-submenu" role="menu">{svc_sub}</div>
        </div>
        <a href="/realisations/">Réalisations</a>
        <div class="nav-item">
          <button type="button" class="nav-trigger" aria-expanded="false" aria-haspopup="true">Zones</button>
          <div class="nav-submenu" role="menu">{zone_sub}</div>
        </div>
        <a href="/a-propos/">À propos</a>
        <a href="/contact/">Contact</a>
      </nav>
      <div class="header-cta">
        <a href="tel:{PHONE}" class="tel-btn track-phone">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 014.69 12 19.79 19.79 0 011.61 3.4 2 2 0 013.6 1.22h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L7.91 8.8a16 16 0 006.29 6.29l.96-.96a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/></svg>
          {PHONE_DISP}
        </a>
        <a href="/contact/" class="btn btn-brand track-devis">Demander un devis</a>
      </div>
      <div class="header-mobile-tools">
      <a href="tel:{PHONE}" class="header-phone track-phone" aria-label="{phone_aria}">{header_phone_svg}</a>
      <button class="burger" id="burger" type="button" aria-label="Ouvrir le menu" aria-controls="mobileNav" aria-expanded="false"><span></span><span></span><span></span></button>
      </div>
    </div>
  </div>
</header>
<div class="mobile-nav-overlay" id="mobileNavOverlay" hidden></div>
<nav class="mobile-nav" id="mobileNav" aria-label="Navigation mobile" aria-hidden="true">
  <div class="mobile-nav-inner">
    <div class="mobile-nav-toolbar">
      <p class="mobile-nav-title">Menu</p>
      <button type="button" class="mobile-nav-close" id="mobileNavClose" aria-label="Fermer le menu">
        <span aria-hidden="true"></span><span aria-hidden="true"></span>
      </button>
    </div>
    <div class="mobile-nav-scroll">
    <a href="/" class="mobile-nav-link">Accueil</a>
    {mobile_svc}
    <a href="/realisations/" class="mobile-nav-link">Réalisations</a>
    {mobile_zones}
    <a href="/a-propos/" class="mobile-nav-link">À propos</a>
    <a href="/contact/" class="mobile-nav-link">Contact</a>
    </div>
    <div class="mobile-nav-cta">
      <a href="/contact/#contact-form" class="btn btn-brand track-devis">Demander un devis</a>
    </div>
  </div>
</nav>"""


def linkedin_icon_link():
    """Icône LinkedIn inline — pied de page uniquement (pas la barre d'appel mobile)."""
    return (
        f'<a class="site-footer__linkedin" href="{LINKEDIN_URL}" '
        f'target="_blank" rel="noopener noreferrer" '
        f'aria-label="{COMPANY_NAME} sur LinkedIn">'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'width="22" height="22" aria-hidden="true" focusable="false">'
        '<path fill="currentColor" d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'
        "</svg></a>"
    )


def whatsapp_icon_link():
    """Icône WhatsApp inline — même URL que le reste du site, pied de page uniquement."""
    return (
        f'<a class="site-footer__whatsapp track-whatsapp" href="{WA}" '
        f'target="_blank" rel="noopener noreferrer" '
        f'aria-label="Écrire à {COMPANY_NAME} sur WhatsApp">'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'width="22" height="22" aria-hidden="true" focusable="false">'
        '<path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.435 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413"/>'
        "</svg></a>"
    )


def site_dev_credit_link():
    return (
        f'<a href="{SITE_DEV_CREDIT_URL}" target="_blank" rel="noopener">'
        f"{SITE_DEV_CREDIT_NAME}</a>"
    )


def site_dev_credit_footer():
    return (
        f'<p class="site-footer__credit">Site, développement et référencement : '
        f"{site_dev_credit_link()}</p>"
    )


def footer():
    svc_chips = "".join(
        f'<li><a href="/{s}/">{n}</a></li>' for s, n, _ in SERVICES
    )
    zone_chips = (
        '<li><a href="/zones-intervention/">Toutes</a></li>'
        + "".join(f'<li><a href="/{z}/">{n}</a></li>' for z, n, _ in ZONES)
    )
    return f"""<footer class="site-footer" role="contentinfo">
  <div class="container site-footer__inner">
    <div class="site-footer__top">
      <a href="/" class="footer-logo-wrap">
        <img class="logo-img logo-img--responsive" src="{LOGO_FOOTER}" alt="{COMPANY_NAME}" width="120" height="36" loading="lazy" decoding="async">
      </a>
      <p class="site-footer__tagline">{CVCS_GROUP} · Sprinkler · Suisse romande</p>
    </div>
    <div class="site-footer__rows">
      <div class="site-footer__row">
        <p class="site-footer__label">Services</p>
        <ul class="site-footer__chips">{svc_chips}</ul>
      </div>
      <div class="site-footer__row">
        <p class="site-footer__label">Zones</p>
        <ul class="site-footer__chips">{zone_chips}</ul>
      </div>
      <div class="site-footer__row">
        <p class="site-footer__label">Entreprise</p>
        <ul class="site-footer__chips">
          <li><a href="/">Accueil</a></li>
          <li><a href="/a-propos/">À propos</a></li>
          <li><a href="/realisations/">Réalisations</a></li>
          <li><a href="/contact/">Contact</a></li>
        </ul>
      </div>
      <div class="site-footer__row site-footer__row--contact">
        <div class="site-footer__contact-head">
          <p class="site-footer__label">Contact</p>
          <span class="site-footer__socials">
            {linkedin_icon_link()}
            {whatsapp_icon_link()}
          </span>
        </div>
        <ul class="site-footer__contact">
          <li><a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a></li>
          <li><a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a></li>
          <li><a href="{MAP_URL}" target="_blank" rel="noopener noreferrer">{ADDRESS_FULL}</a></li>
          <li>{HOURS}</li>
          <li><a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">{google_reviews_proof_label()}</a></li>
        </ul>
      </div>
    </div>
    <div class="site-footer__bottom">
      <p class="site-footer__copy">© {COPYRIGHT_YEAR} {COMPANY_NAME}</p>
      <nav class="site-footer__legal" aria-label="Informations légales">
        <a href="/mentions-legales/">Mentions légales</a>
        <a href="/politique-confidentialite/">Confidentialité</a>
        <a href="/plan-du-site/">Plan du site</a>
      </nav>
      {site_dev_credit_footer()}
    </div>
  </div>
</footer>"""


def cookie_banner():
    # Barre compacte (mobile) / carte bas-gauche (desktop) : position fixe, aucun voile, zéro CLS.
    return """<div id="cookieBanner" class="cookie-banner" role="dialog" aria-label="Information sur les cookies" hidden>
  <p class="cookie-banner__text">Cookies de statistiques, au choix. <a href="/politique-confidentialite/">En savoir plus</a></p>
  <div class="cookie-banner__actions">
    <button type="button" class="cookie-banner__btn" id="cookieRefuse">Refuser</button>
    <button type="button" class="cookie-banner__btn" id="cookieAccept">Accepter</button>
  </div>
</div>"""


def faq_section_head(title="Questions fréquentes", label="FAQ"):
    return f"""<div class="faq-head">
    <span class="label">{label}</span>
    <div class="rule"></div>
    <h2 class="section-title" id="faq-title">{title}</h2>
  </div>"""


def faq_html(items, group_name="faq"):
    """FAQ en <details> natif (NN/g : progressive disclosure). JSON-LD FAQPage à part."""
    blocks = []
    for i, (q, a) in enumerate(items, start=1):
        blocks.append(f"""<details class="faq-details" name="{group_name}">
  <summary class="faq-summary">
    <span class="faq-idx" aria-hidden="true">{i:02d}</span>
    <span class="faq-q-text">{q}</span>
    <span class="faq-icon" aria-hidden="true"></span>
  </summary>
  <div class="faq-a-panel"><p>{a}</p></div>
</details>""")
    return f'<div class="faq-list faq-list--details">{"".join(blocks)}</div>'


def details_accordion(items, heading="Détails réglementaires et techniques", group_name="expertise"):
    """Accordéon normes / détails denses — hors JSON-LD FAQPage."""
    if not items:
        return ""
    blocks = []
    for i, (q, a) in enumerate(items, start=1):
        blocks.append(f"""<details class="details-item" name="{group_name}">
  <summary class="details-summary">
    <span class="faq-idx" aria-hidden="true">{i:02d}</span>
    <span class="faq-q-text">{q}</span>
    <span class="faq-icon" aria-hidden="true"></span>
  </summary>
  <div class="details-panel"><p>{a}</p></div>
</details>""")
    return f"""<div class="details-accordion">
  <h3 class="details-accordion__title">{heading}</h3>
  <p class="details-accordion__hint">Ouvrez un volet uniquement si vous souhaitez le détail.</p>
  <div class="details-accordion__list">{"".join(blocks)}</div>
</div>"""


def z_interventions(items):
    """Grille Z-pattern (NN/g) : lecture gauche→droite alternée pour Types d'interventions."""
    rows = []
    for i, text in enumerate(items):
        flip = " z-row--flip" if i % 2 else ""
        rows.append(f"""<article class="z-row{flip}">
  <div class="z-row__visual" aria-hidden="true"><span class="z-row__num">{i + 1:02d}</span></div>
  <div class="z-row__body"><p>{text}</p></div>
</article>""")
    return f'<div class="z-grid">{"".join(rows)}</div>'


def problem_chips(items):
    """Liste scannable de problématiques (pastilles / puces)."""
    if isinstance(items, str):
        return items
    lis = "".join(f"<li>{item}</li>" for item in items)
    return f'<ul class="problem-list">{lis}</ul>'


def problems_interventions_section(tone, problems, interventions):
    """Section fusionnée 2 colonnes : problématiques | interventions (Z-pattern)."""
    alt = " svc-section--alt" if tone % 2 else ""
    problems_html = problem_chips(problems)
    interventions_html = z_interventions(interventions) if isinstance(interventions, (list, tuple)) else interventions
    return f"""<section class="content-section svc-section{alt}" id="diagnostic-interventions" aria-labelledby="problems-title">
  <div class="container svc-section__inner">
    <div class="svc-split">
      <div class="svc-split__col svc-split__col--problems">
        <h2 class="section-title" id="problems-title">Problématiques traitées</h2>
        {problems_html}
      </div>
      <div class="svc-split__col svc-split__col--interventions">
        <h2 class="section-title" id="interventions-title">Types d'interventions</h2>
        {interventions_html}
      </div>
    </div>
  </div>
</section>"""


def svc_section(tone, section_id, title, inner, lead="", narrow=True, heading_id=None):
    """Section prestation avec fond alterné (tone pair = clair, impair = alt)."""
    alt = " svc-section--alt" if tone % 2 else ""
    hid = heading_id or f"{section_id}-title"
    lead_html = f'<p class="prose-lead">{lead}</p>' if lead else ""
    body_cls = "svc-section__body prose-block" if narrow else "svc-section__body"
    return f"""<section class="content-section svc-section{alt}" id="{section_id}" aria-labelledby="{hid}">
  <div class="container svc-section__inner">
    <div class="svc-section__head">
      <h2 class="section-title" id="{hid}">{title}</h2>
      {lead_html}
    </div>
    <div class="{body_cls}">{inner}</div>
  </div>
</section>"""


def google_reviews_stats():
    """Note et nombre d'avis Google réels (GOOGLE_REVIEWS) — pas de chiffres inventés."""
    n = len(GOOGLE_REVIEWS)
    if not n:
        return "—", 0
    avg = round(sum(r["rating"] for r in GOOGLE_REVIEWS) / n, 1)
    # Toujours une décimale FR (ex. 5,0) — aligné sur le bloc avis
    avg_disp = f"{avg:.1f}".replace(".", ",")
    return avg_disp, n


def google_reviews_proof_label():
    """Libellé unique partout : « 5,0/5 · 2 avis » (len(GOOGLE_REVIEWS) uniquement)."""
    avg_disp, n = google_reviews_stats()
    if not n:
        return "Avis Google"
    return f"{avg_disp}/5 · {n} avis"


def trust_strip():
    """Preuves de confiance compactes — avis Google réels + zones (pas de stats inventées)."""
    zone_list = "".join(f'<li><a href="/{z}/">{n}</a></li>' for z, n, _ in ZONES)
    avg_disp, n = google_reviews_stats()
    google_item = ""
    if n:
        google_item = f"""<div class="trust-item trust-item--google">
      <strong>{avg_disp}/5</strong>
      <span><a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">{n} avis Google</a></span>
    </div>"""
    return f"""<section class="trust-bar site-trust" aria-label="Preuves de confiance">
  <div class="container trust-bar-grid trust-bar-grid--factual">
    {google_item}
    <div class="trust-item trust-item--zones">
      <strong>Zones d'intervention</strong>
      <ul>{zone_list}</ul>
    </div>
  </div>
</section>"""


def _stars_svg(rating=5):
    """Étoiles accessibles (5 max) — SVG inline, pas d’emoji."""
    full = max(0, min(5, int(rating)))
    star = (
        '<svg class="g-review__star" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false">'
        '<path fill="currentColor" d="M12 2.5l2.9 5.88 6.49.94-4.7 4.58 1.11 6.47L12 17.77l-5.8 3.05 1.11-6.47-4.7-4.58 6.49-.94L12 2.5z"/>'
        "</svg>"
    )
    return f'<span class="g-review__stars" role="img" aria-label="{full} sur 5">{star * full}</span>'


def google_g_mark():
    return (
        '<svg class="g-review__g" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false">'
        '<path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z"/>'
        '<path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>'
        '<path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>'
        '<path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>'
        "</svg>"
    )


def google_reviews_section(*, heading_id="avis-google-title"):
    """Bloc avis Google — citations éditoriales + lien fiche (pas de widget générique)."""
    avg_disp, n = google_reviews_stats()
    if not n:
        return ""
    items = []
    for r in GOOGLE_REVIEWS:
        badge = f'<span class="g-review__badge">{r["badge"]}</span>' if r.get("badge") else ""
        items.append(
            f"""<blockquote class="g-review" cite="{GOOGLE_BUSINESS_URL}">
  <div class="g-review__top">
    <span class="g-review__avatar" aria-hidden="true">{r["initial"]}</span>
    <div class="g-review__who">
      <cite class="g-review__name">{r["author"]}</cite>
      {badge}
      <p class="g-review__when"><time datetime="{r["date_published"]}">{r["date_label"]}</time> · via Google</p>
    </div>
    {_stars_svg(r["rating"])}
  </div>
  <p class="g-review__body">« {r["body"]} »</p>
</blockquote>"""
        )
    return f"""<section class="g-reviews" aria-labelledby="{heading_id}">
  <div class="container">
    <div class="g-reviews__head">
      <div class="g-reviews__brand">
        {google_g_mark()}
        <div>
          <h2 class="section-title" id="{heading_id}">Avis clients Google</h2>
          <p class="g-reviews__score"><strong>{avg_disp}/5</strong> · {n} avis affichés · source Google</p>
        </div>
      </div>
      <a href="{GOOGLE_BUSINESS_URL}" class="btn btn-secondary track-google" target="_blank" rel="noopener noreferrer">Voir la fiche Google</a>
    </div>
    <div class="g-reviews__grid">{"".join(items)}</div>
  </div>
</section>"""


def hero_image_for(key):
    """Chemin hero JPEG/PNG (sources sous assets/heroes/ + variantes WebP générées)."""
    path = f"/assets/heroes/{key}.jpg"
    return path


# Alt factuels des photos hero (distincts du H1 — voir scripts/build-hero-from-realisations.py)
HERO_IMAGE_ALTS = {
    "chauffage": "Fabrication en atelier d'un assemblage de tuyauterie de chauffage par Sopjani-tech Sàrl",
    "ventilation": "Conduit de ventilation en acier galvanisé installé sur chantier par Sopjani-tech Sàrl",
    "sanitaire": "Local technique avec collecteurs sanitaires et réseaux métalliques par Sopjani-tech Sàrl",
    "depannage-sav": "Local technique sanitaire avec tuyauterie, manomètre et réseaux suspendus par Sopjani-tech Sàrl",
    "sprinkler-protection-incendie": "Centrale sprinkler sous eau avec tuyauterie rouge et vannes en local technique, par Sopjani-tech Sàrl",
}


def hero_alt_for(key):
    return HERO_IMAGE_ALTS.get(key, "")


HERO_SIZES = "100vw"
CARD_SIZES = "(max-width: 800px) 92vw, 360px"
GALLERY_SIZES = "(max-width: 800px) 92vw, 380px"
TEAM_SIZES = "(max-width: 640px) 200px, 280px"
CAROUSEL_SIZES = "(max-width: 800px) 46vw, 240px"


def _attr(value):
    return str(value).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def image_variants(src):
    """Variantes WebP déjà générées à côté du fichier source. Plus petite d'abord."""
    rel = src.lstrip("/")
    path = ROOT / rel
    stem = path.stem
    parent = path.parent
    if "/heroes/" in src:
        # Ex. home-1024.webp, a-propos-1600.webp — largeurs arbitraires (pas d'upscale au-delà du master).
        found = []
        for variant in sorted(parent.glob(f"{stem}-*.webp")):
            m = re.fullmatch(re.escape(stem) + r"-(\d+)", variant.stem)
            if not m:
                continue
            w = int(m.group(1))
            found.append((f"/{variant.relative_to(ROOT).as_posix()}", w))
        found.sort(key=lambda x: x[1])
        return found
    if "/equipe/" in src:
        widths = (400,)
    else:
        widths = (640,)
    found = []
    for width in widths:
        variant = path.with_name(f"{stem}-{width}.webp")
        if variant.is_file():
            found.append((f"/{variant.relative_to(ROOT).as_posix()}", width))
    return found


def largest_variant_url(src):
    variants = image_variants(src)
    return variants[-1][0] if variants else src


def responsive_img(src, alt, width, height, *, sizes, loading="lazy", fetchpriority=None, cls=""):
    """srcset WebP. Le JPEG d'origine reste la repli si aucune variante n'existe."""
    alt_attr = _attr(alt)
    class_attr = f' class="{cls}"' if cls else ""
    priority = f' fetchpriority="{fetchpriority}"' if fetchpriority else ""
    lazy = f' loading="{loading}"' if loading else ""
    # Le décodage async retarde l'affichage de l'image LCP.
    decoding = "" if fetchpriority == "high" else ' decoding="async"'
    variants = image_variants(src)
    if not variants:
        return (
            f'<img src="{src}" alt="{alt_attr}" width="{width}" height="{height}"'
            f'{lazy}{decoding}{priority}{class_attr}>'
        )
    srcset = ", ".join(f"{url} {w}w" for url, w in variants)
    default = variants[0][0]
    return (
        f'<img src="{default}" srcset="{srcset}" sizes="{sizes}" alt="{alt_attr}" '
        f'width="{width}" height="{height}"{lazy}{decoding}{priority}{class_attr}>'
    )


def lcp_preload_from_body(body):
    match = re.search(r'<img\b[^>]*\bfetchpriority="high"[^>]*>', body)
    if not match:
        return ""
    tag = match.group(0)
    src = re.search(r'\bsrc="([^"]+)"', tag)
    srcset = re.search(r'\bsrcset="([^"]+)"', tag)
    sizes = re.search(r'\bsizes="([^"]+)"', tag)
    if not src:
        return ""
    parts = [f'href="{src.group(1)}"']
    if srcset:
        parts.append(f'imagesrcset="{srcset.group(1)}"')
    if sizes:
        parts.append(f'imagesizes="{sizes.group(1)}"')
    return f'  <link rel="preload" as="image" {" ".join(parts)} fetchpriority="high">\n'


def page_hero(label, h1, sub, *, icon_html="", primary_href="/contact/", primary_label="Demander un devis", primary_class="btn-brand track-devis", secondary_href=None, secondary_label=None, secondary_class="btn-secondary-on-dark track-phone", show_ctas=True, image=None, image_alt="", subject_right=False):
    """Hero unifié — photo plein cadre + fondu navy si `image` fourni."""
    if secondary_href is None:
        secondary_href = f"tel:{PHONE}"
    if secondary_label is None:
        secondary_label = PHONE_DISP
    # Sur fond photo, CTA secondaire = outline clair (sauf urgence)
    if image and secondary_class == "btn-secondary track-phone":
        secondary_class = "btn-secondary-on-dark track-phone"
    if image and primary_class == "btn-brand track-devis":
        primary_class = "btn-brand btn-brand--on-dark track-devis"
    icon_block = f"\n      {icon_html}" if icon_html else ""
    ctas = ""
    if show_ctas:
        ctas = f"""
      <div class="hero-ctas">
        <a href="{primary_href}" class="btn {primary_class}">{primary_label}</a>
        <a href="{secondary_href}" class="btn {secondary_class}">{secondary_label}</a>
      </div>"""
    if image:
        alt = image_alt or h1
        hero_img = responsive_img(image, alt, 2000, 1125, sizes=HERO_SIZES, loading="", fetchpriority="high")
        subject_cls = " hero--subject-right" if subject_right else ""
        return f"""<section class="page-hero hero hero--photo{subject_cls}" aria-labelledby="page-h1">
  <div class="hero-media">
    {hero_img}
  </div>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="container hero-inner">
    <div class="hero-content">
      <p class="hero-eyebrow">{label}</p>{icon_block}
      <h1 id="page-h1">{h1}</h1>
      <p class="hero-sub">{sub}</p>{ctas}
    </div>
  </div>
</section>"""
    return f"""<section class="page-hero hero" aria-labelledby="page-h1">
  <div class="container">
    <p class="hero-eyebrow">{label}</p>{icon_block}
    <h1 id="page-h1">{h1}</h1>
    <p class="hero-sub">{sub}</p>{ctas}
  </div>
</section>"""


def cta_band(title="Besoin d'un devis ou d'un dépannage ?", text="", *, phone_first=False):
    if not text:
        text = f"Dites la commune, le bâtiment et les travaux, ou la panne. Horaires : {HOURS}."
    if phone_first:
        buttons = f"""<a href="tel:{PHONE}" class="btn btn-urgence track-phone">Appeler · {PHONE_DISP}</a>
    <a href="/contact/#contact-form" class="btn btn-brand btn-brand--on-dark track-devis">Demander un devis</a>"""
    else:
        buttons = f"""<a href="/contact/" class="btn btn-brand track-devis">Demander un devis</a>
    <a href="tel:{PHONE}" class="btn btn-secondary-on-dark track-phone">{PHONE_DISP}</a>"""
    return f"""<section class="cta-band" aria-label="Appel à l'action">
  <div class="container">
    <h2>{title}</h2>
    <p>{text}</p>
    <div class="cta-band__actions">
    {buttons}
    </div>
  </div>
</section>"""


FONT_PRELOADS = (
    '  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/outfit-latin.woff2" crossorigin>\n'
    '  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/source-sans-3-latin.woff2" crossorigin>\n'
)


def gsc_verification_meta():
    if GOOGLE_SITE_VERIFICATION:
        return f'  <meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}">\n'
    return "  <!-- TODO GSC : renseigner GOOGLE_SITE_VERIFICATION dans build_site.py -->\n"


def analytics_head():
    return """  <script>window.dataLayer = window.dataLayer || []; function gtag(){ dataLayer.push(arguments); }</script>"""


def clarity_head():
    """Microsoft Clarity : chargé par js/main.js seulement après « Accepter » (voir loadClarity)."""
    return ""
    if not CLARITY_PROJECT_ID:
        return ""
    return f"""  <script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "{CLARITY_PROJECT_ID}");
  </script>
"""


def page_shell(title, description, canonical, schema_graph, body, crumbs=None, *, robots="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1", show_seat=True):
    # Fil d'Ariane : conservé en JSON-LD uniquement (pas d'affichage visible)
    crumbs_html = ""
    safe_title = title.replace('"', "&quot;")
    safe_desc = description.replace('"', "&quot;")
    # Merci / pages utilitaires : pas de JSON-LD (schema_graph falsy)
    schema_tag = (
        f'  <script type="application/ld+json">{schema_json(schema_graph)}</script>\n'
        if schema_graph
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="fr-CH">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="robots" content="{robots}">
  <meta name="geo.region" content="CH-FR">
  <meta name="geo.placename" content="Suisse romande">
  <meta name="geo.position" content="46.6917;6.9119">
  <meta name="ICBM" content="46.6917, 6.9119">
  <meta name="theme-color" content="{THEME_COLOR}">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="{FAVICON_SVG}" type="image/svg+xml">
  <link rel="icon" href="{FAVICON_PATH}" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="{APPLE_TOUCH_ICON}" sizes="180x180">
{gsc_verification_meta()}  <meta property="og:type" content="website">
  <meta property="og:locale" content="fr_CH">
  <meta property="og:title" content="{safe_title}">
  <meta property="og:description" content="{safe_desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="{COMPANY_NAME}">
  <meta property="og:image" content="{OG_IMAGE}">
  <meta property="og:image:secure_url" content="{OG_IMAGE}">
  <meta property="og:image:type" content="{OG_IMAGE_TYPE}">
  <meta property="og:image:width" content="{OG_IMAGE_WIDTH}">
  <meta property="og:image:height" content="{OG_IMAGE_HEIGHT}">
  <meta property="og:image:alt" content="{COMPANY_NAME} — Chauffage, ventilation, climatisation et sanitaire en Suisse romande">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{safe_title}">
  <meta name="twitter:description" content="{safe_desc}">
  <meta name="twitter:image" content="{OG_IMAGE}">
  <meta name="twitter:image:alt" content="{COMPANY_NAME} — CVCS Suisse romande">
{lcp_preload_from_body(body)}{FONT_PRELOADS}  <link rel="stylesheet" href="/css/main.css?v={int((ROOT / 'css' / 'main.css').stat().st_mtime)}">
{clarity_head()}{analytics_head()}
{schema_tag}</head>
<body>
{header(show_seat=show_seat)}
<main>
{crumbs_html}
{body}
</main>
{footer()}
{cookie_banner()}
<script src="/js/main.js" defer></script>
</body>
</html>"""


def email_off(content):
    """Empêche l'obfuscation e-mail de Cloudflare (liens /cdn-cgi/l/email-protection en 404)."""
    if "<!--email_off-->" in content or "@" not in content:
        return content
    content = content.replace("<head>", "<head>\n<!--email_off-->", 1)
    return content.replace("</body>", "<!--/email_off-->\n</body>", 1)


def mark_current_nav(path_parts, content):
    """aria-current="page" sur le lien de navigation principale de la page courante."""
    if path_parts[-1] != "index.html":
        return content
    url = "/" + "/".join(path_parts[:-1]) + ("/" if len(path_parts) > 1 else "")
    def sub(m):
        block = m.group(0)
        return block.replace(f'<a href="{url}">', f'<a href="{url}" aria-current="page">', 1)
    content = re.sub(r'<nav class="nav-main".*?</nav>', sub, content, count=1, flags=re.S)
    return re.sub(r'<nav class="mobile-nav".*?</nav>', lambda m: m.group(0).replace(f'<a href="{url}" class="mobile-nav-link">', f'<a href="{url}" class="mobile-nav-link" aria-current="page">', 1), content, count=1, flags=re.S)


def write_page(path_parts, content):
    if str(path_parts[-1]).endswith(".html"):
        content = mark_current_nav(path_parts, email_off(content))
    d = ROOT.joinpath(*path_parts[:-1])
    d.mkdir(parents=True, exist_ok=True)
    (d / path_parts[-1]).write_text(content, encoding="utf-8")


def breadcrumb_schema(crumbs):
    items = []
    for i, (name, url) in enumerate(crumbs, 1):
        items.append({
            "@type": "ListItem", "position": i, "name": name,
            "item": SITE + url if url != "/" else SITE + "/"
        })
    return {"@type": "BreadcrumbList", "itemListElement": items}


def service_page(slug, name, title, desc, h1, intro, problems, interventions, clients, process, zone_slugs, related_svc, faq, show_urgence=False, gallery_cat=None, expertise_html=""):
    """Pages Prestations — layout densifié (6 blocs), fusion problèmes/interventions, FAQ <details>."""
    url = f"/{slug}/"
    crumbs = [("Accueil", "/"), ("Prestations", "/prestations/"), (name, url)]
    related = "".join(f'<a class="zone-pill" href="/{s}/">{n}</a>' for s, n, _ in SERVICES if s in related_svc)
    urgence_html = urgence_band() if show_urgence else ""
    carousel_imgs = carousel_images_for_service(slug, gallery_cat=gallery_cat, limit=8)

    if slug == "depannage-sav":
        hero = page_hero(
            "Prestation", h1, intro,
            icon_html=service_icon(slug, "hero"),
            primary_href=f"tel:{PHONE}", primary_label=PHONE_DISP, primary_class="btn-urgence track-phone",
            secondary_href="/contact/", secondary_label="Demander un devis", secondary_class="btn-brand btn-brand--on-dark track-devis",
            image=hero_image_for(slug),
            image_alt=h1,
        )
    else:
        hero = page_hero("Prestation", h1, intro, icon_html=service_icon(slug, "hero"), image=hero_image_for(slug), image_alt=h1)

    tone = 0
    sections = []

    # 1. Problématiques + Types d'interventions (2 col + Z-pattern)
    sections.append(problems_interventions_section(tone, problems, interventions))
    tone += 1

    # 2. Équipements et cadre suisse (optionnel)
    if expertise_html:
        sections.append(svc_section(tone, "expertise", "Équipements et cadre suisse", expertise_html))
        tone += 1

    # 3. Pour quels bâtiments (+ déroulement)
    buildings_inner = f"""{clients}
<h3>Déroulement d'une intervention</h3>
{process}"""
    sections.append(svc_section(tone, "clients", "Pour quels bâtiments", buildings_inner))
    tone += 1

    # 4. Réalisations
    if carousel_imgs:
        gallery_inner = f"""{magnetic_carousel_html(carousel_imgs, name)}
<p class="svc-section__link"><a href="/realisations/" class="text-link">Toutes les réalisations</a></p>"""
        sections.append(svc_section(
            tone, "realisations", f"Réalisations — {name}", gallery_inner,
            lead=f"Survolez ou touchez une photo pour l'agrandir. Aperçu d'interventions réalisées par {COMPANY_NAME}.",
            narrow=False,
            heading_id="real-title",
        ).replace('class="content-section svc-section', 'class="content-section magnetic-section svc-section', 1))
        tone += 1

    # 5. Zones (compact) + prestations connexes — pastilles retirées, SEO via liens + JSON-LD
    zones_inner = f"""{service_zones_compact(zone_slugs)}
<div class="svc-related">
  <h3 class="svc-related__title">Prestations connexes</h3>
  <div class="zone-links">{related}</div>
</div>"""
    sections.append(svc_section(
        tone, "zones", "Zones desservies", zones_inner,
        narrow=True,
    ))
    tone += 1

    # 6. FAQ — même structure de tête que les autres sections
    faq_alt = " svc-section--alt" if tone % 2 else ""
    sections.append(f"""<section class="faq content-section svc-section{faq_alt}" id="faq" aria-labelledby="faq-title">
  <div class="container svc-section__inner">
    <div class="svc-section__head">
      <h2 class="section-title" id="faq-title">Questions fréquentes</h2>
    </div>
    <div class="faq-prose">{faq_html(faq)}</div>
  </div>
</section>""")

    body = f"""
{hero}
{urgence_html}
{"".join(sections)}
{trust_strip()}
{cta_band()}"""
    service_schema = {
        "@type": "Service",
        "name": name,
        "serviceType": name,
        "provider": {"@id": f"{SITE}/#organization"},
        "areaServed": service_area_served_schema(zone_slugs),
        "description": desc,
        "url": SITE + url,
    }
    graph = base_graph(title, desc, SITE + url, crumbs, faq, service_schema)
    write_page([slug, "index.html"], page_shell(title, desc, SITE + url, graph, body, crumbs))


def zone_action_paths(place):
    """3 rangées d'action (pas de cards) — pages zone."""
    paths = [
        (
            "Climatisation",
            "Split, multi-split, PAC air-air.",
            "/climatisation/",
            "Voir",
            "",
        ),
        (
            "Chauffage",
            "Chaudière ou pompe à chaleur : pose, entretien, panne.",
            "/chauffage/",
            "Voir",
            "",
        ),
        (
            "Dépannage",
            "Panne en cours.",
            f"tel:{PHONE}",
            "Appeler",
            "zone-action--urgent",
        ),
    ]
    rows = []
    for title, lead, href, cta, mod in paths:
        track = "track-phone" if href.startswith("tel:") else "track-devis"
        mod_cls = f" {mod}" if mod else ""
        rows.append(
            f'<a class="zone-action{mod_cls} {track}" href="{href}">'
            f'<span class="zone-action__body">'
            f'<span class="zone-action__title">{title}</span>'
            f'<span class="zone-action__lead">{lead}</span>'
            f"</span>"
            f'<span class="zone-action__cta">{cta} <span aria-hidden="true">→</span></span>'
            f"</a>"
        )
    return f"""<section class="zone-actions" aria-labelledby="zone-actions-title">
  <div class="container">
    <h2 class="zone-actions__title" id="zone-actions-title">Votre besoin {place}</h2>
    <div class="zone-actions__list">{"".join(rows)}</div>
  </div>
</section>"""


def zone_regional_project_block(project):
    """Bloc « Chantier réalisé dans la région » — aucun HTML si la donnée est absente."""
    if not project:
        return ""
    fn = project.get("image")
    alt = project.get("alt", "")
    caption = project.get("caption", "")
    if not fn:
        return ""
    w, h = project.get("width", 1280), project.get("height", 720)
    img = responsive_img(f"/assets/realisations/{fn}", alt, w, h, sizes=GALLERY_SIZES)
    return f"""<section class="content-section zone-regional-project" aria-labelledby="zone-project-title">
  <div class="container">
    <h2 class="section-title" id="zone-project-title">Chantier réalisé dans la région</h2>
    <figure class="zone-regional-project__figure">{img}<figcaption>{caption}</figcaption></figure>
  </div>
</section>"""


# Pas de chantier local vérifié pour les pages villes (données vides = zéro HTML).
ZONE_REGIONAL_PROJECTS = {z: None for z, _, _ in ZONES}


def zone_proof_quote():
    """Pull-quote d'un avis Google réel — pas de bandeau compteur."""
    if not GOOGLE_REVIEWS:
        return ""
    # Préférer un avis qui mentionne le chantier / dépannage si possible
    review = next((r for r in GOOGLE_REVIEWS if "panne" in r["body"].lower() or "chauffage" in r["body"].lower()), GOOGLE_REVIEWS[0])
    return f"""<figure class="zone-quote">
  {_stars_svg(review["rating"])}
  <blockquote cite="{GOOGLE_BUSINESS_URL}">
    <p>« {review["body"]} »</p>
  </blockquote>
  <figcaption class="zone-quote__cap">
    <cite>{review["author"]}</cite>
    <span aria-hidden="true">·</span>
    <a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">{google_reviews_proof_label()}</a>
  </figcaption>
</figure>"""


def zone_page(slug, name, region, title, desc, h1, local_text, faq, svc_slugs, related_zones, hero_sub=None, local_heading=None):
    """Page zone mobile-first : hero, local+preuve, actions, FAQ+CTA."""
    url = f"/{slug}/"
    place = ZONE_PLACE.get(slug, f"à {name}")
    crumbs = [("Accueil", "/"), ("Zones d'intervention", "/zones-intervention/"), (name, url)]
    sub = hero_sub or f"Les règles sur l'énergie {place}. Appelez-nous au {PHONE_DISP}."
    hero = page_hero(
        "Zone d'intervention",
        h1,
        sub,
        primary_href=f"tel:{PHONE}",
        primary_label=f"Appeler · {PHONE_DISP}",
        primary_class="btn-urgence track-phone",
        secondary_href="/contact/#contact-form",
        secondary_label="Demander un devis",
        secondary_class="btn-brand btn-brand--on-dark track-devis",
        image=hero_image_for("zones"),
        image_alt=h1,
    )
    # FAQ ≤ 5, dédupliquée par question
    seen_q = set()
    faq_trim = []
    for q, a in faq:
        if q in seen_q:
            continue
        seen_q.add(q)
        faq_trim.append((q, a))
        if len(faq_trim) >= 5:
            break
    # Hors /romont/, le corps et le bandeau ne citent pas la ville du siège.
    show_seat = slug == "romont"
    seat_note = (
        f"Siège à <strong>{ADDRESS_FULL}</strong>. "
        if show_seat
        else ""
    )
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
<section class="content-section zone-local" aria-labelledby="local-title">
  <div class="container prose-block">
    <h2 class="section-title" id="local-title">{local_heading or f"Interventions dans {region}"}</h2>
    {local_text}
    {zone_proof_quote()}
    <p class="geo-local-note">{seat_note}{COMPANY_NAME} part de Romont et se déplace en Suisse romande, y compris {place}. <a href="tel:{PHONE}" class="track-phone">Appelez le {PHONE_DISP}</a> avec la commune et les travaux.</p>
  </div>
</section>
{zone_regional_project_block(ZONE_REGIONAL_PROJECTS.get(slug))}
{zone_action_paths(place)}
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head(f"FAQ {name}")}
    {faq_html(faq_trim)}
  </div>
</section>
{cta_band(f"Un chantier {place} ?", f"Appelez le {PHONE_DISP}. Dites la commune, le bâtiment et s'il s'agit d'une pose, d'un entretien ou d'une panne.", phone_first=True)}"""
    graph = base_graph(title, desc, SITE + url, crumbs, faq_trim)
    write_page([slug, "index.html"], page_shell(title, desc, SITE + url, graph, body, crumbs, show_seat=show_seat))


def svc_strip_card(slug, name, tag):
    return (
        f'<a class="svc-strip-card" data-svc="{slug}" href="/{slug}/">'
        f'{service_icon(slug, "card")}'
        f'<span class="svc-strip-card__title">{name}</span>'
        f'<span class="svc-strip-card__tag">{tag}</span>'
        f'<span class="svc-strip-card__arrow" aria-hidden="true">→</span></a>'
    )


def path_strip_html():
    """3 chemins clairs : Installation / Maintenance / Dépannage."""
    paths = [
        (
            "Installation",
            "Neuf ou rénovation.",
            "/contact/#contact-form",
            "Demander un devis",
            "path-card--install",
        ),
        (
            "Maintenance",
            "Entretien des installations déjà en place, sur rendez-vous.",
            "/contact/#contact-form",
            "Planifier un entretien",
            "path-card--maint",
        ),
        (
            "Dépannage",
            "Panne en cours.",
            f"tel:{PHONE}",
            f"Appeler · {PHONE_DISP}",
            "path-card--urgent",
        ),
    ]
    cards = []
    for title, lead, href, cta, mod in paths:
        track = "track-phone" if href.startswith("tel:") else "track-devis"
        cards.append(
            f'<a class="path-card {mod} {track}" href="{href}">'
            f'<span class="path-card__title">{title}</span>'
            f'<span class="path-card__lead">{lead}</span>'
            f'<span class="path-card__cta">{cta} →</span></a>'
        )
    return f"""<section class="path-strip" aria-label="Pose, entretien ou dépannage">
  <div class="container">
    <div class="path-strip__head">
      <h2 class="section-title">Installation, entretien, dépannage</h2>
      <p class="section-lead">Pose, entretien ou panne.</p>
    </div>
    <div class="path-grid">{"".join(cards)}</div>
    <p class="path-strip__more"><a href="/prestations/" class="text-link">Toutes les prestations</a></p>
  </div>
</section>"""


def smart_contact_form_html():
    """Formulaire court one-screen : nom + téléphone + besoin (requis) ; email / message / canton / urgence optionnels."""
    return f"""<form class="contact-form contact-form--short track-form" action="{FORM_ENDPOINT or '#'}" method="post" data-form-endpoint="{FORM_ENDPOINT}">
  <input type="hidden" name="_subject" value="{FORM_SUBJECT}">
  <input type="hidden" name="_template" value="table">
  <input type="hidden" name="_captcha" value="false">
  <input type="text" name="_honey" class="form-honey" tabindex="-1" autocomplete="off" aria-hidden="true">

  <div class="form-field">
    <label for="name">Nom <span class="form-required" aria-hidden="true">*</span></label>
    <input id="name" name="name" type="text" required autocomplete="name" placeholder="Votre nom">
  </div>
  <div class="form-field">
    <label for="phone">Téléphone <span class="form-required" aria-hidden="true">*</span></label>
    <input id="phone" name="phone" type="tel" required autocomplete="tel" placeholder="+41 79 …">
  </div>
  <div class="form-field">
    <label for="need">Besoin <span class="form-required" aria-hidden="true">*</span></label>
    <select id="need" name="need" required>
      <option value="" disabled selected>Choisir un besoin</option>
      <option value="Chauffage">Chauffage</option>
      <option value="Ventilation">Ventilation</option>
      <option value="Climatisation">Climatisation</option>
      <option value="Sanitaire">Sanitaire</option>
      <option value="Dépannage">Dépannage</option>
      <option value="Sprinkler / protection incendie (sous-traitance)">Sprinkler, sous-traitance</option>
    </select>
  </div>
  <div class="form-field">
    <label for="email">Email <span class="form-optional">(optionnel)</span></label>
    <input id="email" name="email" type="email" autocomplete="email" placeholder="vous@exemple.ch">
  </div>
  <div class="form-field">
    <label for="canton">Canton / Commune <span class="form-optional">(optionnel)</span></label>
    <input id="canton" name="canton" type="text" placeholder="Ex. Lausanne, Vaud">
  </div>
  <fieldset class="form-urgency">
    <legend class="form-urgency__legend">Urgence <span class="form-optional">(optionnel)</span></legend>
    <div class="form-choice-grid form-choice-grid--2" role="radiogroup" aria-label="Urgence">
      <label class="form-choice form-choice--urgent"><input type="radio" name="urgency" value="Urgent"><span>Oui, panne en cours</span></label>
      <label class="form-choice"><input type="radio" name="urgency" value="Non urgent"><span>Non, devis ou planification</span></label>
    </div>
    <div class="form-urgent-cta" data-urgent-cta hidden>
      <p>Pour une panne en cours, appelez-nous directement :</p>
      <a href="tel:{PHONE}" class="btn btn-urgence track-phone">Appeler · {PHONE_DISP}</a>
      <a href="{WA}" class="btn btn-secondary track-whatsapp" target="_blank" rel="noopener noreferrer">WhatsApp</a>
    </div>
  </fieldset>
  <div class="form-field">
    <label for="message">Message <span class="form-optional">(optionnel)</span></label>
    <textarea id="message" name="message" rows="4" placeholder="Précisez le bâtiment, la panne ou le projet…"></textarea>
  </div>
  <p class="form-required-note"><span class="form-required" aria-hidden="true">*</span> Champs obligatoires</p>
  <button type="submit" class="btn btn-brand track-form-submit">Envoyer la demande</button>
  <p class="form-feedback" role="status" aria-live="polite" hidden></p>
</form>"""


def build_home():
    cases_html = case_studies_grid(CASE_STUDIES, limit=4, heading="h3")
    faq = [
        ("Comment obtenir un devis ?", "Via le formulaire contact (quelques questions) ou par téléphone. Le devis est gratuit et sans engagement."),
        ("Intervenez-vous en dépannage ?", f"Oui, en {CVCS_PROSE} en Suisse romande. Appelez le {PHONE_DISP} pour une panne en cours. Horaires : {HOURS}."),
        ("Dans quelles zones intervenez-vous ?", f"Genève, Vaud, Lausanne, Nyon, Valais, Fribourg et alentours. Siège à <a href=\"/romont/\">{ADDRESS_LOCALITY}</a>."),
    ]
    body = f"""
<section class="hero hero--photo" aria-labelledby="hero-h1">
  <div class="hero-media">
    {responsive_img("/assets/heroes/home.png", "Centrale sprinkler installée par Sopjani-tech Sàrl, chantier en Suisse romande", 1672, 941, sizes=HERO_SIZES, loading="eager", fetchpriority="high")}
  </div>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="container hero-inner">
    <div class="hero-content">
      <p class="hero-eyebrow">Suisse romande</p>
      <h1 id="hero-h1">Chauffage, ventilation, climatisation et sanitaire en Suisse romande</h1>
      <p class="hero-sub">Chantiers neufs et rénovations. Chauffage, ventilation, climatisation, sanitaire, et pose de réseaux sprinkler.</p>
      <div class="hero-ctas">
        <a href="/contact/#contact-form" class="btn btn-brand btn-brand--on-dark track-devis">Demander un devis</a>
        <a href="tel:{PHONE}" class="btn btn-urgence track-phone">Dépannage urgent</a>
      </div>
      <ul class="hero-trust">
        <li>Devis gratuit</li>
        <li><a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">{google_reviews_proof_label()}</a></li>
        <li>Neuf et rénovation</li>
      </ul>
    </div>
  </div>
</section>
{mobile_quick_bar(sticky=True)}

{path_strip_html()}

<section class="home-cases" aria-labelledby="cases-title">
  <div class="container">
    <div class="home-realisations__head">
      <h2 class="section-title" id="cases-title">Cas chantiers</h2>
      <a href="/realisations/#cas-chantiers" class="text-link">Toutes les réalisations</a>
    </div>
    {cases_html}
  </div>
</section>

{google_reviews_section()}

<section class="about-split about-split--compact" aria-labelledby="about-title">
  <div class="container about-split-grid">
    <div class="about-copy">
      <span class="label label--brand">À propos</span>
      <h2 class="section-title" id="about-title">Pose, entretien et dépannage.</h2>
      <p>Chauffage, ventilation, climatisation, sanitaire, et réseaux sprinkler en sous-traitance. Devis gratuit, sans engagement.</p>
      <p>Siège à <a href="/romont/">{ADDRESS_FULL}</a>. Interventions en Suisse romande.</p>
      <p class="about-copy-links">
        <a href="/a-propos/" class="text-link">Présentation</a>
        <a href="/contact/#contact-form" class="text-link track-devis">Demander un devis</a>
      </p>
    </div>
    <div class="about-photo-duo">
      <figure class="about-photo">
        {responsive_img("/assets/equipe/equipe-soudure-logo-dos.jpg", "Technicien Sopjani-tech Sàrl en intervention", 900, 900, sizes=TEAM_SIZES)}
      </figure>
      <figure class="about-photo">
        {responsive_img("/assets/equipe/equipe-formation-logo-dos.jpg", "Collaborateur Sopjani-tech Sàrl en formation", 775, 1024, sizes=TEAM_SIZES)}
      </figure>
    </div>
  </div>
</section>

<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
{cta_band()}"""
    home_title = PAGE_TITLES["home"]
    home_desc = META_DESCRIPTIONS["home"]
    home_crumbs = [("Accueil", "/")]
    graph = base_graph(home_title, home_desc, SITE + "/", home_crumbs, faq=faq)
    write_page(["index.html"], page_shell(home_title, home_desc, SITE + "/", graph, body))



def build_prestations():
    faq = [
        ("Quelles prestations CVCS proposez-vous ?", f"{CVCS_GROUP}, ainsi que dépannage SAV et sprinkler en sous-traitance."),
        ("Comment choisir la bonne prestation ?", "Dites le bâtiment et les travaux, ou la panne. On vous dit ce qu'on fait. Les pages détaillent le chauffage, la ventilation, la clim, le sanitaire, le dépannage et le sprinkler."),
        ("Intervenez-vous en Suisse romande ?", f"Oui, principalement à Genève, Vaud, Lausanne, Nyon, Valais et Fribourg. Siège à {ADDRESS_LOCALITY}."),
    ]
    # Alternance white ↔ muted : CVCS (blanc) → SAV/sprinkler (.alt) → FAQ (blanc) → normes → CTA
    cvcs_slugs = {"chauffage", "ventilation", "climatisation", "sanitaire"}
    cvcs_cards = "".join(
        hub_card(s, n, d, cta="Voir la prestation →") for s, n, d in SERVICES if s in cvcs_slugs
    )
    other_cards = "".join(
        hub_card(s, n, d, cta="Voir la prestation →") for s, n, d in SERVICES if s not in cvcs_slugs
    )
    hero = page_hero(
        "Prestations",
        f"Nos prestations en {CVCS_PROSE}",
        "Chauffage, ventilation, climatisation, sanitaire, dépannage, et pose de réseaux sprinkler. Neuf et rénovation.",
        image=hero_image_for("prestations"),
    )
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
{svc_reassure_band()}
<section class="content-section" aria-labelledby="presta-cvcs-title">
  <div class="container">
    <h2 class="section-title" id="presta-cvcs-title">{CVCS_GROUP}</h2>
    <div class="hub-grid hub-grid--2 hub-grid--stack">{cvcs_cards}</div>
  </div>
</section>
<section class="content-section alt" aria-labelledby="presta-autres-title">
  <div class="container">
    <h2 class="section-title" id="presta-autres-title">Dépannage SAV et sprinkler</h2>
    <div class="hub-grid hub-grid--2 hub-grid--stack">{other_cards}</div>
  </div>
</section>
<section class="faq content-section" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
{cta_band()}"""
    crumbs = [("Accueil", "/"), ("Prestations", "/prestations/")]
    presta_title = PAGE_TITLES["prestations"]
    presta_desc = META_DESCRIPTIONS["prestations"]
    graph = base_graph(presta_title, presta_desc, SITE + "/prestations/", crumbs, faq)
    write_page(["prestations", "index.html"], page_shell(presta_title, presta_desc, SITE + "/prestations/", graph, body, crumbs))


def build_zones_hub():
    faq = [
        ("Dans quelles zones intervenez-vous ?", "Genève, Vaud, Lausanne, Nyon, Valais, Fribourg, Neuchâtel. Pour une autre commune de Suisse romande, appelez."),
        ("Comment savoir si vous intervenez chez moi ?", f"Appelez avec la commune. On part de {ADDRESS_LOCALITY}."),
        ("Avez-vous une agence dans chaque canton ?", f"Non. On part du <a href=\"/romont/\">siège à {ADDRESS_LOCALITY}</a>."),
    ]
    def _zone_hub_blurb(z, r):
        place = ZONE_PLACE.get(z, f"à {r}")
        return f"Les règles sur l'énergie {place}. Appelez-nous au {PHONE_DISP}."

    cards = "".join(
        f'<a class="hub-card" href="/{z}/"><h3>{n}</h3><p>{_zone_hub_blurb(z, r)}</p>'
        f'<span class="link-arrow">Voir la zone →</span></a>'
        for z, n, r in ZONES
    )
    hero = page_hero(
        "Géographie",
        "Nos zones d'intervention en Suisse romande",
        f"Choisissez un canton, ou appelez le {PHONE_DISP} avec votre commune.",
        primary_href=f"tel:{PHONE}",
        primary_label=f"Appeler · {PHONE_DISP}",
        primary_class="btn-urgence track-phone",
        secondary_href="/contact/#contact-form",
        secondary_label="Demander un devis",
        secondary_class="btn-brand btn-brand--on-dark track-devis",
        image=hero_image_for("zones-intervention"),
    )
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
<section class="content-section zone-hub">
  <div class="container">
    <p class="section-lead zone-hub__lead">Siège à {ADDRESS_LOCALITY}. Pas d'agence dans les autres cantons.</p>
    <div class="hub-grid">{cards}</div>
  </div>
</section>
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
{cta_band("Votre commune n'est pas listée ?", f"Appelez le {PHONE_DISP}. On dit si on se déplace.", phone_first=True)}"""
    crumbs = [("Accueil", "/"), ("Zones d'intervention", "/zones-intervention/")]
    zones_title = PAGE_TITLES["zones-intervention"]
    zones_desc = META_DESCRIPTIONS["zones-intervention"]
    graph = base_graph(zones_title, zones_desc, SITE + "/zones-intervention/", crumbs, faq)
    write_page(["zones-intervention", "index.html"], page_shell(zones_title, zones_desc, SITE + "/zones-intervention/", graph, body, crumbs))


def build_about():
    faq = [
        (f"Où est située {COMPANY_NAME} ?", f"Notre siège est à <a href=\"/romont/\">{ADDRESS_FULL}</a>. Nous intervenons en Suisse romande pour le {CVCS_PROSE} et le dépannage CVCS."),
        ("Quels services propose l'entreprise ?", f"{CVCS_GROUP}, ainsi que dépannage SAV et sprinkler en sous-traitance."),
        (f"Comment contacter {COMPANY_NAME} ?", f"Par téléphone au {PHONE_DISP}, par email ({EMAIL}) ou via WhatsApp. Horaires : {HOURS}."),
    ]
    hero = page_hero(
        "Entreprise",
        f"À propos de {COMPANY_NAME}",
        f"Chauffage, ventilation, climatisation, sanitaire et pose de réseaux sprinkler. Siège à Romont. Chantiers neufs et rénovations en Suisse romande.",
        image=hero_image_for("a-propos"),
        subject_right=True,
    )
    zone_pills = "".join(f'<a class="zone-pill" href="/{z}/">{n}</a>' for z, n, _ in ZONES)
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
<section class="about-intro content-section" aria-labelledby="about-who">
  <div class="container">
    <div class="about-intro-grid">
      <div class="about-intro-copy">
        <span class="label">Entreprise</span>
        <div class="rule"></div>
        <h2 class="section-title" id="about-who">Qui sommes-nous</h2>
        <p class="about-lead">On pose, on entretient et on dépanne le chauffage, la ventilation, la climatisation et le sanitaire. On pose aussi des réseaux sprinkler, en sous-traitance, d'après les plans du mandant.</p>
        <p>Siège à <a href="/romont/"><strong>{ADDRESS_FULL}</strong></a>. Pas d'agence ailleurs : on se déplace depuis Romont, pour du neuf et de la rénovation.</p>
        <div class="about-zones">
          <p class="about-zones-label">Zones prioritaires</p>
          <div class="zone-links">{zone_pills}</div>
        </div>
      </div>
      <aside class="about-contact-rail" aria-label="Coordonnées">
        <p class="about-contact-rail__title">Coordonnées</p>
        <a href="tel:{PHONE}" class="about-contact-row track-phone">
          <span class="about-contact-row__k">Téléphone</span>
          <span class="about-contact-row__v">{PHONE_DISP}</span>
        </a>
        <a href="mailto:{EMAIL}" class="about-contact-row track-email">
          <span class="about-contact-row__k">Email</span>
          <span class="about-contact-row__v">{EMAIL}</span>
        </a>
        <a href="{MAP_URL}" class="about-contact-row" target="_blank" rel="noopener noreferrer">
          <span class="about-contact-row__k">Adresse</span>
          <span class="about-contact-row__v">{ADDRESS_FULL}</span>
        </a>
        <div class="about-contact-row about-contact-row--static">
          <span class="about-contact-row__k">Horaires</span>
          <span class="about-contact-row__v">{HOURS}</span>
        </div>
        <a href="/contact/" class="btn btn-brand btn-block track-devis" style="margin-top:8px;">Demander un devis</a>
      </aside>
    </div>
  </div>
</section>
<section class="about-method content-section alt" aria-labelledby="method-title">
  <div class="container">
    <span class="label">Méthode</span>
    <div class="rule"></div>
    <h2 class="section-title" id="method-title">Sur un chantier</h2>
    <p class="section-lead">Appel, visite si besoin, devis, pose.</p>
    <ul class="check-list about-check">
      <li>On regarde le bâtiment et ce qui est déjà en place avant de chiffrer.</li>
      <li>Devis écrit avant les travaux. Si la panne ne peut pas attendre, on le dit au téléphone.</li>
      <li>Pose, mise en service. L'entretien se décide après, s'il est utile.</li>
    </ul>
  </div>
</section>
<section class="about-engagements content-section" aria-labelledby="engagements-title">
  <div class="container about-engagements-inner">
    <header class="about-engagements-head">
      <span class="label">Engagements</span>
      <div class="rule"></div>
      <h2 class="section-title" id="engagements-title">Ce que vous pouvez attendre</h2>
    </header>
    <p class="section-lead about-engagements-lead">Devis gratuit. Société inscrite au registre du commerce.</p>
    <ul class="check-list about-check">
      <li>Devis gratuit, sans engagement.</li>
      <li>Le prix et les travaux sont dits avant l'intervention, sauf urgence.</li>
      <li>Sàrl, UID {COMPANY_UID}, vérifiable sur <a href="https://www.zefix.ch" target="_blank" rel="noopener noreferrer">Zefix</a>.</li>
    </ul>
    <p class="about-google"><a href="{GOOGLE_BUSINESS_URL}" class="text-link track-google" target="_blank" rel="noopener noreferrer">Fiche Google et avis</a></p>
  </div>
</section>
<section class="content-section" aria-labelledby="equipe-title">
  <div class="container">
    <span class="label">Équipe</span>
    <div class="rule"></div>
    <h2 class="section-title" id="equipe-title">Sur le terrain et en formation</h2>
    <p class="section-lead">Deux photos : une soudure sur chantier, une formation. Tenue Sopjani-tech Sàrl.</p>
    <div class="equipe-grid">
      <figure class="gallery-card">
        {responsive_img("/assets/equipe/equipe-soudure-logo-dos.jpg", "Technicien Sopjani-tech Sàrl en soudure, logo sur la tenue", 900, 900, sizes=TEAM_SIZES)}
        <figcaption>Soudure, tenue Sopjani-tech</figcaption>
      </figure>
      <figure class="gallery-card">
        {responsive_img("/assets/equipe/equipe-formation-logo-dos.jpg", "Collaborateur Sopjani-tech Sàrl en formation sécurité", 775, 1024, sizes=TEAM_SIZES)}
        <figcaption>En formation</figcaption>
      </figure>
    </div>
  </div>
</section>
{google_reviews_section(heading_id="about-avis-title")}
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
{trust_strip()}
{cta_band()}"""
    crumbs = [("Accueil", "/"), ("À propos", "/a-propos/")]
    about_title = PAGE_TITLES["a-propos"]
    about_desc = META_DESCRIPTIONS["a-propos"]
    graph = base_graph(
        about_title,
        about_desc,
        SITE + "/a-propos/",
        crumbs,
        faq,
        extra={"@type": "AboutPage", "name": "À propos", "url": SITE + "/a-propos/"},
    )
    write_page(["a-propos", "index.html"], page_shell(about_title, about_desc, SITE + "/a-propos/", graph, body, crumbs))


def build_contact():
    faq = [
        ("Comment nous joindre ?", f"Par téléphone ({PHONE_DISP}), email ({EMAIL}) ou WhatsApp."),
        ("Quelles informations fournir pour un devis ?", "Indiquez votre nom, un téléphone et le type de besoin (chauffage, ventilation, clim, sanitaire ou dépannage). Canton, email et message sont optionnels."),
        ("Horaires de contact", HOURS + ". Pour un dépannage, contactez-nous par téléphone ou WhatsApp."),
        ("Qui appeler en cas de panne CVCS ?", f"Appelez le {PHONE_DISP} ou contactez-nous via WhatsApp en décrivant la panne et votre adresse."),
        ("Proposez-vous un devis gratuit ?", "Oui. Le devis est gratuit et sans engagement. Décrivez le bâtiment, la commune et les travaux."),
    ]
    body = f"""
{urgence_band()}
{page_hero(
        "Contact",
        f"Contactez {COMPANY_NAME}",
        "Pose, entretien ou panne. Dites la commune, le bâtiment et ce qui ne va pas.",
        image=hero_image_for("contact"),
        subject_right=True,
    )}
{mobile_quick_bar(sticky=True)}
<section class="contact content-section" aria-labelledby="contact-form-title">
  <div class="container contact-page">
    <div class="contact-inner">
      <div class="contact-form-section" id="contact-form">
        <h2 class="contact-block-title" id="contact-form-title">Formulaire de demande</h2>
        <p class="contact-block-lead">Nom, téléphone, type de travaux. Une panne : appelez, c'est plus court.</p>
        {smart_contact_form_html()}
      </div>
      <div class="contact-details-section">
        <h2 class="contact-block-title">Coordonnées</h2>
        <div class="contact-methods">
          <a href="tel:{PHONE}" class="contact-method track-phone">
            <div><div class="cm-label">Téléphone</div><div class="cm-value">{PHONE_DISP}</div></div>
          </a>
          <a href="mailto:{EMAIL}" class="contact-method track-email">
            <div><div class="cm-label">Email</div><div class="cm-value">{EMAIL}</div></div>
          </a>
          <a href="{WA}" class="contact-method track-whatsapp" target="_blank" rel="noopener noreferrer">
            <div><div class="cm-label">WhatsApp</div><div class="cm-value">Envoyer un message</div></div>
          </a>
          <a href="{MAP_URL}" class="contact-method" target="_blank" rel="noopener noreferrer">
            <div><div class="cm-label">Adresse</div><div class="cm-value">{ADDRESS_FULL}</div></div>
          </a>
          <div class="contact-method contact-method--static">
            <div><div class="cm-label">Horaires</div><div class="cm-value">{HOURS}</div></div>
          </div>
          <a href="{GOOGLE_BUSINESS_URL}" class="contact-method contact-google-link track-google" target="_blank" rel="noopener noreferrer">
            <div><div class="cm-label">Google</div><div class="cm-value">Voir nos avis sur Google</div></div>
          </a>
        </div>
        <p class="contact-zone-note">Suisse romande. La commune se confirme par téléphone.</p>
      </div>
    </div>
  </div>
  <div class="contact-map-wrap">
    <iframe
      src="{MAP_EMBED}"
      title="Localisation de Sopjani-tech Sàrl, {ADDRESS_FULL}"
      width="1200"
      height="400"
      style="border:0;"
      allowfullscreen=""
      loading="lazy"
      referrerpolicy="no-referrer-when-downgrade"></iframe>
  </div>
</section>
{google_reviews_section(heading_id="contact-avis-title")}
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
{trust_strip()}
{cta_band()}"""
    crumbs = [("Accueil", "/"), ("Contact", "/contact/")]
    contact_title = PAGE_TITLES["contact"]
    contact_desc = META_DESCRIPTIONS["contact"]
    graph = base_graph(
        contact_title,
        contact_desc,
        SITE + "/contact/",
        crumbs,
        faq=faq,
        extra={"@type": "ContactPage", "name": "Contact", "url": SITE + "/contact/"},
    )
    write_page(["contact", "index.html"], page_shell(contact_title, contact_desc, SITE + "/contact/", graph, body))


def build_merci():
    """Page de confirmation formulaire — noindex, hors sitemap, sans JSON-LD, non liée en nav."""
    title = PAGE_TITLES["merci"]
    desc = META_DESCRIPTIONS["merci"]
    body = f"""
<section class="page-hero hero" aria-labelledby="page-h1">
  <div class="container">
    <p class="hero-eyebrow">Confirmation</p>
    <h1 id="page-h1">Merci, votre demande a bien été envoyée</h1>
    <p class="hero-sub">On vous rappelle pour la commune, le bâtiment et les travaux. Panne en cours : appelez.</p>
    <div class="hero-ctas">
      <a href="tel:{PHONE}" class="btn btn-urgence track-phone">Appeler · {PHONE_DISP}</a>
      <a href="/" class="btn btn-secondary">Retour à l'accueil</a>
    </div>
  </div>
</section>
<section class="content-section" aria-labelledby="merci-coords-title">
  <div class="container prose-block">
    <h2 class="section-title" id="merci-coords-title">Coordonnées</h2>
    <p>{COMPANY_NAME}<br>
      <a href="{MAP_URL}" target="_blank" rel="noopener noreferrer">{ADDRESS_FULL}</a><br>
      Téléphone : <a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a><br>
      Email : <a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a><br>
      Horaires : {HOURS}</p>
  </div>
</section>
"""
    write_page(
        ["merci", "index.html"],
        page_shell(
            title,
            desc,
            SITE + "/merci/",
            None,
            body,
            robots="noindex, follow",
        ),
    )


def _card_icon(kind):
    """Petite icône technique SVG (stroke) pour cartes prestations."""
    paths = {
        "boiler": '<path d="M8 2v3M16 2v3M6 8h12v12a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V8z"/><path d="M10 12h4M10 16h4"/>',
        "radiator": '<path d="M5 8h14v10H5z"/><path d="M8 8v10M12 8v10M16 8v10M5 11h14"/>',
        "water": '<path d="M12 3c0 0-6 7-6 11a6 6 0 0 0 12 0c0-4-6-11-6-11z"/>',
        "noise": '<path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="M15.5 8.5a4 4 0 0 1 0 7"/><path d="M18 6a7 7 0 0 1 0 12"/>',
        "gauge": '<circle cx="12" cy="12" r="8"/><path d="M12 12 16 8M12 8v1"/>',
        "pac": '<path d="M4 10h16v8H4z"/><path d="M8 10V7a4 4 0 0 1 8 0v3M8 18v2M16 18v2"/>',
        "study": '<path d="M4 19V5a1 1 0 0 1 1-1h10l5 5v10a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><path d="M14 4v5h5"/>',
        "install": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z"/>',
        "maintain": '<path d="M12 2v4M12 18v4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M2 12h4M18 12h4M4.9 19.1l2.8-2.8M16.3 7.7l2.8-2.8"/><circle cx="12" cy="12" r="3"/>',
        "balance": '<path d="M12 3v18M5 8h14M8 8l-3 8h6M16 8l-3 8h6"/>',
        "repair": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z"/>',
        "fan": '<path d="M12 12m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0"/><path d="M12 4c2 2 2 5 0 6M12 20c-2-2-2-5 0-6M4 12c2-2 5-2 6 0M20 12c-2 2-5 2-6 0"/>',
        "duct": '<path d="M3 8h18v4H3zM3 14h10v4H3zM15 14h6v4h-6z"/>',
        "filter": '<path d="M4 5h16l-5 7v6l-6 2v-8L4 5z"/>',
        "humidity": '<path d="M12 3c0 0-5 6-5 10a5 5 0 0 0 10 0c0-4-5-10-5-10z"/><path d="M9 14h6"/>',
        "snow": '<path d="M12 2v20M4.9 6.5l14.2 11M4.9 17.5l14.2-11"/>',
        "leak": '<path d="M7 3v8a5 5 0 0 0 10 0V3"/><path d="M12 16v5M9 19h6"/>',
        "flush": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>',
        "pipe": '<path d="M4 10h16v4H4zM8 6v4M16 14v4"/>',
        "fire": '<path d="M12 22c4-2 6-5 6-9 0-4-3-6-3-6s1 3-1 5c0 0-1-4-5-7 0 0-1 5-3 7-2 2-2 5 0 7 1 1 3 2 6 3z"/>',
        "valve": '<path d="M12 3v6M8 9h8l2 12H6L8 9z"/><circle cx="12" cy="6" r="2"/>',
        "coord": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
        "alert": '<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
    }
    d = paths.get(kind, paths["boiler"])
    return f'<span class="svc-card__icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{d}</svg></span>'


def svc_reassure_band():
    """Bandeau sous le hero — avis Google factuels uniquement (pas de stats inventées)."""
    _, n = google_reviews_stats()
    if not n:
        return ""
    label = google_reviews_proof_label()
    return f"""<section class="svc-reassure" aria-label="Avis Google">
  <div class="container svc-reassure__grid svc-reassure__grid--single">
    <a class="svc-reassure__item svc-reassure__google track-google" href="{GOOGLE_BUSINESS_URL}" target="_blank" rel="noopener noreferrer">
      <strong>{label}</strong>
      <span>Voir la fiche Google</span>
    </a>
  </div>
</section>"""


RELATED_SERVICE_BLURBS = {
    "chauffage": "Chaudières, pompes à chaleur, radiateurs",
    "ventilation": "Gaines et monoblocs",
    "climatisation": "Split et PAC air-air",
    "sanitaire": "Conduites, fuites, chauffe-eau",
    "depannage-sav": "Panne en cours",
    "sprinkler-protection-incendie": "Pose selon les plans du mandant",
}

DEFAULT_PROCESS_STEPS = [
    "Appel ou formulaire : commune, bâtiment, ce qui est en place.",
    "Visite, si on ne peut pas chiffrer sur plan ou sur photo.",
    "Devis.",
    "Pose.",
    "Mise en service. L'entretien se décide après.",
]

DEFAULT_BUILDINGS_NOTE = (
    "Maisons, immeubles et bâtiments d'activité, en neuf ou en rénovation. "
    "On confirme au téléphone si on se déplace."
)


def _premium_cards(items, service_class=False):
    cls = "svc-card svc-card--service" if service_class else "svc-card"
    return "".join(
        f'<article class="{cls}"><h3 class="svc-card__title">{_card_icon(ic)}{t}</h3>'
        f'<p class="svc-card__text">{tx}</p></article>'
        for ic, t, tx in items
    )


def _premium_timeline(steps):
    return "".join(
        f'<li class="svc-timeline__item"><span class="svc-timeline__num" aria-hidden="true">{i:02d}</span>'
        f'<span class="svc-timeline__text">{s}</span></li>'
        for i, s in enumerate(steps, 1)
    )


def _premium_gallery_block(slug, gallery_cat):
    gallery_imgs = carousel_images_for_service(slug, gallery_cat=gallery_cat, limit=6)
    if not gallery_imgs:
        return (
            '<p class="section-lead">Pas de photo pour cette prestation. '
            'Celles qu\'on a sont sur <a href="/realisations/" class="text-link">les réalisations</a>.</p>'
        ), gallery_imgs
    featured, rest = gallery_imgs[0], gallery_imgs[1:5]
    fn, w, h, alt, cap = featured
    featured_html = f"""<figure class="svc-gallery__featured">
  {responsive_img(f"/assets/realisations/{fn}", alt, w, h, sizes=GALLERY_SIZES)}
  <figcaption>{cap}</figcaption>
</figure>"""
    rest_html = "".join(
        f'<figure class="svc-gallery__item">{responsive_img(f"/assets/realisations/{fn}", alt, w, h, sizes=GALLERY_SIZES)}'
        f'<figcaption>{cap}</figcaption></figure>'
        for fn, w, h, alt, cap in rest
    )
    block = f"""<div class="svc-gallery">{featured_html}<div class="svc-gallery__grid">{rest_html}</div></div>
<p class="svc-section__link"><a href="/realisations/" class="text-link">Toutes les réalisations</a></p>"""
    return block, gallery_imgs


def _premium_equip_visual(gallery_imgs):
    if gallery_imgs:
        fn, w, h, alt, cap = gallery_imgs[min(1, len(gallery_imgs) - 1)]
        return f"""<figure class="svc-equip__visual">
  {responsive_img(f"/assets/realisations/{fn}", alt, w, h, sizes=GALLERY_SIZES)}
</figure>"""
    return """<aside class="svc-equip__panel" aria-label="Cadre suisse">
  <p class="svc-equip__panel-label">Cadre suisse</p>
  <ul class="svc-equip__panel-list"><li>SIA</li><li>suva</li><li>AEAI</li></ul>
  <p class="svc-equip__panel-note">Professionnels qualifiés</p>
</aside>"""


def write_premium_service_page(cfg):
    """Page prestation — composition premium post-hero (même structure pour tous les services)."""
    slug = cfg["slug"]
    name = cfg["name"]
    title = PAGE_TITLES[slug]
    desc = META_DESCRIPTIONS[slug]
    url = f"/{slug}/"
    crumbs = [("Accueil", "/"), ("Prestations", "/prestations/"), (name, url)]
    zone_slugs = cfg["zone_slugs"]
    related_svc = cfg["related_svc"]
    faq = cfg["faq"]
    process_steps = cfg.get("process_steps", DEFAULT_PROCESS_STEPS)
    buildings_note = cfg.get("buildings_note", DEFAULT_BUILDINGS_NOTE)
    audience_html = cfg.get("audience_html")
    if audience_html:
        audience_block = f'<div class="svc-premium__audience prose-block">{audience_html}</div>'
    else:
        audience_block = f'<p class="svc-premium__note">{buildings_note}</p>'
    zones_prose = cfg.get("zones_prose", "")
    gallery_cat = cfg.get("gallery_cat")
    show_urgence = cfg.get("show_urgence", False)
    reg_items = cfg.get("regulatory", [])
    show_gallery = cfg.get("show_gallery", True)

    if slug == "depannage-sav" or cfg.get("show_urgence"):
        hero = page_hero(
            "Prestation",
            cfg["h1"],
            cfg["intro"],
            icon_html=service_icon(slug, "hero"),
            primary_href=f"tel:{PHONE}",
            primary_label=f"Appeler · {PHONE_DISP}",
            primary_class="btn-urgence track-phone",
            secondary_href="/contact/#contact-form",
            secondary_label="Demander un devis",
            secondary_class="btn-brand btn-brand--on-dark track-devis",
            image=hero_image_for(slug),
            image_alt=hero_alt_for(slug) or cfg["h1"],
        )
    else:
        hero = page_hero(
            "Prestation",
            cfg["h1"],
            cfg["intro"],
            icon_html=service_icon(slug, "hero"),
            image=hero_image_for(slug),
            image_alt=hero_alt_for(slug) or cfg["h1"],
        )

    problem_cards = _premium_cards(cfg["problems"])
    service_cards = _premium_cards(cfg["services"], service_class=True)
    timeline = _premium_timeline(process_steps)

    # Alternance white ↔ muted (svc-premium / svc-premium--alt) sur les bandes content.
    # tone pair = blanc (var(--c-bg2)), impair = muted (#f1f5f9).
    tone = 0

    def _next_svc_alt():
        nonlocal tone
        alt = " svc-premium--alt" if tone % 2 else ""
        tone += 1
        return alt

    problems_alt = _next_svc_alt()
    services_alt = _next_svc_alt()
    process_alt = _next_svc_alt()

    if show_gallery:
        gallery_alt = _next_svc_alt()
        gallery_block, gallery_imgs = _premium_gallery_block(slug, gallery_cat)
        gallery_section = f"""
<section class="content-section svc-premium{gallery_alt} magnetic-section" id="realisations" aria-labelledby="real-title">
  <div class="container">
    <div class="svc-premium__head">
      <h2 class="section-title" id="real-title">{cfg["gallery_title"]}</h2>
      <p class="section-lead">{cfg["gallery_lead"]}</p>
    </div>
    {gallery_block}
  </div>
</section>"""
    else:
        # Pas de galerie : ne pas emprunter d'images d'autres prestations
        gallery_imgs = []
        gallery_section = ""

    expertise_alt = _next_svc_alt()

    equip_list = "".join(f"<li>{x}</li>" for x in cfg["equip"])
    equip_visual = _premium_equip_visual(gallery_imgs)

    if reg_items:
        reg_alt = _next_svc_alt()
        accordion_inner = "".join(
            f"""<details class="details-item" name="{slug}-reg">
  <summary class="details-summary"><span class="faq-q-text">{t}</span><span class="faq-icon" aria-hidden="true"></span></summary>
  <div class="details-panel"><p>{tx}</p></div>
</details>"""
            for t, tx in reg_items
        )
        accordion = f'<div class="details-accordion"><div class="details-accordion__list">{accordion_inner}</div></div>'
        reg_section = f"""
<section class="content-section svc-premium{reg_alt}" id="reglementaire" aria-labelledby="reg-title">
  <div class="container svc-premium__narrow">
    <div class="svc-premium__head">
      <h2 class="section-title" id="reg-title">{cfg["reg_title"]}</h2>
      <p class="section-lead">{cfg["reg_lead"]}</p>
    </div>
    {accordion}
  </div>
</section>"""
    else:
        reg_section = ""

    zones_alt = _next_svc_alt()
    related_alt = _next_svc_alt()
    faq_alt = _next_svc_alt()

    zone_chips = "".join(
        f'<a class="zone-pill" href="/{z}/">{n}</a>'
        for z, n, _ in ZONES if z in zone_slugs
    )

    related_cards = "".join(
        f'<a class="svc-related-card" href="/{s}/"><h3>{n}</h3><p>{RELATED_SERVICE_BLURBS.get(s, "")}</p></a>'
        for s, n, _ in SERVICES if s in related_svc
    )

    urgence = urgence_band() if show_urgence else ""

    body = f"""
{hero}
{urgence}
{mobile_quick_bar(sticky=True)}
{svc_reassure_band()}

<section class="content-section svc-premium{problems_alt}" id="problems" aria-labelledby="problems-title" data-svc="{slug}">
  <div class="container">
    <div class="svc-premium__head">
      <h2 class="section-title" id="problems-title">{cfg["problems_title"]}</h2>
      <p class="section-lead">{cfg["problems_lead"]}</p>
    </div>
    <div class="svc-card-grid">{problem_cards}</div>
  </div>
</section>

<section class="content-section svc-premium{services_alt}" id="services" aria-labelledby="services-title" data-svc="{slug}">
  <div class="container">
    <div class="svc-premium__head">
      <h2 class="section-title" id="services-title">{cfg["services_title"]}</h2>
      <p class="section-lead">{cfg["services_lead"]}</p>
    </div>
    <div class="svc-card-grid">{service_cards}</div>
    {audience_block}
    <p class="svc-premium__cta"><a href="/contact/" class="btn btn-secondary track-devis">Demander un devis</a></p>
  </div>
</section>

<section class="content-section svc-premium{process_alt}" id="process" aria-labelledby="process-title">
  <div class="container">
    <div class="svc-premium__head svc-premium__head--center">
      <h2 class="section-title" id="process-title">{cfg.get("process_title", "Déroulement")}</h2>
    </div>
    <ol class="svc-timeline">{timeline}</ol>
  </div>
</section>

{gallery_section}

<section class="content-section svc-premium{expertise_alt}" id="expertise" aria-labelledby="expertise-title">
  <div class="container svc-equip">
    <div class="svc-equip__copy">
      <h2 class="section-title" id="expertise-title">{cfg["expertise_title"]}</h2>
      <p class="section-lead">{cfg["expertise_lead"]}</p>
      <ul class="svc-equip__list">{equip_list}</ul>
    </div>
    {equip_visual}
  </div>
</section>

{reg_section}

<section class="content-section svc-premium{zones_alt}" id="zones" aria-labelledby="zones-title">
  <div class="container">
    <div class="svc-premium__head">
      <h2 class="section-title" id="zones-title">{cfg["zones_title"]}</h2>
      <p class="section-lead">{cfg["zones_lead"]}</p>
    </div>
    {f'<div class="svc-premium__zones-prose prose-block">{zones_prose}</div>' if zones_prose else ""}
    <div class="zone-links">{zone_chips}</div>
    <p class="svc-section__link"><a href="/zones-intervention/" class="text-link">Toutes les zones</a></p>
  </div>
</section>

<section class="content-section svc-premium{related_alt}" id="related" aria-labelledby="related-title">
  <div class="container">
    <div class="svc-premium__head">
      <h2 class="section-title" id="related-title">Nos autres services</h2>
    </div>
    <div class="svc-related-grid">{related_cards}</div>
  </div>
</section>

<section class="faq content-section svc-premium{faq_alt}" id="faq" aria-labelledby="faq-title">
  <div class="container svc-premium__narrow">
    <div class="svc-premium__head">
      <h2 class="section-title" id="faq-title">Questions fréquentes</h2>
    </div>
    {faq_html(faq, group_name=f"faq-{slug}")}
  </div>
</section>

{cta_band(cfg.get("cta_title", "Besoin d'un devis ou d'un dépannage ?"), cfg.get("cta_text", ""))}
"""

    service_schema = {
        "@type": "Service",
        "name": name,
        "serviceType": name,
        "provider": {"@id": f"{SITE}/#organization"},
        "areaServed": service_area_served_schema(zone_slugs),
        "description": desc,
        "url": SITE + url,
    }
    graph = base_graph(title, desc, SITE + url, crumbs, faq, service_schema)
    write_page([slug, "index.html"], page_shell(title, desc, SITE + url, graph, body, crumbs))


def _premium_service_configs():
    """Textes des pages prestations."""
    return [
        {
            "slug": "chauffage",
            "name": "Chauffage",
            "h1": "Chauffagiste en Suisse romande : conception, installation et dépannage",
            "intro": (
                "Pose et dépannage de chauffage en Suisse romande : pompes à chaleur, chaudières, "
                "réseaux, radiateurs ou plancher chauffant. Chantiers neufs et rénovations. "
                'Le cadre du canton est sur les pages de zones, par exemple <a href="/vaud/">Vaud</a>.'
            ),
            "problems_title": "Avant de poser",
            "problems_lead": "On regarde l'existant et le bâtiment. Le système se choisit après.",
            "problems": [
                ("study", "Le bâtiment", "Surface, isolation, ce qui est déjà en chaufferie."),
                ("pac", "PAC ou chaudière", "Sur le dossier du bâtiment."),
                ("balance", "Réseaux", "Colonnes, collecteurs, radiateurs ou plancher."),
                ("study", "Mise à l'enquête", "Si le canton demande des pièces sur le chauffage, on les prépare. Le dépôt du permis reste au maître d'ouvrage."),
                ("gauge", "Avec la ventilation", "Quand les deux sont dans le même chantier, on les cale ensemble."),
                ("coord", "Eau chaude", "Chauffage et sanitaire se croisent souvent dans la même chaufferie. On le note au devis."),
            ],
            "services_title": "Pose, puis entretien",
            "services_lead": "Production, tuyauterie, émetteurs, réglages. L'entretien vient après, ou un dépannage si ça s'arrête.",
            "services": [
                ("install", "Production", "Pompe à chaleur ou chaudière."),
                ("pipe", "Tuyauterie", "Préparation en atelier quand c'est plus simple, puis pose sur le chantier."),
                ("radiator", "Émetteurs", "Plancher chauffant ou radiateurs."),
                ("maintain", "Mise en service", "Le jour de la mise en route."),
                ("water", "Entretien", "Contrôle. Détartrage si l'installation le demande."),
                ("repair", "Panne", "Chaudière, pompe à chaleur ou radiateur à l'arrêt : appelez."),
            ],
            "audience_html": (
                "<p><strong>Maison et PPE.</strong> Remplacement, entretien, dépannage.</p>"
                "<p><strong>Immeuble ou bâtiment d'activité.</strong> Neuf ou rénovation. "
                "Le sanitaire peut être dans le même devis si les réseaux se font en même temps.</p>"
            ),
            "process_title": "De l'appel à la mise en service",
            "process_steps": [
                "Commune, bâtiment, ce qui est en chaufferie.",
                "Visite si on ne peut pas chiffrer sur plan.",
                "Devis.",
                "Pose des réseaux et des émetteurs.",
                "Mise en service. L'entretien se décide après.",
            ],
            "gallery_cat": "chauffage",
            "gallery_title": "Photos chauffage",
            "gallery_lead": "Tuyauterie préparée en atelier. Peu de photos de pose pour l'instant.",
            "expertise_title": "Ce qu'on pose",
            "expertise_lead": "Pompes à chaleur, chaudières, réseaux, plancher chauffant et radiateurs. Le modèle se choisit sur le dossier.",
            "equip": [
                "Pompes à chaleur",
                "Chaudières",
                "Réseaux",
                "Plancher chauffant",
                "Radiateurs",
            ],
            "reg_title": "Ce qui se vérifie avant la pose",
            "reg_lead": "Calcul, permis, subvention, contrôle de combustion.",
            "regulatory": [
                ("Normes SIA",
                 "Le calcul des besoins suit les normes SIA du projet."),
                ("Dossier de mise à l'enquête",
                 "Selon le canton et les travaux, des pièces techniques sont demandées. On prépare celles qui concernent le chauffage."),
                ("Programme Bâtiments",
                 "Le remplacement d'une chaudière fossile par une pompe à chaleur peut être subventionné. Les montants changent : ils sont sur leprogrammebatiments.ch, à lire avant les travaux."),
                ("Contrôle de combustion",
                 "Le contrôle officiel (OPair) est fait par le maître ramoneur agréé. On fait l'entretien et le réglage du brûleur."),
            ],
            "zones_title": "Où on se déplace",
            "zones_lead": "Suisse romande, depuis Romont. La commune se confirme par téléphone.",
            "zones_prose": (
                "<p><a href=\"/geneve/\">Genève</a>, <a href=\"/lausanne/\">Lausanne</a>, "
                "<a href=\"/nyon/\">Nyon</a>, <a href=\"/vaud/\">Vaud</a>, "
                "<a href=\"/valais/\">Valais</a>, <a href=\"/fribourg/\">Fribourg</a>, "
                "<a href=\"/neuchatel/\">Neuchâtel</a>. "
                "Le siège est à <a href=\"/romont/\">Romont</a>, sous le droit du canton de "
                "<a href=\"/fribourg/\">Fribourg</a>.</p>"
            ),
            "zone_slugs": ["geneve", "lausanne", "nyon", "vaud", "valais", "fribourg", "neuchatel"],
            "related_svc": ["ventilation", "climatisation", "sanitaire", "depannage-sav"],
            "cta_title": "Devis chauffage",
            "cta_text": (
                f"Commune, bâtiment, chaudière ou pompe à chaleur, neuf ou rénovation. "
                f"Ou appelez le {PHONE_DISP}."
            ),
            "faq": [
                ("Qui appeler pour un chauffagiste en Suisse romande ?",
                 f"{COMPANY_NAME}, {PHONE_DISP}. Siège à Romont."),
                ("Préparez-vous les pièces de mise à l'enquête ?",
                 "Celles du chauffage, si le canton les demande. Le dépôt du permis reste au maître d'ouvrage ou à son mandataire."),
                ("Maisons et immeubles ?",
                 "Oui. Maison, PPE, immeuble, bâtiment d'activité. Neuf et rénovation."),
                ("Quels émetteurs posez-vous ?",
                 "Plancher chauffant et radiateurs. Le choix vient du calcul, pas d'un catalogue."),
                ("Dépannez-vous le chauffage ?",
                 "Oui. Chaudière, pompe à chaleur, radiateurs. Panne en cours : appelez."),
                ("Une pompe à chaleur est-elle subventionnée ?",
                 "Parfois, via le Programme Bâtiments, selon le canton et l'année. Les montants sont sur leprogrammebatiments.ch."),
                ("Dans quelles villes ?",
                 "Pages publiées : Genève, Lausanne, Nyon, Vaud, Valais, Fribourg, Neuchâtel, Romont. Autre commune : appelez."),
                ("Qui fait le contrôle officiel de combustion ?",
                 "Le maître ramoneur agréé. On fait l'entretien et le réglage."),
            ],
        },
        {
            "slug": "ventilation",
            "name": "Ventilation",
            "h1": "Entreprise de ventilation en Suisse romande : conception et installation",
            "intro": (
                "Pose et équilibrage de ventilation en Suisse romande. Simple flux, double flux, gaines. "
                "Chantiers neufs et rénovations."
            ),
            "problems_title": "Avant de poser",
            "problems_lead": "Débits, parcours des gaines, type de système. On fige ça avant de percer.",
            "problems": [
                ("fan", "Débits", "Selon l'usage des locaux et la SIA du projet."),
                ("duct", "Gaines", "Parcours et sections."),
                ("balance", "Simple ou double flux", "La double flux se pose si le bâtiment est étanche ou si le dossier la demande."),
                ("study", "Mise à l'enquête", "Les pièces ventilation, quand le dossier en a besoin."),
                ("gauge", "Avec le chauffage", "On ne calcule pas la ventilation à part si le chauffage est dans le même chantier."),
                ("coord", "Croisements", "Les gaines et les colonnes sanitaires se gênent. Ça se voit sur place."),
            ],
            "services_title": "Pose et équilibrage",
            "services_lead": "Monobloc, gaines, bouches, mesures. Ensuite les filtres, ou une remise en route si le caisson est à l'arrêt.",
            "services": [
                ("fan", "Monobloc", "Pose de la centrale prévue au dossier."),
                ("duct", "Gaines", "Acier galvanisé, comme sur les photos."),
                ("filter", "Bouches", "Diffuseurs et grilles, local par local."),
                ("balance", "Équilibrage", "On mesure les débits à la mise en service."),
                ("maintain", "Filtres", "À changer. Sinon le débit chute."),
                ("repair", "Panne", "Caisson à l'arrêt, bruit, ou plus de débit."),
            ],
            "audience_html": (
                "<p><strong>Maison et PPE.</strong> Simple flux ou double flux, changement de filtres, panne.</p>"
                "<p><strong>Immeuble et bâtiment d'activité.</strong> Neuf ou rénovation. "
                "Si le projet vise Minergie, la ventilation fait partie du dossier. On ne délivre pas le label.</p>"
            ),
            "process_title": "Du débit à l'équilibrage",
            "process_steps": [
                "Usage des locaux, état de l'existant, commune.",
                "Débits selon la SIA du projet. Simple flux ou double flux.",
                "Tracé des gaines.",
                "Pose du monobloc, des gaines et des bouches.",
                "Mesure des débits. Entretien des filtres ensuite, si vous le demandez.",
            ],
            "gallery_cat": "ventilation",
            "gallery_title": "Photos ventilation",
            "gallery_lead": "Gaines galvanisées, monobloc, local technique avec pompe à chaleur.",
            "expertise_title": "Trois familles",
            "expertise_lead": "Naturelle si le projet le permet. Sinon simple flux, ou double flux avec récupération de chaleur.",
            "equip": [
                "Ventilation naturelle, si le projet le permet",
                "Simple flux",
                "Double flux avec récupération de chaleur",
                "Monoblocs",
                "Gaines, diffuseurs, grilles",
            ],
            "reg_title": "Débits, permis, entretien",
            "reg_lead": "Ce qui guide le choix du système.",
            "regulatory": [
                ("SIA",
                 "Les débits suivent l'usage des locaux et les normes SIA du projet."),
                ("Mise à l'enquête",
                 "Si le dossier le demande, on fournit les pièces ventilation."),
                ("Minergie et bâtiments étanches",
                 "Un bâtiment étanche, ou qui vise Minergie, a besoin d'une ventilation mécanique dimensionnée. L'entretien des filtres en fait partie."),
                ("Filtres et gaines",
                 "Filtres encrassés et gaines sales font chuter le débit et fatiguent le moteur."),
            ],
            "zones_title": "Où on se déplace",
            "zones_lead": "Depuis Romont. La commune se confirme par téléphone.",
            "zones_prose": (
                "<p><a href=\"/nyon/\">Nyon</a>, <a href=\"/fribourg/\">Fribourg</a>, "
                "<a href=\"/geneve/\">Genève</a>, <a href=\"/lausanne/\">Lausanne</a>, "
                "<a href=\"/vaud/\">Vaud</a>, <a href=\"/valais/\">Valais</a>. "
                "À <a href=\"/neuchatel/\">Neuchâtel</a>, une grille visible à La Chaux-de-Fonds ou au Locle "
                "se traite avec le permis. Depuis <a href=\"/romont/\">Romont</a>, c'est la loi fribourgeoise.</p>"
            ),
            "zone_slugs": ["nyon", "fribourg", "valais", "geneve", "lausanne", "vaud"],
            "related_svc": ["chauffage", "climatisation", "sanitaire", "depannage-sav"],
            "cta_title": "Devis ventilation",
            "cta_text": (
                f"Type de bâtiment, simple ou double flux, neuf ou rénovation. "
                f"Ou appelez le {PHONE_DISP}."
            ),
            "faq": [
                ("Qui pose la ventilation en Suisse romande ?",
                 f"{COMPANY_NAME} : débits, simple ou double flux, gaines, équilibrage. Siège à Romont, {PHONE_DISP}."),
                ("Faites-vous les débits et les pièces d'enquête ?",
                 "Oui pour les débits selon la SIA du projet, le tracé des gaines et les pièces ventilation du dossier. Le dépôt du permis n'est pas de notre ressort."),
                ("Simple flux ou double flux ?",
                 "Le simple flux extrait l'air. Le double flux insuffle aussi, souvent avec une récupération de chaleur. Ça dépend du bâtiment et du dossier."),
                ("Maisons et immeubles ?",
                 "Oui. Maison, PPE, immeuble, bâtiment d'activité. Neuf et rénovation."),
                ("Une VMC à l'arrêt ?",
                 f"Appelez le {PHONE_DISP}. Dites si elle est complètement arrêtée, et la commune."),
                ("Comment chiffrer ?",
                 "Bâtiment, surface approximative, installation existante, et si un dossier d'enquête est en cours."),
            ],
        },
        {
            "slug": "climatisation",
            "name": "Climatisation",
            "h1": "Climatisation à Nyon, Lausanne et Genève : étude et installation",
            "intro": (
                "Étude et pose de climatisation en Suisse romande : split, multi-split, "
                "pompe à chaleur air-air. Nyon, Lausanne, Genève, et ailleurs après un appel avec la commune."
            ),
            "problems_title": "Pannes qu'on voit souvent",
            "problems_lead": "Décrivez le symptôme et, si vous l'avez, le modèle de l'appareil.",
            "problems": [
                ("snow", "Plus de froid", "L'unité tourne, ou plus du tout."),
                ("noise", "Groupe extérieur", "Bruit, givre, arrêt."),
                ("leak", "Fuite de fluide", "On diagnostique. On ne recharge pas sans savoir d'où ça part."),
                ("balance", "Mauvaise répartition", "Une pièce reste chaude, l'autre est froide."),
                ("pac", "PAC air-air", "Chaud et froid, si le local s'y prête."),
                ("filter", "Filtres sales", "Le débit chute. Ça se voit à l'entretien."),
            ],
            "services_title": "Pose, entretien, panne",
            "services_lead": "Du nombre de pièces à la mise en service. Le dépannage, à part, quand c'est déjà posé.",
            "services": [
                ("study", "Dimensionnement", "Volume, orientation, vitrages."),
                ("install", "Split et multi-split", "Pose et mise en service."),
                ("pac", "PAC air-air", "Réversible."),
                ("gauge", "Circuit frigorifique", "Diagnostic d'une perte de froid. La manipulation des fluides est encadrée : on dit au téléphone si on intervient sur le circuit."),
                ("maintain", "Entretien", "Filtres, groupe extérieur, essai de fonctionnement."),
                ("repair", "Dépannage", "Arrêt, givre, plus de froid."),
            ],
            "show_gallery": False,
            "gallery_cat": None,
            "expertise_title": "Split, multi-split, PAC air-air",
            "expertise_lead": "Nyon, Lausanne et Genève en priorité. Le reste de la Suisse romande : on confirme la commune.",
            "equip": [
                "Splits",
                "Multi-splits",
                "Pompes à chaleur air-air réversibles",
                "Unités murales et consoles",
                "Groupes extérieurs",
            ],
            "reg_title": "Fluides et entretien",
            "reg_lead": "Deux points, pas un mode d'emploi.",
            "regulatory": [
                ("Fluides frigorigènes",
                 "En Suisse, toucher au circuit (recharge, recherche de fuite) est encadré. Avant d'intervenir dessus, on confirme que c'est possible sur cet appareil."),
                ("Entretien",
                 "Filtres et groupe extérieur se contrôlent. Sans ça, l'appareil consomme plus et refroidit moins."),
            ],
            "zones_title": "Où on se déplace",
            "zones_lead": f"{COMPANY_NAME} part de {ADDRESS_LOCALITY}.",
            "zones_prose": (
                "<p>À <a href=\"/fribourg/\">Fribourg</a>, climatiser un local demande une autorisation "
                "(article 16 de la loi cantonale). À <a href=\"/geneve/\">Genève</a>, GeniLac peut livrer du froid. "
                "À <a href=\"/nyon/\">Nyon</a>, ThermorésÔ est un réseau de chaleur. "
                "En <a href=\"/valais/\">Valais</a>, la plaine et l'altitude ne demandent pas la même chose. "
                "<a href=\"/lausanne/\">Lausanne</a> et le <a href=\"/vaud/\">canton de Vaud</a> suivent la loi vaudoise. "
                "Siège à <a href=\"/romont/\">Romont</a>.</p>"
            ),
            "zone_slugs": ["geneve", "nyon", "lausanne", "valais", "vaud", "fribourg"],
            "related_svc": ["chauffage", "ventilation", "sanitaire", "depannage-sav"],
            "cta_title": "Devis climatisation",
            "cta_text": f"Nombre de pièces, commune, split ou multi-split. Panne : appelez le {PHONE_DISP}.",
            "faq": [
                ("Posez-vous la climatisation à Nyon ?",
                 "Oui, à Nyon. Pour une commune voisine, appelez : on confirme, il n'y a pas de page par commune."),
                ("Quels locaux ?",
                 "Maisons, appartements, bureaux, commerces. On confirme selon le local."),
                ("Dépannez-vous ?",
                 "Oui : plus de froid, groupe bruyant ou givré. Donnez le modèle si vous l'avez. Pour une fuite de fluide, on dit d'abord si on peut ouvrir le circuit."),
                ("Et ailleurs qu'à Nyon ?",
                 f"Depuis {ADDRESS_LOCALITY}, notamment Lausanne, Genève, Vaud, Valais et Fribourg. Autre commune : appelez."),
                ("Comment avoir un devis ?",
                 "Bâtiment, nombre de pièces, commune. Formulaire ou téléphone."),
            ],
        },
        {
            "slug": "sanitaire",
            "name": "Sanitaire",
            "h1": "Installations et dépannages sanitaires en Suisse romande",
            "intro": (
                f"{COMPANY_NAME} pose et dépanne le sanitaire en Suisse romande : "
                "conduites, robinetterie, chauffe-eau, évacuations. Neuf et rénovation."
            ),
            "problems_title": "Ce qu'on répare",
            "problems_lead": "Fuite, bouchon, chauffe-eau, pression. Dites lequel en appelant.",
            "problems": [
                ("leak", "Fuite", "Sous un évier, ou dans une chape. On cherche avant d'ouvrir."),
                ("flush", "WC", "Chasse qui fuit, ou bouchon."),
                ("water", "Chauffe-eau", "En panne, ou qui fuit."),
                ("gauge", "Pression basse", "On mesure au robinet, puis on remonte vers le compteur."),
                ("pipe", "Évacuation bouchée", "Branchement ou colonne."),
                ("study", "Salle de bains", "Réseaux et appareils. L'ampleur, y compris s'il faut ouvrir une paroi, se voit sur place."),
            ],
            "services_title": "Pose et dépannage",
            "services_lead": "Du tracé des conduites à la remise en eau.",
            "services": [
                ("study", "Tracé", "Eau froide, eau chaude, évacuations, d'après le plan et l'existant."),
                ("pipe", "Conduites", "Cuivre, PER ou multicouche, selon ce qui est déjà posé."),
                ("install", "Appareils", "Robinetterie, WC, douche. Des bâtis-supports Geberit sont sur les photos du site."),
                ("water", "Chauffe-eau", "Pose ou remplacement."),
                ("leak", "Recherche de fuite", "Pression et écoute, avant de casser."),
                ("repair", "Dépannage", "Fuite, bouchon, appareil à l'arrêt."),
            ],
            "gallery_cat": "sanitaire",
            "gallery_title": "Photos sanitaire",
            "gallery_lead": "Collecteurs, réseaux au plafond et au sol, bâtis-supports, locaux techniques.",
            "expertise_title": "Réseaux et appareils",
            "expertise_lead": "Eau froide, eau chaude, évacuations, robinetterie, chauffe-eau.",
            "equip": [
                "Cuivre, PER, multicouche",
                "Évacuations et colonnes",
                "Robinetterie et appareils",
                "Chauffe-eau",
                "Recherche de fuites",
            ],
            "reg_title": "Avant d'ouvrir une chape",
            "reg_lead": "Chercher le point de fuite limite la casse.",
            "regulatory": [
                ("Recherche de fuite",
                 "Contrôle de pression et écoute, avant d'ouvrir une chape ou un mur. On ouvre là où la fuite est localisée."),
            ],
            "zones_title": "Où on se déplace",
            "zones_lead": f"Depuis {ADDRESS_LOCALITY}. Appelez avec la commune.",
            "zones_prose": (
                "<p>Le travail est dans le bâtiment : colonnes, appareils, local technique. "
                "<a href=\"/lausanne/\">Lausanne</a>, <a href=\"/geneve/\">Genève</a>, "
                "<a href=\"/nyon/\">Nyon</a>, <a href=\"/vaud/\">Vaud</a>, "
                "<a href=\"/fribourg/\">Fribourg</a>. Siège à <a href=\"/romont/\">Romont</a>.</p>"
            ),
            "zone_slugs": ["geneve", "lausanne", "nyon", "fribourg", "vaud"],
            "related_svc": ["chauffage", "ventilation", "climatisation", "depannage-sav"],
            "cta_title": "Devis sanitaire",
            "cta_text": f"Fuite, rénovation ou chauffe-eau : commune et type de bâtiment. Urgence : {PHONE_DISP}.",
            "faq": [
                ("Dépannez-vous le sanitaire ?",
                 "Oui. Fuites, évacuations bouchées, chauffe-eau, robinetterie. Décrivez le symptôme en appelant."),
                ("Refaites-vous une salle de bains ?",
                 "Les réseaux, les évacuations, la robinetterie, les WC et la douche. L'ampleur se confirme sur place."),
                ("Comment chiffrer ?",
                 "Bâtiment, commune, nature des travaux. Formulaire ou téléphone."),
            ],
        },
        {
            "slug": "depannage-sav",
            "name": "Dépannage SAV",
            "h1": "Dépannage CVCS et SAV en Suisse romande",
            "intro": (
                "Panne de chauffage, de ventilation, de climatisation ou de sanitaire. "
                "Appelez : commune, et ce qui est à l'arrêt."
            ),
            "problems_title": "Ce qu'on nous signale",
            "problems_lead": "Dites ce qui ne marche plus. On dit si on peut passer.",
            "problems": [
                ("boiler", "Chauffage à l'arrêt", "Chaudière ou pompe à chaleur."),
                ("fan", "VMC arrêtée", "Plus de débit, ou un bruit nouveau."),
                ("snow", "Clim en panne", "Plus de froid, groupe bloqué."),
                ("leak", "Fuite sanitaire", "Eau au sol, ou pression anormale."),
                ("alert", "Après un contrôle", "Un ramoneur ou un contrôle a noté un défaut. On regarde ce qui est de notre ressort."),
                ("maintain", "Entretien", "Passage à une date convenue. Les conditions sont dans le devis, pas sur cette page."),
            ],
            "services_title": "Du constat à la remise en route",
            "services_lead": "Diagnostic sur place. Devis avant de démonter, sauf si la panne exige d'agir tout de suite.",
            "services": [
                ("study", "Diagnostic", "Chauffage, ventilation, clim ou sanitaire, sur place."),
                ("gauge", "Devis", "Avant les travaux. Exception : la panne qui ne peut pas attendre. On le dit."),
                ("repair", "Remise en route", "Chaudière, pompe à chaleur, VMC, clim."),
                ("leak", "Fuite", "On isole, on cherche, on répare quand le défaut est clair."),
                ("maintain", "Entretien", "Un passage planifié. Pas de grille de prix sur le site."),
                ("balance", "Réglages", "Après la remise en route, si l'installation le demande."),
            ],
            "show_urgence": True,
            "show_gallery": True,
            "gallery_cat": None,
            "gallery_title": "Chantiers déjà photographiés",
            "gallery_lead": "Tuyauterie, gaines, sanitaire. Pas de photo d'un dépannage isolé.",
            "expertise_title": "Quatre domaines",
            "expertise_lead": "Chauffage, ventilation, climatisation, sanitaire.",
            "equip": [
                "Chaudières et pompes à chaleur",
                "VMC et caissons",
                "Climatiseurs et PAC air-air",
                "Réseaux sanitaires",
                "Entretien, sur demande",
            ],
            "reg_title": "Devis avant de démonter",
            "reg_lead": "Sauf quand il faut agir tout de suite.",
            "regulatory": [
                ("Avant les travaux",
                 "On diagnostique et on chiffre avant une réparation, pour que vous validiez le coût. Si la panne exige d'agir tout de suite, on le dit au téléphone."),
            ],
            "zones_title": "Où on se déplace",
            "zones_lead": f"Depuis {ADDRESS_LOCALITY}. Le délai dépend de la panne et du trajet. Rien n'est promis au-delà de l'appel.",
            "zones_prose": (
                "<p>Au téléphone : commune, bâtiment, ce qui est à l'arrêt. "
                "Sous-station à <a href=\"/lausanne/\">Lausanne</a>, immeuble à <a href=\"/geneve/\">Genève</a>, "
                "villa à <a href=\"/nyon/\">Nyon</a>, altitude en <a href=\"/valais/\">Valais</a>, "
                "<a href=\"/vaud/\">Vaud</a>, autorisation de l'article 16 à <a href=\"/fribourg/\">Fribourg</a>. "
                "À <a href=\"/neuchatel/\">Neuchâtel</a>, dites si le bâtiment est sous ou au-dessus de 800 m. "
                "On part de <a href=\"/romont/\">Romont</a>.</p>"
            ),
            "zone_slugs": ["geneve", "lausanne", "fribourg", "vaud", "valais"],
            "related_svc": ["chauffage", "ventilation", "climatisation", "sanitaire"],
            "cta_title": "Panne en cours",
            "cta_text": f"Appelez le {PHONE_DISP}. Commune, et ce qui est à l'arrêt.",
            "faq": [
                ("VMC à l'arrêt, qui appeler ?",
                 f"{COMPANY_NAME}, {PHONE_DISP}, ou WhatsApp. Adresse, et si la ventilation est complètement coupée."),
                ("Comment signaler ?",
                 f"Téléphone {PHONE_DISP} ou WhatsApp. Décrivez la panne en une phrase."),
                ("Sous quel délai ?",
                 "Ça dépend de la panne et du trajet. Une chaufferie à l'arrêt en hiver ou une VMC coupée passe avant un entretien. L'appel dit si quelqu'un peut partir."),
                ("Chauffage ou clim ?",
                 f"{PHONE_DISP}. Adresse et type de panne."),
                ("Le week-end ?",
                 f"Oui. Horaires : {HOURS}, week-end compris. La disponibilité se dit à l'appel."),
            ],
        },
        {
            "slug": "sprinkler-protection-incendie",
            "name": "Sprinkler / protection incendie",
            "h1": "Sprinkler et protection incendie",
            "intro": (
                "Pose de réseaux sprinkler, en sous-traitance. On suit les plans et le descriptif du mandant. "
                "Chantiers neufs et rénovations."
            ),
            "problems_title": "Ce qu'on monte",
            "problems_lead": "Sous eau, sous air ou préaction. Le choix est dans le dossier du bureau d'ingénieurs.",
            "problems": [
                ("fire", "Réseaux", "Sous eau, sous air ou à préaction, selon les plans."),
                ("coord", "Planning", "On s'insère dans celui de l'entreprise générale."),
                ("study", "Plans du mandant", "On pose ce qui est dessiné."),
                ("valve", "Supportage", "Colliers et tiges, comme sur le plan."),
                ("gauge", "Essais", "Pression et débit, avec le mandant, avant la mise en service."),
                ("install", "Pour qui", "Bureaux d'ingénieurs et entreprises générales."),
            ],
            "services_title": "Exécution",
            "services_lead": "Postes, tuyauterie, essais. La réception se fait sur le dossier du mandant.",
            "services": [
                ("valve", "Postes", "Collecteurs, vannes d'alarme, manomètres. Les photos du site montrent ce type de local."),
                ("pipe", "Raccords", "Soudure, filetage, et raccords Victaulic quand le plan les prévoit."),
                ("coord", "Sous-traitance", "Mandat d'exécution pour un ingénieur ou une entreprise générale."),
                ("study", "Interfaces", "Avec le gros œuvre et les autres techniques, sur le planning du chantier."),
                ("gauge", "Essais", "Pression. Débit."),
                ("install", "Finitions", "Selon le plan, avant la réception."),
            ],
            "buildings_note": (
                "ERP, hôtels, industriel, logistique : seulement si le dossier d'incendie le prévoit."
            ),
            "gallery_cat": "sprinkler",
            "gallery_title": "Photos sprinkler",
            "gallery_lead": "Centrales, postes d'alarme sous eau et sous air, essai de débit. Une légende cite la station Parking Nord.",
            "expertise_title": "Sous eau, sous air, préaction",
            "expertise_lead": "Trois familles. Celle du chantier est écrite sur le plan.",
            "equip": [
                "Réseaux sous eau",
                "Réseaux sous air",
                "Préaction",
                "Postes de contrôle et vannes d'alarme",
                "Supportage, raccords Victaulic si le plan les prévoit",
            ],
            "reg_title": "Directives AEAI",
            "reg_lead": "La classe de risque est dans les directives et dans le dossier. On pose le réseau.",
            "regulatory": [
                ("Plans et directives",
                 "Les directives AEAI fixent les classes de risque et les bâtiments concernés. On exécute les réseaux d'après les plans du mandant et du bureau d'ingénieurs."),
            ],
            "zones_title": "Où on se déplace",
            "zones_lead": f"Sous-traitance en Suisse romande, depuis {ADDRESS_LOCALITY}.",
            "zones_prose": (
                "<p>Selon les plans du mandant. "
                "<a href=\"/geneve/\">Genève</a>, <a href=\"/vaud/\">Vaud</a>, <a href=\"/valais/\">Valais</a>.</p>"
            ),
            "zone_slugs": ["geneve", "vaud", "valais"],
            "related_svc": ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
            "cta_title": "Réseau sprinkler",
            "cta_text": f"Plans, lieu, entreprise générale ou bureau d'ingénieurs. {PHONE_DISP}.",
            "faq": [
                ("Posez-vous en direct pour un particulier ?",
                 "Non. C'est de la sous-traitance, selon le projet."),
                ("Un sprinkler est-il obligatoire ?",
                 "Ça dépend de la catégorie du bâtiment et de la classe de risque AEAI. On ne tranche pas : c'est le dossier du mandant."),
            ],
        },
    ]
def build_services():
    for cfg in _premium_service_configs():
        write_premium_service_page(cfg)



def communes_block(names):
    """Communes en ligne typo — pas d'accordéon ni pastilles."""
    line = " · ".join(names)
    return (
        '<p class="zone-communes">'
        '<span class="zone-communes__label">Communes desservies</span>'
        f'<span class="zone-communes__line">{line}</span>'
        '<span class="zone-communes__hint">Liste non exhaustive — contactez-nous pour toute autre commune du secteur.</span>'
        "</p>"
    )


SUBSIDY_NOTE = (
    '<details class="zone-details zone-details--subsidy">'
    "<summary>Aides et subventions</summary>"
    '<div class="zone-details__body">'
    "<p>Le remplacement d'un chauffage à mazout, à gaz ou électrique par une pompe à chaleur peut être subventionné "
    'dans le cadre du <strong>Programme Bâtiments</strong>, sur <a href="https://www.leprogrammebatiments.ch" target="_blank" rel="noopener noreferrer">leprogrammebatiments.ch</a>. '
    "{extra} Les barèmes et conditions varient chaque année : nous vous recommandons de déposer votre demande "
    "auprès du service cantonal de l'énergie <strong>avant le début des travaux</strong>, et de vérifier les montants en vigueur sur le portail officiel. "
    "La demande se dépose auprès du service cantonal, avant les travaux.</p>"
    "</div>"
    "</details>"
)


def build_zones():
    """Pages de zones différenciées : bâti et droit cantonal publics, sans commune desservie inventée."""

    def p(t):
        return f"<p>{t}</p>"

    def subsidy(body):
        return (
            '<details class="zone-details zone-details--subsidy">'
            "<summary>Aides et subventions</summary>"
            '<div class="zone-details__body">'
            f"<p>{body}</p>"
            "</div></details>"
        )

    def pending(name):
        return (
            f"<!-- [à compléter] {name} : références de chantiers, photos et certifications publiables. "
            "Ne publier que des faits "
            f"confirmés par {COMPANY_NAME}. -->"
        )

    zone_page(
        "geneve", "Genève", "la région de Genève",
        PAGE_TITLES["geneve"], META_DESCRIPTIONS["geneve"], ZONE_H1["geneve"],
        pending("Genève")
        + p(
            "Genève est un canton urbain et dense. On y trouve surtout des immeubles "
            "d'habitation, des PPE et des bureaux. Dans la vieille ville, il reste peu "
            "de place pour une chaufferie ou un groupe en façade."
        )
        + p(
            "Deux réseaux des Services industriels de Genève (SIG) fournissent l'énergie. "
            "GeniTerre livre de la chaleur. GeniLac livre du chaud et du froid, produits "
            "avec l'eau du Léman. Depuis le 1<sup>er</sup> janvier 2025, si votre bâtiment "
            "se trouve dans la zone d'influence d'un "
            '<a href="https://www.ge.ch/installer-remplacer-chauffage/reseaux-thermiques-structurants-rts" '
            'target="_blank" rel="noopener noreferrer">réseau thermique structurant</a>, '
            "vous devez vous y raccorder quand vous installez ou renouvelez votre production "
            "de chaleur. Les villas et les petits immeubles dont la sous-station a une "
            "puissance thermique nominale inférieure à 50 kW n'y sont pas obligés : pour eux, "
            "le raccordement reste volontaire. L'Office cantonal de l'énergie (OCEN) n'accorde "
            "une dérogation qu'à deux conditions réunies : le raccordement n'apporte pas une "
            "utilisation plus rationnelle de l'énergie, et il n'est pas proportionné. La base "
            "légale est l'article 22 de la loi cantonale sur l'énergie du 18 septembre 1986 "
            "(LEn, rsGE L 2 30), complété par l'article 13P du règlement (REn, rsGE L 2 30.01)."
        )
        + p(
            "Après le point de livraison, le travail se fait dans l'immeuble : émetteurs, "
            "régulation, eau chaude. Sur GeniLac, la directive technique des SIG plafonne "
            "en plus les températures de départ. En tant que chauffagiste, nous traitons ces sujets en "
            '<a href="/chauffage/">chauffage</a>, ainsi qu\'en '
            '<a href="/climatisation/">climatisation</a> et en '
            '<a href="/sanitaire/">sanitaire</a>. L\'emprise du réseau figure sur le plan '
            "directeur des énergies de réseau. On part de Romont. Appelez avec la commune."
        )
        + p(
            "Une panne sur un circuit déjà en service se décrit sur la page "
            '<a href="/depannage-sav/">dépannage</a>. La '
            '<a href="/ventilation/">ventilation</a> d\'un immeuble tertiaire relève de la LEn, '
            "pas du réseau GeniLac."
        )
        + subsidy(
            "À Genève, votre demande de subvention doit arriver à l'OCEN au moins 14 jours "
            "avant le début des travaux. Les aides du Programme Bâtiments et celles de "
            "SIG-éco21 se demandent séparément. Les démarches sont décrites sur la "
            '<a href="https://www.ge.ch/energie-aides-financieres/subvention-energie-batiments" '
            'target="_blank" rel="noopener noreferrer">page cantonale des subventions</a>. '
            "Nous n'indiquons pas de montants ici."
        ),
        [
            (
                "Peut-on remplacer une chaudière à Genève sans se raccorder à un réseau ?",
                "Pas librement, si le bâtiment se trouve dans la zone d'influence et que "
                "l'obligation s'applique. Elle ne touche pas les villas et les petits immeubles "
                "dont la sous-station reste sous 50 kW. Pour les autres, le raccordement est "
                "la règle, après une demande d'information thermique auprès des SIG. L'OCEN "
                "n'accorde une dérogation que si le raccordement n'est ni plus rationnel ni "
                "proportionné. Hors de cette zone, c'est la LEn qui s'applique.",
            ),
            (
                "GeniLac et GeniTerre demandent-ils la même installation dans l'immeuble ?",
                "Non. GeniTerre livre de la chaleur. GeniLac livre du chaud et du froid, avec "
                "des températures plafonnées par la directive technique des SIG. Le circuit "
                "du bâtiment (émetteurs, régulation, eau chaude) doit fonctionner avec ces niveaux.",
            ),
            (
                "Qui s'occupe de l'énergie des bâtiments à Genève ?",
                "L'Office cantonal de l'énergie (OCEN), qui applique la loi sur l'énergie "
                "(rsGE L 2 30). Si une aide existe pour votre projet, demandez-la avant les travaux.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["vaud", "nyon", "lausanne"],
        hero_sub=f"Immeubles, réseaux GeniLac et GeniTerre. Appelez-nous au {PHONE_DISP} pour savoir quand nous pouvons venir.",
        local_heading="Immeubles et réseaux GeniLac / GeniTerre",
    )

    zone_page(
        "vaud", "Vaud", "le canton de Vaud",
        PAGE_TITLES["vaud"], META_DESCRIPTIONS["vaud"], ZONE_H1["vaud"],
        pending("Vaud")
        + p(
            "Le canton de Vaud réunit le Plateau, le pied du Jura, les Préalpes et les rives "
            "du Léman. L'altitude retenue par le chauffagiste pour calculer un "
            '<a href="/chauffage/">chauffage</a> change donc d\'un site à l\'autre. La loi, '
            "elle, est la même pour tout le canton."
        )
        + p(
            "La loi sur l'énergie actuelle reste en vigueur jusqu'au 31 décembre 2026. "
            "Le Grand Conseil a adopté le 3 février 2026 la nouvelle loi vaudoise sur l'énergie "
            "(LVLEne). Elle entre en vigueur le 1<sup>er</sup> janvier 2027, avec son règlement "
            "(RLVLEne), adopté par le Conseil d'État le 7 octobre 2026. Les dossiers se traitent à "
            "la Direction de l'énergie (DGE-DIREN), qui fait partie de la Direction générale de "
            "l'environnement. Les règles pour les bâtiments suivent le Modèle de prescriptions "
            "énergétiques des cantons (MoPEC), préparé par la Conférence des directeurs cantonaux "
            "de l'énergie. Ce modèle fait des propositions, et chaque canton décide de ce qu'il "
            "en reprend. Vous trouverez le détail sur "
            '<a href="https://www.vd.ch/environnement/energie/legislation" '
            'target="_blank" rel="noopener noreferrer">la page officielle de la législation vaudoise</a>.'
        )
        + p(
            "Lausanne et Nyon ont chacune leur page, parce que leurs bâtiments et leurs réseaux "
            "de chaleur sont différents du reste du canton. Cette page présente le cadre commun "
            "pour une villa, un immeuble ou un bâtiment d'activité ailleurs dans le canton. "
            "On part de Romont. Appelez avec la commune."
        )
        + p(
            "Ce cadre cantonal couvre aussi une "
            '<a href="/ventilation/">ventilation</a>, une '
            '<a href="/climatisation/">climatisation</a> ou un réseau '
            '<a href="/sanitaire/">sanitaire</a>. Une installation à l\'arrêt se signale sur la page '
            '<a href="/depannage-sav/">dépannage</a>. Aucun délai n\'est promis ici.'
        )
        + subsidy(
            "Dans le canton de Vaud, adressez-vous à la Direction de l'énergie (DGE-DIREN). "
            "Déposez votre demande d'aide avant de commencer les travaux. Les barèmes de l'année "
            "sont publiés sur leprogrammebatiments.ch. Nous ne les reprenons pas ici."
        ),
        [
            (
                "La LVLEne s'applique-t-elle déjà dans le canton de Vaud ?",
                "Non. Selon l'État de Vaud, la loi actuelle s'applique jusqu'au 31 décembre 2026. "
                "La LVLEne et le RLVLEne entrent en vigueur le 1<sup>er</sup> janvier 2027. "
                "Pour savoir quelle date compte pour votre dossier, renseignez-vous auprès de "
                "la Direction de l'énergie.",
            ),
            (
                "Le MoPEC est-il la loi du canton de Vaud ?",
                "Non. C'est un modèle commun aux cantons. Vaud le reprend dans sa loi et son "
                "règlement. Le même projet déposé à Genève ne relève donc pas du même article.",
            ),
            (
                "Où demander une aide pour un chauffage dans le canton de Vaud ?",
                "À la Direction de l'énergie, avant le début des travaux. Ce sont les conditions "
                "de l'année qui comptent. Nous n'indiquons pas de montants ici.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["lausanne", "nyon", "geneve", "fribourg"],
        hero_sub=f"La loi vaudoise actuelle, puis la LVLEne en 2027. Appelez-nous au {PHONE_DISP}.",
        local_heading="Plateau, Jura et Préalpes : une seule loi",
    )

    zone_page(
        "lausanne", "Lausanne", "Lausanne et environs",
        PAGE_TITLES["lausanne"], META_DESCRIPTIONS["lausanne"], ZONE_H1["lausanne"],
        pending("Lausanne")
        + p(
            "Lausanne n'a pas sa propre loi sur l'énergie. C'est la loi cantonale qui s'applique, "
            'présentée sur la page <a href="/vaud/">Vaud</a>, avec le changement de 2027. '
            "Ce qui distingue la ville, c'est le chauffage à distance des Services industriels "
            "(SiL), que la Municipalité développe depuis 1934. Les immeubles sont bâtis en "
            "terrasses : logements locatifs, bureaux et bâtiments plus anciens sur les collines."
        )
        + p(
            "Selon les conditions publiées par les SiL, le réseau primaire va de la centrale "
            "jusqu'à l'échangeur installé dans le bâtiment. La responsabilité des SiL s'arrête "
            "au point de fourniture. Après ce point, le poste de raccordement et le circuit "
            "secondaire appartiennent au propriétaire, qui les exploite et les entretient. "
            "Un immeuble raccordé garde donc son installation "
            '<a href="/sanitaire/">sanitaire</a> et son installation de '
            '<a href="/chauffage/">chauffage</a>, qui reste l\'affaire du chauffagiste. Les SiL fixent des seuils pour accepter un '
            "raccordement : la consommation annuelle et la densité énergétique du branchement. "
            "Ils précisent qu'atteindre ces seuils ne donne pas, à lui seul, un droit au "
            "raccordement. Source : "
            '<a href="https://www.lausanne.ch/vie-pratique/energies-et-eau/services-industriels/professionnels/les-offres/chaleur.html" '
            'target="_blank" rel="noopener noreferrer">l\'offre de chaleur des SiL</a>.'
        )
        + p(
            'La <a href="/ventilation/">ventilation</a> d\'un immeuble et la '
            '<a href="/climatisation/">climatisation</a> d\'un bureau doivent en plus respecter '
            "la loi cantonale. Les documents des SiL montrent où passe leur réseau, pas où "
            "nous intervenons. Pour le savoir, appelez-nous."
        )
        + p(
            "Si la chaleur manque dans le circuit après l'échangeur, l'entrée est la page "
            '<a href="/depannage-sav/">dépannage</a>, distincte du contrat de fourniture des SiL.'
        )
        + subsidy(
            "Pour une aide, adressez-vous au guichet du canton, pas à la Ville. Le contrat "
            "de chaleur des SiL est un contrat de fourniture d'énergie : ce n'est pas une "
            "subvention cantonale."
        ),
        [
            (
                "Un immeuble raccordé aux SiL a-t-il encore un circuit de chauffage ?",
                "Oui. Les SiL livrent la chaleur jusqu'au point de fourniture. Le poste de "
                "raccordement et le circuit secondaire appartiennent au propriétaire.",
            ),
            (
                "Lausanne a-t-elle sa propre loi sur l'énergie ?",
                "Non. C'est la loi cantonale qui s'applique. Ce qui change à Lausanne, c'est "
                "le fournisseur de chaleur (les SiL) et une ville construite en pente, sans interruption.",
            ),
            (
                "Tout bâtiment lausannois peut-il exiger d'être raccordé au réseau ?",
                "Non. La directive des SiL fixe des seuils, et les SiL peuvent refuser un "
                "raccordement même si ces seuils sont atteints. C'est à eux qu'il faut demander "
                "si c'est faisable : nous ne pouvons pas le garantir.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["nyon", "vaud", "geneve"],
        hero_sub=f"Sous-station des SiL et circuit de l'immeuble. Appelez-nous au {PHONE_DISP}.",
        local_heading="L'échangeur des SiL et la distribution dans l'immeuble",
    )

    zone_page(
        "nyon", "Nyon", "la région de Nyon",
        PAGE_TITLES["nyon"], META_DESCRIPTIONS["nyon"], ZONE_H1["nyon"],
        pending("Nyon")
        + p(
            "Nyon et La Côte relèvent du droit vaudois : même autorité et même calendrier "
            "que le reste du canton. Les bâtiments, eux, ne sont pas ceux de Lausanne. "
            "Au bord du lac, des villas et des PPE récentes côtoient des villages aux maisons plus anciennes."
        )
        + p(
            "La société "
            '<a href="https://www.thermoreso-nyon.ch/" target="_blank" rel="noopener noreferrer">ThermorésÔ Nyon</a> '
            "fait partie de la feuille de route climatique « Nyon s'engage » de la Municipalité, "
            "avec les SI Nyon et Romande Energie. D'après le projet publié, le réseau démarre "
            "avec du bois de la région, puis doit ajouter la géothermie d'EnergeÔ La Côte et "
            "l'eau du lac. Il vise d'abord les logements collectifs. Une villa hors du tracé "
            "garde sa propre production, et son chauffagiste applique les règles cantonales du "
            '<a href="/chauffage/">chauffage</a>. Ce réseau ne fournit pas la '
            '<a href="/climatisation/">climatisation</a> d\'une maison ou d\'un petit local commercial.'
        )
        + p(
            "Minergie est un label volontaire, pas une exigence de la loi vaudoise. Si votre "
            "projet vise ce label, la "
            '<a href="/ventilation/">ventilation</a> mécanique fait partie du dossier. '
            "Nous ne savons pas combien de maisons sont labellisées dans la région. "
            "Pour savoir si nous intervenons dans votre commune, appelez-nous."
        )
        + p(
            "L'eau froide, l'eau chaude et les évacuations d'une villa de La Côte sont sur la page "
            '<a href="/sanitaire/">sanitaire</a>. Une machine à l\'arrêt se signale sur la page '
            '<a href="/depannage-sav/">dépannage</a>.'
        )
        + subsidy(
            "Les aides sont celles du canton de Vaud, présentées sur la page Vaud. "
            "Un raccordement à ThermorésÔ est un contrat avec le réseau, pas une subvention."
        ),
        [
            (
                "ThermorésÔ remplace-t-il les règles vaudoises à Nyon ?",
                "Non. C'est un réseau communal, présenté par la Ville et les SI Nyon. "
                "L'enveloppe du bâtiment et le remplacement d'une production de chaleur restent "
                "soumis aux règles du canton, puis à la LVLEne à la date publiée par l'État de Vaud.",
            ),
            (
                "Ce réseau de chaleur concerne-t-il une villa de La Côte ?",
                "Seulement si elle se trouve sur le tracé publié. ThermorésÔ indique qu'il vise "
                "d'abord les logements collectifs. Une maison hors du tracé garde sa propre "
                "production de chaleur.",
            ),
            (
                "Minergie impose-t-il une ventilation double flux à Nyon ?",
                "Non, tant que vous ne visez pas le label. Minergie n'est pas une obligation "
                "cantonale. Si vous le visez, la ventilation suit son cahier des charges. "
                "Sinon, ce sont la loi vaudoise et les normes SIA du projet qui s'appliquent.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["geneve", "lausanne", "vaud"],
        hero_sub=f"Villas de La Côte et réseau ThermorésÔ. Appelez-nous au {PHONE_DISP}.",
        local_heading="Villas de La Côte et réseau ThermorésÔ",
    )

    zone_page(
        "valais", "Valais", "le canton du Valais",
        PAGE_TITLES["valais"], META_DESCRIPTIONS["valais"], ZONE_H1["valais"],
        pending("Valais")
        + p(
            "Le Valais a adopté sa loi sur l'énergie (LcEne) le 8 septembre 2023. Elle est "
            "en vigueur depuis le 1<sup>er</sup> janvier 2025, avec une ordonnance d'application. "
            "Pour toute installation de production de chaleur qui utilise encore une énergie "
            "fossile, l'autorité compétente demande un préavis du Service de l'énergie et des "
            "forces hydrauliques (SEFH)."
        )
        + p(
            "Quand vous remplacez une chaudière à mazout ou à gaz, ou un chauffe-eau à gaz "
            "central, dans un bâtiment d'habitation existant, l'article 38 de la LcEne demande "
            "de choisir de préférence une production renouvelable. Sinon, vous devez réduire "
            "d'au moins 20 % la part d'énergies non renouvelables qui couvre les besoins globaux "
            "(chaleur et eau chaude), avec une production renouvelable ou en réduisant les besoins "
            "de chaleur. Les bâtiments classés D ou mieux au CECB (classe de performance énergétique "
            "globale) en sont exemptés. Le modèle commun aux cantons de 2014 (MoPEC) pose une autre "
            "exigence à son article 1.29 : cette part ne doit pas dépasser 90 % des besoins globaux. "
            "Ce n'est pas le seuil valaisan. Les 20 % viennent de la "
            '<a href="https://lex.vs.ch/app/fr/texts_of_law/730.1" '
            'target="_blank" rel="noopener noreferrer">LcEne</a> : ce n\'est pas une moyenne tirée de nos chantiers.'
        )
        + p(
            "Le relief ajoute ses propres contraintes. En altitude, la protection contre le gel "
            "et les résidences secondaires occupées une partie de l'année comptent beaucoup pour une installation de "
            '<a href="/chauffage/">chauffage</a>. Dans la plaine du Rhône, on trouve plus '
            "d'immeubles et de bâtiments d'activité. Pour une commune ou une station, appelez avec l'altitude et l'usage du bâtiment."
        )
        + p(
            "Le même dossier cantonal peut inclure une "
            '<a href="/ventilation/">ventilation</a> de logement, une '
            '<a href="/climatisation/">climatisation</a> en plaine ou un réseau '
            '<a href="/sanitaire/">sanitaire</a>. L\'arrêt d\'une installation, y compris un risque '
            'de gel, se décrit sur la page <a href="/depannage-sav/">dépannage</a>.'
        )
        + subsidy(
            "La LcEne confie au département le soin de fixer les conditions des aides financières. "
            "Il peut déléguer cette tâche au service chargé de l'énergie. Le barème est publié "
            "par l'État du Valais. Nous ne le reprenons pas ici."
        ),
        [
            (
                "Peut-on reposer une chaudière à mazout en Valais ?",
                "Seulement dans le cadre de l'article 38. Il faut réduire d'au moins 20 % la part "
                "d'énergies non renouvelables pour les besoins globaux (chaleur et eau chaude), "
                "avec une production renouvelable ou en réduisant les besoins, sauf si le bâtiment "
                "est classé D ou mieux au CECB. Sinon, la loi oriente vers une production renouvelable. "
                "Pour une installation fossile, l'autorité demande un préavis du SEFH.",
            ),
            (
                "Le plafond de 90 % du modèle de 2014 s'applique-t-il en Valais ?",
                "Non. L'article 1.29 du MoPEC 2014 limite la part non renouvelable à 90 % des "
                "besoins globaux. En Valais, l'article 38 de la LcEne demande de réduire cette "
                "part d'au moins 20 %, ou d'avoir un bâtiment classé D ou mieux au CECB.",
            ),
            (
                "Qu'est-ce que l'altitude change pour un projet de chauffage en Valais ?",
                "La température de calcul et le risque de gel ne sont pas les mêmes qu'en plaine. "
                "Une résidence occupée une partie de l'année n'a pas besoin de la même protection "
                "contre le gel qu'un logement habité toute l'année. Indiquez-nous ces données avec "
                "votre demande. (Ce ne sont pas des références de chantiers.)",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["geneve", "vaud", "fribourg"],
        hero_sub=f"La LcEne depuis 2025, de la plaine à la montagne. Appelez-nous au {PHONE_DISP}.",
        local_heading="Plaine du Rhône, altitude et LcEne",
    )

    zone_page(
        "fribourg", "Fribourg", "le canton de Fribourg",
        PAGE_TITLES["fribourg"], META_DESCRIPTIONS["fribourg"], ZONE_H1["fribourg"],
        pending("Fribourg")
        + p(
            "Le canton de Fribourg applique la loi sur l'énergie (LEn) du 9 juin 2000, dans "
            "sa version en vigueur au 1<sup>er</sup> juin 2023. C'est le Service de l'énergie "
            "(SdE) qui l'applique. Les justificatifs se basent sur la norme SIA 380/1 et sur "
            "le MoPEC 2014, mais plusieurs articles cantonaux ajoutent des règles qui ne "
            "figurent pas telles quelles dans le modèle."
        )
        + p(
            "L'article 16 vise expressément les installations de ventilation, de refroidissement "
            "et de climatisation. Elles doivent consommer peu et utiliser des énergies renouvelables "
            "ou des rejets de chaleur. Leur installation doit être autorisée par le Service. "
            "Depuis le 1<sup>er</sup> janvier 2015, une production de froid de confort neuve ou "
            "rénovée doit être alimentée uniquement par des énergies renouvelables produites sur "
            "place, ou par une production solaire équivalente ailleurs si la technique l'exige. "
            "L'article 17 demande de récupérer la chaleur rejetée par les installations d'extraction "
            "et de ventilation. Ces règles concernent nos prestations en "
            '<a href="/ventilation/">ventilation</a>, en '
            '<a href="/climatisation/">climatisation</a> et, comme chauffagiste, en '
            '<a href="/chauffage/">chauffage</a>. Le canton les résume sur sa page '
            '<a href="https://www.fr.ch/energie-agriculture-et-environnement/energie/permis-de-construire-energie" '
            'target="_blank" rel="noopener noreferrer">permis de construire et énergie</a>.'
        )
        + p(
            "Le canton réunit une ville historique compacte et des districts ruraux "
            "où les maisons sont dispersées, comme la Gruyère, la Broye et la Glâne."
        )
        + p(
            "Les colonnes et les appareils d'eau sont présentés sur la page "
            '<a href="/sanitaire/">sanitaire</a>. Un arrêt de chaudière, de ventilation ou de froid '
            'se décrit sur la page <a href="/depannage-sav/">dépannage</a>, sans confondre cet échange '
            "avec l'autorisation prévue à l'article 16."
        )
        + subsidy(
            "Le SdE publie les formulaires sur l'énergie, dont celui sur la chaleur renouvelable "
            "lors du remplacement d'une production de chaleur (EN-120). Faites votre demande "
            "d'aide auprès de lui, avant de commencer les travaux. Nous ne reprenons pas les barèmes ici."
        ),
        [
            (
                "Faut-il une autorisation pour climatiser un local dans le canton de Fribourg ?",
                "Oui. Selon l'article 16 de la LEn, l'installation d'un refroidissement ou d'une "
                "climatisation de locaux doit être autorisée par le Service de l'énergie. Depuis 2015, "
                "le froid de confort neuf ou rénové doit être couvert par des énergies renouvelables "
                "produites sur place, avec l'exception photovoltaïque prévue par la loi.",
            ),
            (
                "À qui envoyer les justificatifs énergétiques dans le canton de Fribourg ?",
                "Au Service de l'énergie. Ses prescriptions renvoient à la SIA 380/1 et au MoPEC 2014. "
                "L'article 11a de la LEn prévoit un certificat énergétique des bâtiments.",
            ),
            (
                "Une maison de la Glâne suit-elle une autre loi que la ville de Fribourg ?",
                "Non. La LEn s'applique dans tout le canton, y compris pour une maison de la Glâne.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["romont", "vaud", "neuchatel"],
        hero_sub=f"L'article 16 encadre la ventilation et le froid de confort. Appelez-nous au {PHONE_DISP}.",
        local_heading="La loi du 9 juin 2000 et son article 16",
    )

    zone_page(
        "romont", "Romont", "Romont et la Glâne",
        PAGE_TITLES["romont"], META_DESCRIPTIONS["romont"], ZONE_H1["romont"],
        pending("Romont")
        + p(
            f"Le siège de {COMPANY_NAME} est au {ADDRESS_STREET}, {ADDRESS_POSTAL} Romont, "
            "dans le district de la Glâne. Les règles sur l'énergie sont celles du canton de Fribourg."
        )
        + p(
            "Romont est une petite ville au centre ancien, avec des maisons mitoyennes, "
            "entourée de l'habitat dispersé de la Glâne. Pour remplacer une production de chaleur, "
            "vous et votre chauffagiste suivez la loi fribourgeoise et les formulaires du SdE, présentés sur la page "
            '<a href="/fribourg/">Fribourg</a>, en particulier pour le '
            '<a href="/chauffage/">chauffage</a>.'
        )
        + p(
            "Nous traitons aussi depuis Romont les demandes en "
            '<a href="/ventilation/">ventilation</a>, en '
            '<a href="/climatisation/">climatisation</a> et en '
            '<a href="/sanitaire/">sanitaire</a>. L\'article 16 de la loi fribourgeoise, qui '
            "encadre le froid de confort, s'applique aussi ici. Nous l'expliquons sur la page du canton."
        )
        + p(
            "Une panne sur une chaufferie de maison, signalée depuis cette adresse, se décrit sur "
            'la page <a href="/depannage-sav/">dépannage</a>. Ce paragraphe ne répète pas l\'article 16.'
        )
        + subsidy(
            "Il n'y a pas de barème communal présenté sur cette page. Les aides sont cantonales : "
            "renseignez-vous auprès du Service de l'énergie, comme partout dans le canton de Fribourg."
        ),
        [
            (
                "Intervenez-vous seulement à Romont ?",
                "Non. Romont est notre siège. Les autres pages de zones présentent les bâtiments "
                "et les règles de chaque canton. Notre adresse ne dit pas où nous pouvons intervenir : "
                "pour le savoir, appelez-nous.",
            ),
            (
                "Quelle loi s'applique pour une maison à Romont ?",
                "La loi fribourgeoise du 9 juin 2000, appliquée par le SdE. Nous ne présentons "
                "ici aucun règlement communal sur l'énergie.",
            ),
            (
                "Peut-on passer au siège sans rendez-vous ?",
                f"Notre adresse légale est {ADDRESS_FULL}. Nos horaires : {HOURS}. "
                "Cette page ne prévoit pas d'accueil sans rendez-vous.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["fribourg", "vaud", "neuchatel"],
        hero_sub=f"Notre siège est à Romont, sous la loi fribourgeoise. Appelez-nous au {PHONE_DISP}.",
        local_heading="Notre siège dans la Glâne, avec les mêmes règles que le canton",
    )

    zone_page(
        "neuchatel", "Neuchâtel", "le canton de Neuchâtel",
        PAGE_TITLES["neuchatel"], META_DESCRIPTIONS["neuchatel"], ZONE_H1["neuchatel"],
        pending("Neuchâtel")
        + p(
            "Le canton de Neuchâtel a adopté sa loi sur l'énergie (LCEn) le 1<sup>er</sup> septembre 2020. "
            "Son règlement d'exécution (RELCEn) date du 17 mars 2021. Le service de l'énergie et de "
            "l'environnement (SENE) applique la loi. Sauf disposition contraire, c'est aussi lui "
            "qui accorde les dérogations."
        )
        + p(
            "Le règlement prévoit deux climats de calcul. Quand la performance globale doit être "
            "justifiée, on utilise les données de la station de Neuchâtel jusqu'à 800 mètres, et "
            "celles de La Chaux-de-Fonds au-dessus. Un "
            '<a href="/chauffage/">chauffage</a> que le chauffagiste a calculé pour le littoral ne convient donc pas pour un bâtiment des Montagnes. Cette règle figure à l\'article 16 du RELCEn. Sur les '
            "pages Vaud et Valais, l'altitude compte aussi, mais aucun règlement n'y désigne deux stations."
        )
        + p(
            "Les bâtiments ajoutent une deuxième contrainte. Depuis 2009, La Chaux-de-Fonds et "
            "Le Locle sont inscrits au patrimoine mondial de l'UNESCO pour leur "
            '<a href="https://www.ne.ch/themes/culture-et-patrimoine/decouvrir-le-patrimoine-cantonal-et-unesco/patrimoine-mondial-de-lunesco" '
            'target="_blank" rel="noopener noreferrer">urbanisme horloger</a> : un plan en damier, '
            "des logements et des ateliers conçus pour la lumière. Une unité extérieure, une grille de "
            '<a href="/ventilation/">ventilation</a> ou un groupe de '
            '<a href="/climatisation/">climatisation</a> visible doit aussi respecter ce patrimoine '
            "protégé. Sur le littoral, la ville borde le lac et les immeubles sont plus ordinaires. "
            "Pour savoir si nous intervenons dans votre commune, appelez-nous. Le SENE présente ses "
            'missions sur <a href="https://www.ne.ch/autorites/ddte/sene" '
            'target="_blank" rel="noopener noreferrer">sa page officielle</a>.'
        )
        + p(
            "Les colonnes d'eau d'un immeuble du littoral ou d'un atelier des montagnes sont sur "
            'la page <a href="/sanitaire/">sanitaire</a>. Une installation arrêtée se signale via le '
            '<a href="/depannage-sav/">dépannage</a>, en précisant si le bâtiment est sous ou au-dessus de 800 mètres.'
        )
        + subsidy(
            "Le SENE soutient les énergies renouvelables et traite les dérogations à la LCEn. "
            "Nous n'indiquons pas les montants des aides ici. Demandez-les au service, "
            "rue du Tombet 24 à Peseux."
        ),
        [
            (
                "Pourquoi le règlement neuchâtelois cite-t-il deux stations météo ?",
                "Pour la performance globale, l'article 16 du RELCEn impose les données de Neuchâtel "
                "jusqu'à 800 mètres, et celles de La Chaux-de-Fonds au-dessus. Le calcul change avec "
                "l'altitude : c'est la règle, pas un choix de notre part.",
            ),
            (
                "L'inscription à l'UNESCO interdit-elle les installations techniques ?",
                "Non. L'inscription de 2009 protège l'urbanisme horloger de La Chaux-de-Fonds et du Locle. "
                "Elle ne remplace pas la LCEn. En revanche, l'aspect des équipements en façade ou en toiture "
                "doit respecter ce patrimoine. Cela se règle au cas par cas dans le permis de construire. "
                "Il n'y a pas d'interdiction générale.",
            ),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["vaud", "fribourg", "geneve"],
        hero_sub=f"Le littoral, les Montagnes et la LCEn. Appelez-nous au {PHONE_DISP}.",
        local_heading="Le littoral et les Montagnes, deux stations climatiques",
    )
def legal_identity_block():
    return f"""<dl class="legal-meta">
  <div><dt>Raison sociale</dt><dd>{COMPANY_NAME}</dd></div>
  <div><dt>Forme juridique</dt><dd>Société à responsabilité limitée (Sàrl)</dd></div>
  <div><dt>Siège social</dt><dd>{ADDRESS_FULL}, Suisse</dd></div>
  <div><dt>Numéro IDE (UID)</dt><dd>{COMPANY_UID}</dd></div>
  <div><dt>Responsable de publication</dt><dd>{PUBLICATION_MANAGER}</dd></div>
  <div><dt>Téléphone</dt><dd><a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a></dd></div>
  <div><dt>Email</dt><dd><a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a></dd></div>
</dl>"""


def build_legal_pages():
    mentions_body = f"""
{page_hero("Informations légales", "Mentions légales", f"Informations relatives à l'éditeur du site {SITE.replace('https://', '')} et aux conditions d'utilisation.", show_ctas=False)}
<section class="content-section">
  <div class="container prose-block">
    <h2 class="section-title">Éditeur du site</h2>
    {legal_identity_block()}
    <h3>Hébergement</h3>
    <p>Ce site est hébergé par {HOST_NAME}, {HOST_ADDRESS}.</p>
    <h3 id="propriete-intellectuelle">Propriété intellectuelle</h3>
    <p>L'ensemble des contenus présents sur ce site (textes, images, graphismes, logo, structure) est la propriété de {COMPANY_NAME} ou de ses partenaires, sauf mention contraire. Toute reproduction, représentation ou diffusion, totale ou partielle, sans autorisation écrite préalable est interdite.</p>
    <p>Les photographies de réalisations publiées sur ce site sont protégées par le droit d'auteur ({IMAGE_COPYRIGHT_NOTICE}). Crédit photo : {COMPANY_NAME}. Pour demander une autorisation d'utilisation ou obtenir une licence, <a href="{IMAGE_ACQUIRE_LICENSE_URL}">contactez-nous</a>.</p>
    <h3>Limitation de responsabilité</h3>
    <p>{COMPANY_NAME} s'efforce d'assurer l'exactitude des informations publiées sur ce site. Toutefois, elle ne peut garantir l'absence d'erreurs ou d'omissions et décline toute responsabilité pour les dommages directs ou indirects résultant de l'accès ou de l'utilisation du site.</p>
    <p>Les informations techniques et commerciales ne constituent pas une offre contractuelle. Seul un devis ou un contrat signé fait foi.</p>
    <h3>Liens hypertextes</h3>
    <p>Le site peut contenir des liens vers des sites tiers. {COMPANY_NAME} n'exerce aucun contrôle sur ces sites et décline toute responsabilité quant à leur contenu.</p>
    <h3>Droit applicable</h3>
    <p>Le présent site et les présentes mentions légales sont soumis au droit suisse. Le for juridique est celui du siège de l'entreprise, sous réserve des dispositions légales impératives.</p>
    <h3>Conception du site</h3>
    <p>Site, développement et référencement : {site_dev_credit_link()}.</p>
    <p style="margin-top:28px;"><a href="/politique-confidentialite/" class="text-link">Politique de confidentialité</a></p>
  </div>
</section>"""
    mentions_title = f"Mentions légales | {COMPANY_NAME}"
    mentions_desc = META_DESCRIPTIONS["mentions-legales"]
    mentions_url = SITE + "/mentions-legales/"
    mentions_crumbs = [("Accueil", "/"), ("Mentions légales", "/mentions-legales/")]
    mentions_graph = base_graph(mentions_title, mentions_desc, mentions_url, mentions_crumbs)
    write_page(["mentions-legales", "index.html"], page_shell(mentions_title, mentions_desc, mentions_url, mentions_graph, mentions_body, mentions_crumbs))

    ga4_note = (
        f"Ce site peut utiliser Google Analytics 4 (ID de mesure : {GA4_MEASUREMENT_ID}) pour mesurer l'audience. "
        "Le script n'est chargé qu'après votre acceptation via le bandeau cookies. "
        "Google peut traiter des données techniques (adresse IP anonymisée, pages consultées, type d'appareil, navigateur). "
        "Pour en savoir plus : <a href=\"https://policies.google.com/privacy\" target=\"_blank\" rel=\"noopener noreferrer\">politique de confidentialité de Google</a>."
        if GA4_MEASUREMENT_ID else
        "Ce site ne dispose actuellement d'aucun outil de mesure d'audience tiers activé."
    )
    privacy_body = f"""
{page_hero("Protection des données", "Politique de confidentialité", f"Comment {COMPANY_NAME} traite les données personnelles collectées via ce site, conformément à la loi suisse sur la protection des données (nLPD).", show_ctas=False)}
<section class="content-section">
  <div class="container prose-block">
    <h2 class="section-title">Responsable du traitement</h2>
    {legal_identity_block()}
    <h3>Données collectées</h3>
    <p>Nous pouvons traiter les catégories de données suivantes :</p>
    <ul class="bullet-list">
      <li><strong>Formulaire de contact</strong> : nom, téléphone, adresse email, canton/commune, type de besoin et message que vous nous transmettez volontairement.</li>
      <li><strong>Données de navigation</strong> : pages consultées, durée de visite, type d'appareil et navigateur, dans le cadre de la mesure d'audience si activée.</li>
      <li><strong>Données techniques</strong> : journaux serveur et cookies strictement nécessaires au fonctionnement du site.</li>
    </ul>
    <h3>Finalités du traitement</h3>
    <p>Les données sont traitées pour : répondre à vos demandes de contact ou de devis, assurer le suivi commercial, améliorer le site et mesurer son audience, et garantir la sécurité technique du site.</p>
    <h3>Base légale</h3>
    <p>Le traitement repose sur l'exécution de mesures précontractuelles à votre demande (formulaire de contact), sur l'intérêt légitime de {COMPANY_NAME} à assurer la sécurité et le bon fonctionnement du site, et sur votre consentement lorsque la loi l'exige (notamment pour certains cookies de mesure).</p>
    <h3>Destinataires et sous-traitants</h3>
    <p>Les données peuvent être accessibles aux collaborateurs habilités de {COMPANY_NAME}, ainsi qu'à nos prestataires techniques dans la mesure nécessaire :</p>
    <ul class="bullet-list">
      <li><strong>{HOST_NAME}</strong> : hébergement du site ({HOST_ADDRESS}).</li>
      <li><strong>FormSubmit</strong> : transmission des messages du formulaire vers {EMAIL}.</li>
      {"<li><strong>Google LLC</strong> : mesure d'audience via Google Analytics 4.</li>" if GA4_MEASUREMENT_ID else ""}
      <li><strong>Microsoft Clarity</strong> : mesure d'audience (pages consultées, clics, défilement). <a href="https://privacy.microsoft.com/privacystatement" target="_blank" rel="noopener noreferrer">Politique de confidentialité de Microsoft</a>.</li>
    </ul>
    <h3>Durée de conservation</h3>
    <p>Les demandes de contact sont conservées le temps nécessaire au traitement de votre demande et au suivi commercial, puis archivées ou supprimées selon les obligations légales applicables. Les données de mesure d'audience sont conservées selon les paramètres configurés dans l'outil concerné.</p>
    <h3>Cookies et mesure d'audience</h3>
    <p>{ga4_note}</p>
    <p>Microsoft Clarity est chargé sur chaque page pour comprendre comment le site est utilisé (pages vues, clics, défilement). Microsoft peut déposer des cookies de mesure à cette fin.</p>
    <p>Vous pouvez limiter le dépôt de cookies via les paramètres de votre navigateur. La désactivation de certains cookies peut affecter le fonctionnement du site.</p>
    <h3>Vos droits</h3>
    <p>Conformément à la nLPD, vous disposez notamment d'un droit d'accès, de rectification et, le cas échéant, d'effacement de vos données personnelles, ainsi que du droit de vous opposer à certains traitements ou de demander leur limitation.</p>
    <p>Pour exercer vos droits, contactez-nous à <a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a> ou par téléphone au <a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a>. Vous pouvez également saisir le Préposé fédéral à la protection des données et à la transparence (PFPDT) en cas de litige.</p>
    <h3>Sécurité</h3>
    <p>Nous mettons en œuvre des mesures techniques et organisationnelles appropriées pour protéger vos données contre l'accès non autorisé, la perte ou la divulgation.</p>
    <h3>Modifications</h3>
    <p>Cette politique peut être mise à jour pour refléter l'évolution du site ou de la réglementation. La version en vigueur est celle publiée sur cette page.</p>
    <p style="margin-top:28px;"><a href="/mentions-legales/" class="text-link">Mentions légales</a></p>
  </div>
</section>"""
    privacy_title = f"Politique de confidentialité | {COMPANY_NAME}"
    privacy_desc = META_DESCRIPTIONS["politique-confidentialite"]
    privacy_url = SITE + "/politique-confidentialite/"
    privacy_crumbs = [("Accueil", "/"), ("Politique de confidentialité", "/politique-confidentialite/")]
    privacy_graph = base_graph(privacy_title, privacy_desc, privacy_url, privacy_crumbs)
    write_page(["politique-confidentialite", "index.html"], page_shell(privacy_title, privacy_desc, privacy_url, privacy_graph, privacy_body, privacy_crumbs))


def canonical_url(path):
    """URL absolue canonique avec slash final."""
    if path == "/":
        return SITE + "/"
    return SITE + path if path.endswith("/") else SITE + path + "/"


def build_legacy_redirect_stubs():
    """Pages de secours pour GitHub Pages (pas de 301 HTTP natif)."""
    for old_name, new_path in LEGACY_REDIRECTS.items():
        target = canonical_url(new_path)
        content = f"""<!DOCTYPE html>
<html lang="fr-CH">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta http-equiv="refresh" content="0;url={target}">
  <link rel="canonical" href="{target}">
  <meta name="robots" content="noindex, nofollow">
  <title>Redirection permanente…</title>
  <script>location.replace("{target}");</script>
</head>
<body><p>Redirection vers <a href="{target}">{target}</a>.</p></body>
</html>"""
        (ROOT / old_name).write_text(content, encoding="utf-8")


def build_redirects_file():
    """Vraies redirections HTTP 301 (Cloudflare Pages, Netlify)."""
    lines = [
        "# Généré par build_site.py — redirections 301 côté serveur",
        "",
        "http://sopjanitech.ch/* https://sopjanitech.ch/:splat 301",
        "http://www.sopjanitech.ch/* https://sopjanitech.ch/:splat 301",
        "/index.html / 301",
    ]
    for old_name, new_path in LEGACY_REDIRECTS.items():
        lines.append(f"/{old_name} {new_path} 301")
    lines.append(f"https://www.sopjanitech.ch/* {SITE}/:splat 301")
    (ROOT / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_nojekyll():
    """Évite que Jekyll ignore des fichiers/dossiers (ex. _redirects)."""
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")


def build_cloudflare_worker():
    """Worker Cloudflare : redirections 301 + masquage des URLs junk (404) + noindex fichiers vérif."""
    redirects = {f"/{old_name}": new_path for old_name, new_path in LEGACY_REDIRECTS.items()}
    redirects_js = json.dumps(redirects, indent=2, ensure_ascii=False)
    block_exact_js = json.dumps(list(WORKER_BLOCK_EXACT), ensure_ascii=False)
    block_prefixes_js = json.dumps(list(WORKER_BLOCK_PREFIXES), ensure_ascii=False)
    verify_js = json.dumps(list(VERIFICATION_TXT_PATHS), ensure_ascii=False)
    content = f"""/**
 * Redirections HTTP 301 + SEO junk URLs — généré par build_site.py
 * Déploiement : push sur main (workflow) ou npx wrangler deploy
 * Prérequis : domaine sopjanitech.ch géré par Cloudflare (DNS proxy activé).
 */
const REDIRECTS = {redirects_js};
const BLOCK_EXACT = new Set({block_exact_js});
const BLOCK_PREFIXES = {block_prefixes_js};
const VERIFICATION_TXT = new Set({verify_js});
const APEX_HOST = "sopjanitech.ch";

function needsTrailingSlash(pathname) {{
  if (pathname === "/" || pathname.endsWith("/")) return false;
  const last = pathname.split("/").pop() || "";
  return !last.includes(".");
}}

function isBlocked(pathname) {{
  if (BLOCK_EXACT.has(pathname)) return true;
  return BLOCK_PREFIXES.some((p) => pathname === p.slice(0, -1) || pathname.startsWith(p));
}}

async function branded404(request, url) {{
  const res = await fetch(new URL("/404.html", url.origin), request);
  const headers = new Headers(res.headers);
  headers.set("Cache-Control", "public, max-age=300");
  headers.set("X-Robots-Tag", "noindex, nofollow");
  return new Response(res.body, {{ status: 404, statusText: "Not Found", headers }});
}}

export default {{
  async fetch(request) {{
    const url = new URL(request.url);
    let changed = false;
    // Un seul hop : http+www → https://apex (évite http://www → https://www → apex)
    if (url.protocol === "http:") {{
      url.protocol = "https:";
      changed = true;
    }}
    if (url.hostname === `www.${{APEX_HOST}}`) {{
      url.hostname = APEX_HOST;
      changed = true;
    }}
    if (changed) {{
      return Response.redirect(url.toString(), 301);
    }}
    if (url.pathname === "/index.html") {{
      return Response.redirect(`${{url.origin}}/`, 301);
    }}
    const dest = REDIRECTS[url.pathname];
    if (dest) {{
      return Response.redirect(`${{url.origin}}${{dest}}`, 301);
    }}
    if (isBlocked(url.pathname)) {{
      return branded404(request, url);
    }}
    if (needsTrailingSlash(url.pathname)) {{
      return Response.redirect(`${{url.origin}}${{url.pathname}}/`, 301);
    }}
    const originRes = await fetch(request);
    const headers = new Headers(originRes.headers);
    const cacheAsset = url.pathname.startsWith("/assets/");
    if (cacheAsset) {{
      headers.set("Cache-Control", "public, max-age=2592000");
    }}
    if (VERIFICATION_TXT.has(url.pathname)) {{
      headers.set("X-Robots-Tag", "noindex, nofollow");
    }}
    if (cacheAsset || VERIFICATION_TXT.has(url.pathname)) {{
      return new Response(originRes.body, {{
        status: originRes.status,
        statusText: originRes.statusText,
        headers,
      }});
    }}
    return originRes;
  }},
}};
"""
    (ROOT / "redirect-worker.mjs").write_text(content, encoding="utf-8")


def build_404():
    """Page 404 GitHub Pages (404.html) — minimale, noindex, sans nav site."""
    title = PAGE_TITLES["404"]
    desc = META_DESCRIPTIONS["404"]
    canonical = f"{SITE}/404.html"
    safe_title = title.replace('"', "&quot;")
    safe_desc = desc.replace('"', "&quot;")
    css_ver = int((ROOT / "css" / "main.css").stat().st_mtime)
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{canonical}#webpage",
            "url": canonical,
            "name": title,
            "description": desc,
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": f"{SITE}/#organization"},
            "inLanguage": "fr-CH",
        },
        breadcrumb_schema([("Accueil", "/"), ("Page introuvable", "/404.html")]),
    ]
    content = f"""<!DOCTYPE html>
<html lang="fr-CH">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="noindex, follow">
  <meta name="geo.region" content="CH-FR">
  <meta name="geo.placename" content="Suisse romande">
  <meta name="geo.position" content="46.6917;6.9119">
  <meta name="ICBM" content="46.6917, 6.9119">
  <meta name="theme-color" content="{THEME_COLOR}">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="{FAVICON_SVG}" type="image/svg+xml">
  <link rel="icon" href="{FAVICON_PATH}" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="{APPLE_TOUCH_ICON}" sizes="180x180">
{gsc_verification_meta()}  <meta property="og:type" content="website">
  <meta property="og:locale" content="fr_CH">
  <meta property="og:title" content="{safe_title}">
  <meta property="og:description" content="{safe_desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="{COMPANY_NAME}">
  <meta property="og:image" content="{OG_IMAGE}">
  <meta property="og:image:secure_url" content="{OG_IMAGE}">
  <meta property="og:image:type" content="{OG_IMAGE_TYPE}">
  <meta property="og:image:width" content="{OG_IMAGE_WIDTH}">
  <meta property="og:image:height" content="{OG_IMAGE_HEIGHT}">
  <meta property="og:image:alt" content="{COMPANY_NAME} — Chauffage, ventilation, climatisation et sanitaire en Suisse romande">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{safe_title}">
  <meta name="twitter:description" content="{safe_desc}">
  <meta name="twitter:image" content="{OG_IMAGE}">
  <meta name="twitter:image:alt" content="{COMPANY_NAME} — CVCS Suisse romande">
{FONT_PRELOADS}  <link rel="stylesheet" href="/css/main.css?v={css_ver}">
{clarity_head()}{analytics_head()}
  <script type="application/ld+json">{schema_json(graph)}</script>
</head>
<body class="page-404">
  <a class="page-404__logo" href="/">
    <img src="{LOGO_HEADER}" alt="{COMPANY_NAME}" width="160" height="48" loading="eager" decoding="async">
  </a>
  <main class="page-404__main" aria-labelledby="page-h1">
    <p class="page-404__code" aria-hidden="true">404</p>
    <h1 id="page-h1" class="page-404__title">404 - Mauvais tuyau</h1>
    <p class="page-404__sub">Cette adresse ne mène nulle part. Pour le chauffage, la ventilation, la climatisation, le sanitaire ou un réseau sprinkler, revenez à l'accueil.</p>
    <div class="page-404__ctas">
      <a href="/" class="btn page-404__btn page-404__btn--primary">Retourner à l'accueil</a>
      <a href="/contact/" class="btn page-404__btn page-404__btn--secondary track-devis">Demander une intervention CVCS / Sprinkler</a>
    </div>
  </main>
{footer()}
{cookie_banner()}
<script src="/js/main.js" defer></script>
</body>
</html>
"""
    write_page(["404.html"], content)


def build_sitemap():
    today = date.today().isoformat()
    # Preserve lastmod for URLs already listed (avoid date-only noise on regenerate).
    sitemap_path = ROOT / "sitemap.xml"
    existing_lastmod = {}
    if sitemap_path.exists():
        existing_lastmod = dict(
            re.findall(r"<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>", sitemap_path.read_text(encoding="utf-8"))
        )
    entries = [
        ("/", "weekly", "1.0"),
        ("/contact/", "monthly", "0.9"),
        ("/prestations/", "monthly", "0.9"),
        ("/zones-intervention/", "monthly", "0.9"),
        ("/a-propos/", "monthly", "0.8"),
        ("/realisations/", "monthly", "0.8"),
        ("/plan-du-site/", "monthly", "0.5"),
        ("/mentions-legales/", "yearly", "0.3"),
        ("/politique-confidentialite/", "yearly", "0.3"),
    ]
    entries += [(f"/{s}/", "monthly", "0.8") for s, _, _ in SERVICES]
    entries += [(f"/{z}/", "monthly", "0.8") for z, _, _ in ZONES]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, freq, priority in entries:
        loc = f"{SITE}{path}"
        lastmod = existing_lastmod.get(loc, today)
        lines.append(f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod><changefreq>{freq}</changefreq><priority>{priority}</priority></url>")
    lines.append("</urlset>")
    sitemap_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_robots():
    lines = [
        "User-agent: *",
        "Allow: /",
    ]
    for path in JUNK_DISALLOW_PATHS:
        lines.append(f"Disallow: {path}")
    lines.append(f"Sitemap: {SITE}/sitemap.xml")
    lines.append("")
    (ROOT / "robots.txt").write_text("\n".join(lines), encoding="utf-8")


def build_realisations():
    def collect_images(cat):
        imgs = REALISATIONS_BY_CAT.get(cat, [])
        return imgs

    def cat_block(cat, label):
        imgs = collect_images(cat)
        if not imgs:
            return ""
        carousel = magnetic_carousel_html(imgs, label)
        return f"""<div class="realisations-cat" id="real-{cat}-block">
  <span class="label">{label}</span>
  <div class="rule"></div>
  <h2 class="section-title" id="real-{cat}">{label}</h2>
  <p class="section-lead">Survolez ou touchez une photo pour l'agrandir. Faites défiler pour voir la suite.</p>
  {carousel}
</div>"""

    def duo_section(left, right, aria_label, alt=False):
        left_block = cat_block(*left) if left else ""
        right_block = cat_block(*right) if right else ""
        if not left_block and not right_block:
            return ""
        alt_cls = " alt" if alt else ""
        return f"""<section class="content-section magnetic-section realisations-duo-section{alt_cls}" aria-label="{aria_label}">
  <div class="container realisations-duo">
    {left_block}
    {right_block}
  </div>
</section>
"""

    image_objects = []
    for cat in ("chauffage", "ventilation", "sanitaire", "sprinkler"):
        for fn, w, h, alt, cap in collect_images(cat):
            image_objects.append(image_object_ld(fn, w, h, alt, cap))

    duo_hvac = duo_section(
        ("chauffage", "Chauffage"),
        ("ventilation", "Ventilation"),
        "Chauffage et ventilation",
    )
    duo_san_spr = duo_section(
        ("sanitaire", "Sanitaire"),
        ("sprinkler", "Sprinkler"),
        "Sanitaire et sprinkler",
        alt=True,
    )

    body = f"""
{page_hero(
        "Réalisations",
        "Nos réalisations CVCS et sprinkler",
        "Photos de chantiers. Le lieu n'est écrit que s'il figure sur la légende d'origine.",
        image=hero_image_for("realisations"),
    )}
<section class="content-section home-cases" id="cas-chantiers" aria-labelledby="cases-h2">
  <div class="container">
    <h2 class="section-title" id="cases-h2">Cas chantiers</h2>
    <p class="section-lead">Sprinkler, ventilation, sanitaire, tuyauterie de chauffage préparée en atelier.</p>
    {case_studies_grid(CASE_STUDIES, heading="h3")}
  </div>
</section>
{duo_hvac}
{duo_san_spr}
<p class="gallery-legal-note container"><a href="{IMAGE_LICENSE_URL}">Droits et utilisation des images</a> · {IMAGE_COPYRIGHT_NOTICE}</p>
{trust_strip()}
{cta_band()}"""
    crumbs = [("Accueil", "/"), ("Réalisations", "/realisations/")]
    title = PAGE_TITLES.get("realisations", f"Réalisations CVCS, sprinkler et sanitaire | {COMPANY_NAME}")
    desc = META_DESCRIPTIONS.get("realisations", f"Réalisations de {COMPANY_NAME} en Suisse romande : installations sprinkler, ventilation et tuyauterie sanitaire. Photos de chantiers réels.")
    gallery_schema = {
        "@type": "ImageGallery",
        "name": f"Réalisations {COMPANY_NAME}",
        "url": SITE + "/realisations/",
        "image": image_objects,
    }
    graph = base_graph(title, desc, SITE + "/realisations/", crumbs, extra=[gallery_schema])
    write_page(["realisations", "index.html"], page_shell(title, desc, SITE + "/realisations/", graph, body, crumbs))


def build_sitemap_page():
    sections = [
        ("Navigation", [("/", "Accueil"), ("/a-propos/", "À propos"), ("/realisations/", "Réalisations"), ("/contact/", "Contact"), ("/plan-du-site/", "Plan du site")]),
        ("Prestations", [(f"/{s}/", n) for s, n, _ in SERVICES] + [("/prestations/", "Toutes les prestations")]),
        ("Zones d'intervention", [(f"/{z}/", n) for z, n, _ in ZONES] + [("/zones-intervention/", "Toutes les zones")]),
        ("Informations légales", [("/mentions-legales/", "Mentions légales"), ("/politique-confidentialite/", "Politique de confidentialité")]),
    ]
    blocks = ""
    all_links = []
    for sec_title, links in sections:
        items = "".join(f'<li><a href="{u}">{l}</a></li>' for u, l in links)
        blocks += f'<div class="sitemap-section"><h2 class="section-title">{sec_title}</h2><ul class="sitemap-list">{items}</ul></div>'
        all_links.extend(links)
    body = f"""
{page_hero("Navigation", "Plan du site", f"Accès direct à toutes les pages de {COMPANY_NAME} : prestations, zones d'intervention et informations de contact.", show_ctas=False)}
<section class="content-section">
  <div class="container sitemap-grid">{blocks}</div>
</section>"""
    crumbs = [("Accueil", "/"), ("Plan du site", "/plan-du-site/")]
    title = PAGE_TITLES["plan-du-site"]
    desc = META_DESCRIPTIONS["plan-du-site"]
    item_list = {
        "@type": "ItemList",
        "name": "Plan du site",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": label, "url": SITE + path}
            for i, (path, label) in enumerate(all_links)
        ],
    }
    graph = base_graph(title, desc, SITE + "/plan-du-site/", crumbs, extra=item_list)
    write_page(["plan-du-site", "index.html"], page_shell(title, desc, SITE + "/plan-du-site/", graph, body, crumbs))


def build_js():
    ga4_js = ""
    if GA4_MEASUREMENT_ID:
        ga4_js = f"""
const GA4_ID = '{GA4_MEASUREMENT_ID}';
let ga4Loaded = false;

function hasCookieConsent() {{
  try {{ return localStorage.getItem(COOKIE_CONSENT_KEY) === '1'; }} catch (e) {{ return false; }}
}}

function loadGA4() {{
  if (!GA4_ID || ga4Loaded) return;
  ga4Loaded = true;
  const link = document.createElement('link');
  link.rel = 'preconnect';
  link.href = 'https://www.googletagmanager.com';
  document.head.appendChild(link);
  const s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
  document.head.appendChild(s);
  s.onload = () => {{
    gtag('js', new Date());
    gtag('config', GA4_ID, {{
      anonymize_ip: true,
      cookie_flags: 'SameSite=None;Secure',
      send_page_view: true
    }});
  }};
}}
"""
    else:
        ga4_js = """
function hasCookieConsent() {
  try { return localStorage.getItem(COOKIE_CONSENT_KEY) === '1'; } catch (e) { return false; }
}
function loadGA4() {}
"""

    js_head = """const COOKIE_CONSENT_KEY = 'sopjanitech_cookie_consent';
const cookieBanner = document.getElementById('cookieBanner');
const cookieAccept = document.getElementById('cookieAccept');
const cookieRefuse = document.getElementById('cookieRefuse');
const CLARITY_ID = '%s';
let clarityLoaded = false;
function loadClarity() {
  if (!CLARITY_ID || clarityLoaded) return;
  clarityLoaded = true;
  (function(c,l,a,r,i,t,y){
    c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
  })(window, document, "clarity", "script", CLARITY_ID);
}
""" % CLARITY_PROJECT_ID
    js_cookie = """
function cookieChoiceMade() {
  try { return localStorage.getItem(COOKIE_CONSENT_KEY) !== null; } catch (e) { return false; }
}

function syncCookiePadding() {
  if (!cookieBanner || cookieBanner.hidden) { document.body.style.paddingBottom = ''; return; }
  if (window.matchMedia('(max-width: 767px)').matches) {
    document.body.style.paddingBottom = cookieBanner.offsetHeight + 'px';
  } else {
    document.body.style.paddingBottom = '';
  }
}

function initCookieBanner() {
  if (!cookieBanner) return;
  if (cookieChoiceMade()) return;
  document.body.classList.add('cookie-pending');
  cookieBanner.hidden = false;
  syncCookiePadding();
  window.addEventListener('resize', syncCookiePadding);
  if (cookieRefuse) {
    cookieBanner.classList.add('cookie-banner--quiet');
    cookieRefuse.focus({ preventScroll: true });
    document.addEventListener('keydown', function unquiet() {
      cookieBanner.classList.remove('cookie-banner--quiet');
      document.removeEventListener('keydown', unquiet);
    });
  }
}

function closeCookieBanner(value) {
  try { localStorage.setItem(COOKIE_CONSENT_KEY, value); } catch (e) {}
  if (cookieBanner) cookieBanner.hidden = true;
  document.body.classList.remove('cookie-pending');
  window.removeEventListener('resize', syncCookiePadding);
  document.body.style.paddingBottom = '';
}

function acceptCookies() {
  closeCookieBanner('1');
  loadGA4();
  loadClarity();
}

if (cookieAccept) cookieAccept.addEventListener('click', acceptCookies);
if (cookieRefuse) cookieRefuse.addEventListener('click', () => closeCookieBanner('0'));
initCookieBanner();
if (hasCookieConsent()) { loadGA4(); loadClarity(); }
"""
    js_tail = """
const burger = document.getElementById('burger');
const mobileNav = document.getElementById('mobileNav');
const mobileNavOverlay = document.getElementById('mobileNavOverlay');
const mobileNavClose = document.getElementById('mobileNavClose');
let mobileNavScrollY = 0;

function lockPageScroll() {
  mobileNavScrollY = window.scrollY || window.pageYOffset || 0;
  document.documentElement.classList.add('nav-open');
  document.body.classList.add('nav-open');
  document.body.style.position = 'fixed';
  document.body.style.top = `-${mobileNavScrollY}px`;
  document.body.style.left = '0';
  document.body.style.right = '0';
  document.body.style.width = '100%';
}

function unlockPageScroll() {
  document.documentElement.classList.remove('nav-open');
  document.body.classList.remove('nav-open');
  document.body.style.position = '';
  document.body.style.top = '';
  document.body.style.left = '';
  document.body.style.right = '';
  document.body.style.width = '';
  window.scrollTo(0, mobileNavScrollY);
}

function setMobileNav(open) {
  if (!mobileNav || !burger) return;
  mobileNav.classList.toggle('open', open);
  burger.classList.toggle('open', open);
  burger.setAttribute('aria-expanded', open);
  burger.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
  mobileNav.setAttribute('aria-hidden', String(!open));
  if (open) {
    lockPageScroll();
  } else {
    unlockPageScroll();
  }
  if (mobileNavOverlay) {
    mobileNavOverlay.hidden = !open;
  }
}

function closeMobileNav() {
  setMobileNav(false);
}

if (burger && mobileNav) {
  burger.addEventListener('click', () => {
    setMobileNav(!mobileNav.classList.contains('open'));
  });
  if (mobileNavClose) {
    mobileNavClose.addEventListener('click', closeMobileNav);
  }
  mobileNav.querySelectorAll('a').forEach(a => {
    a.addEventListener('click', closeMobileNav);
  });
  if (mobileNavOverlay) {
    mobileNavOverlay.addEventListener('click', closeMobileNav);
  }
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && mobileNav.classList.contains('open')) closeMobileNav();
  });
}

function initMobileStickyBar() {
  const bar = document.getElementById('mobileStickyBar');
  if (!bar) return;
  const mq = window.matchMedia('(max-width: 639px)');
  const anchors = document.querySelectorAll('.cta-band, .site-footer');
  if (!anchors.length) return;
  const visible = new Map();
  anchors.forEach(el => visible.set(el, false));
  const sync = () => {
    if (!mq.matches) {
      bar.classList.remove('is-retracted');
      return;
    }
    const hide = Array.from(visible.values()).some(Boolean);
    bar.classList.toggle('is-retracted', hide);
  };
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      visible.set(entry.target, entry.isIntersecting);
    });
    sync();
  }, { threshold: 0, rootMargin: '0px' });
  anchors.forEach(el => observer.observe(el));
  mq.addEventListener('change', sync);
  sync();
}
initMobileStickyBar();

function closeNavDropdowns() {
  document.querySelectorAll('.nav-item.is-open').forEach(item => {
    item.classList.remove('is-open');
    item.querySelector('.nav-trigger')?.setAttribute('aria-expanded', 'false');
  });
}
document.querySelectorAll('.nav-item').forEach(item => {
  const trigger = item.querySelector('.nav-trigger');
  const submenu = item.querySelector('.nav-submenu');
  if (!trigger || !submenu) return;
  trigger.addEventListener('click', e => {
    e.stopPropagation();
    const isOpen = item.classList.contains('is-open');
    closeNavDropdowns();
    if (!isOpen) {
      item.classList.add('is-open');
      trigger.setAttribute('aria-expanded', 'true');
    }
  });
  submenu.addEventListener('click', e => e.stopPropagation());
});
document.addEventListener('click', closeNavDropdowns);
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeNavDropdowns(); });
document.querySelectorAll('.mobile-nav-toggle').forEach(btn => {
  btn.addEventListener('click', () => {
    const group = btn.closest('.mobile-nav-group');
    if (!group) return;
    const willOpen = !group.classList.contains('is-open');
    document.querySelectorAll('.mobile-nav-group.is-open').forEach(openGroup => {
      if (openGroup === group) return;
      openGroup.classList.remove('is-open');
      openGroup.querySelector('.mobile-nav-toggle')?.setAttribute('aria-expanded', 'false');
    });
    group.classList.toggle('is-open', willOpen);
    btn.setAttribute('aria-expanded', willOpen);
  });
});
document.querySelectorAll('.faq-q').forEach(btn => {
  btn.addEventListener('click', () => {
    const answer = btn.nextElementSibling;
    const isActive = btn.classList.contains('active');
    document.querySelectorAll('.faq-q').forEach(b => {
      b.classList.remove('active');
      b.setAttribute('aria-expanded', 'false');
      b.nextElementSibling.classList.remove('open');
    });
    if (!isActive) {
      btn.classList.add('active');
      btn.setAttribute('aria-expanded', 'true');
      answer.classList.add('open');
    }
  });
});
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
});
function trackEvent(name, params) {
  if (typeof gtag === 'function') gtag('event', name, params || {});
}
document.querySelectorAll('.track-phone').forEach(el => {
  el.addEventListener('click', () => {
    trackEvent('contact', { method: 'phone', event_category: 'contact' });
    trackEvent('click_phone', { event_category: 'contact', event_label: 'phone' });
  });
});
document.querySelectorAll('.track-email').forEach(el => {
  el.addEventListener('click', () => {
    trackEvent('contact', { method: 'email', event_category: 'contact' });
    trackEvent('click_email', { event_category: 'contact', event_label: 'email' });
  });
});
document.querySelectorAll('.track-whatsapp').forEach(el => {
  el.addEventListener('click', () => {
    trackEvent('contact', { method: 'whatsapp', event_category: 'contact' });
    trackEvent('click_whatsapp', { event_category: 'contact', event_label: 'whatsapp' });
  });
});
document.querySelectorAll('.track-devis').forEach(el => {
  el.addEventListener('click', () => {
    trackEvent('click_devis', { event_category: 'conversion', event_label: 'demande_devis' });
  });
});
document.querySelectorAll('.track-form').forEach(form => {
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const endpoint = form.getAttribute('data-form-endpoint') || form.getAttribute('action') || '';
    const feedback = form.querySelector('.form-feedback');
    const submitBtn = form.querySelector('[type="submit"]');
    trackEvent('form_submit', { event_category: 'conversion', event_label: 'contact_form' });

    if (!endpoint || endpoint === '#') {
      trackEvent('generate_lead', { method: 'contact_form', event_category: 'conversion' });
      window.location.assign('/merci/');
      return;
    }

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.setAttribute('aria-busy', 'true');
    }
    if (feedback) {
      feedback.textContent = 'Envoi en cours…';
      feedback.hidden = false;
    }

    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        body: new FormData(form),
        headers: { Accept: 'application/json' },
      });
      const data = await res.json().catch(() => ({}));
      const ok = data.success === true || data.success === 'true';
      if (!res.ok || !ok) {
        const raw = String((data && data.message) || '');
        if (/activat/i.test(raw)) {
          throw new Error('activation');
        }
        throw new Error(raw || 'send_failed');
      }
      trackEvent('generate_lead', { method: 'contact_form', event_category: 'conversion' });
      window.location.assign('/merci/');
      return;
    } catch (err) {
      if (feedback) {
        if (err && err.message === 'activation') {
          feedback.textContent = 'Le formulaire n’est pas encore activé. Ouvrez la boîte info@sopjanitech.ch (et les indésirables), cherchez l’e-mail FormSubmit « Activate Form », puis cliquez le lien. Ensuite renvoyez une demande.';
        } else {
          feedback.textContent = 'Envoi impossible pour le moment. Appelez-nous au +41\u00a079\u00a0932\u00a068\u00a062 ou écrivez à info@sopjanitech.ch.';
        }
        feedback.hidden = false;
      }
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.removeAttribute('aria-busy');
      }
    }
  });
});

/* Formulaire contact court — préremplissage ?need= + CTA urgence optionnelle */
document.querySelectorAll('.contact-form--short').forEach(form => {
  try {
    const params = new URLSearchParams(window.location.search);
    const needMap = {
      chauffage: 'Chauffage',
      ventilation: 'Ventilation',
      climatisation: 'Climatisation',
      clim: 'Climatisation',
      sanitaire: 'Sanitaire',
      depannage: 'Dépannage',
      sprinkler: 'Sprinkler / protection incendie (sous-traitance)',
    };
    const needKey = (params.get('need') || '').toLowerCase();
    if (needMap[needKey]) {
      const select = form.querySelector('select[name="need"]');
      if (select) select.value = needMap[needKey];
    }
  } catch (_) {}

  const urgentCta = form.querySelector('[data-urgent-cta]');
  const syncUrgent = () => {
    if (!urgentCta) return;
    const checked = form.querySelector('input[name="urgency"]:checked');
    urgentCta.hidden = !(checked && checked.value === 'Urgent');
  };
  form.addEventListener('change', e => {
    if (e.target && e.target.name === 'urgency') syncUrgent();
  });
  syncUrgent();
});
document.querySelectorAll('.track-google').forEach(el => {
  el.addEventListener('click', () => {
    trackEvent('click_google', { event_category: 'contact', event_label: 'google_business' });
  });
});

/* Magnetic carousel — dock-style magnify (vanilla, no React) */
(function initMagneticCarousels() {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isCoarse = window.matchMedia('(pointer: coarse)').matches;

  document.querySelectorAll('.magnetic-carousel').forEach(root => {
    const track = root.querySelector('.magnetic-carousel__track');
    const backdrop = root.querySelector('.magnetic-carousel__backdrop');
    const bars = Array.from(root.querySelectorAll('.magnetic-bar'));
    if (!track || bars.length === 0) return;

    const gap = 14;
    const influence = 220;
    const blurPx = 3;
    const openDur = 300;

    function getCollapsedSize() {
      const narrow = window.matchMedia('(max-width: 768px)').matches;
      return narrow
        ? { w: 120, h: 180, hoverW: 160, hoverH: 220 }
        : { w: 148, h: 220, hoverW: 240, hoverH: 280 };
    }

    function getOpenSize() {
      return Math.min(560, Math.floor(window.innerWidth * 0.88));
    }

    let openIndex = null;
    let closing = false;
    let factors = bars.map(() => 0);
    let target = bars.map(() => 0);
    let cur = bars.map(() => 0);
    let loopId = 0;
    let closeTimer = 0;

    function applySizes() {
      const sizes = getCollapsedSize();
      const collapsedW = sizes.w;
      const collapsedH = sizes.h;
      const hoverW = sizes.hoverW;
      const hoverH = sizes.hoverH;
      const openSize = getOpenSize();
      bars.forEach((bar, i) => {
        let w = collapsedW;
        let h = collapsedH;
        if (openIndex !== null) {
          if (i === openIndex) {
            w = openSize;
            h = openSize;
          }
        } else if (!reduceMotion && !isCoarse) {
          const f = factors[i] || 0;
          w = collapsedW + (hoverW - collapsedW) * f;
          h = collapsedH + (hoverH - collapsedH) * f;
        }
        const blurred = openIndex !== null && i !== openIndex;
        bar.style.width = w + 'px';
        bar.style.height = h + 'px';
        bar.style.filter = blurred ? 'blur(' + blurPx + 'px)' : 'none';
        bar.style.opacity = blurred ? '0.55' : '1';
        bar.style.zIndex = i === openIndex ? '3' : '2';
        bar.classList.toggle('is-open', i === openIndex);
        bar.setAttribute('aria-expanded', i === openIndex ? 'true' : 'false');
        const useTransition = openIndex !== null || closing;
        bar.style.transition = useTransition
          ? 'width ' + openDur + 'ms ease-in-out, height ' + openDur + 'ms ease-in-out, filter ' + openDur + 'ms ease-in-out, opacity ' + openDur + 'ms ease-in-out'
          : 'none';
      });
      if (backdrop) {
        backdrop.hidden = openIndex === null;
        backdrop.setAttribute('aria-hidden', openIndex === null ? 'true' : 'false');
      }
      root.classList.toggle('is-expanded', openIndex !== null);
    }

    function startLoop() {
      if (loopId || reduceMotion || isCoarse || openIndex !== null) return;
      const step = () => {
        let moving = false;
        for (let i = 0; i < cur.length; i++) {
          const d = (target[i] || 0) - cur[i];
          if (Math.abs(d) > 0.001) {
            cur[i] += d * 0.2;
            moving = true;
          } else {
            cur[i] = target[i] || 0;
          }
        }
        factors = cur.slice();
        applySizes();
        loopId = moving ? requestAnimationFrame(step) : 0;
      };
      loopId = requestAnimationFrame(step);
    }

    function setTargetFromCursor(clientX) {
      const sizes = getCollapsedSize();
      const collapsedW = sizes.w;
      const rect = track.getBoundingClientRect();
      const cx = clientX - rect.left;
      const n = bars.length;
      const totalBase = n * collapsedW + (n - 1) * gap;
      const startX = (rect.width - totalBase) / 2;
      target = bars.map((_, i) => {
        const center = startX + i * (collapsedW + gap) + collapsedW / 2;
        const dist = Math.abs(cx - center);
        const f = Math.max(0, 1 - dist / influence);
        return f * f * (3 - 2 * f);
      });
      startLoop();
    }

    function close() {
      target = bars.map(() => 0);
      cur = bars.map(() => 0);
      factors = bars.map(() => 0);
      closing = true;
      clearTimeout(closeTimer);
      closeTimer = setTimeout(() => { closing = false; applySizes(); }, openDur);
      openIndex = null;
      applySizes();
    }

    function openAt(i) {
      if (openIndex === i) {
        close();
        return;
      }
      openIndex = i;
      target = bars.map(() => 0);
      cur = bars.map(() => 0);
      factors = bars.map(() => 0);
      applySizes();
    }

    track.addEventListener('mousemove', e => {
      if (reduceMotion || isCoarse || openIndex !== null) return;
      setTargetFromCursor(e.clientX);
    });
    track.addEventListener('mouseleave', () => {
      if (openIndex !== null) return;
      target = bars.map(() => 0);
      startLoop();
    });

    bars.forEach((bar, i) => {
      bar.addEventListener('click', e => {
        e.stopPropagation();
        openAt(i);
      });
    });
    if (backdrop) backdrop.addEventListener('click', close);
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && openIndex !== null) close();
    });

    applySizes();
  });
})();
"""
    js = js_head + ga4_js + js_cookie + js_tail
    (ROOT / "js" / "main.js").write_text(js, encoding="utf-8")


def main():
    extract_css()
    build_js()
    build_home()
    build_prestations()
    build_services()
    build_zones_hub()
    build_zones()
    build_about()
    build_contact()
    build_merci()
    build_realisations()
    build_sitemap_page()
    build_legal_pages()
    build_legacy_redirect_stubs()
    build_redirects_file()
    build_cloudflare_worker()
    build_404()
    build_nojekyll()
    build_sitemap()
    build_robots()
    print("Site generated successfully.")


if __name__ == "__main__":
    main()
