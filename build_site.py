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
FORM_SUBJECT = "Demande via sopjanitech.ch"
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
# Horaires canoniques — HTML + JSON-LD (tous les jours, 07:00–17:00)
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
CVCS_ALL_PROSE = "chauffage, ventilation, climatisation, sanitaire et dépannage"

META_DESCRIPTIONS = {
    "home": "Sopjani-tech Sàrl, entreprise CVCS à Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage dans toute la Suisse romande.",
    "prestations": "Chauffage, ventilation, climatisation, sanitaire, entretien et dépannage : les prestations CVCS de Sopjani-tech Sàrl, de Romont à la Suisse romande.",
    "zones-intervention": "Sopjani-tech Sàrl intervient depuis Romont FR dans toute la Suisse romande : Fribourg, Vaud, Lausanne, Nyon, Genève, Valais et Neuchâtel. CVCS et dépannage.",
    "a-propos": "Sopjani-tech Sàrl, entreprise de chauffage, ventilation, climatisation et sanitaire à Romont (FR). Équipe mobile en Suisse romande. IDE CHE-177.567.012.",
    "contact": "Contactez Sopjani-tech Sàrl à Romont FR pour un devis ou un dépannage en chauffage, ventilation, climatisation ou sanitaire. Tél. +41 79 932 68 62.",
    "depannage-sav": "Sopjani-tech Sàrl, entreprise CVCS à Romont FR : dépannage, entretien et SAV de chauffage, ventilation, clim et sanitaire en Suisse romande.",
    "chauffage": "Sopjani-tech Sàrl, chauffagiste à Romont (FR) : pompes à chaleur air-eau et sol-eau, géothermie, remplacement de chauffage et dépannage en Suisse romande.",
    "ventilation": "Sopjani-tech Sàrl, entreprise CVCS à Romont FR : ventilation contrôlée simple ou double flux, monoblocs, gaines et équilibrage en Suisse romande.",
    "climatisation": "Sopjani-tech Sàrl, entreprise CVCS à Romont FR : climatisation split et multi-split, PAC air-air réversibles, entretien et dépannage en Suisse romande.",
    "sprinkler-protection-incendie": "Sopjani-tech Sàrl, entreprise basée à Romont FR, monte des réseaux sprinkler en sous-traitance en Suisse romande, selon les plans de l'entreprise sprinkler.",
    "sanitaire": "Sopjani-tech Sàrl, entreprise CVCS à Romont FR : eau potable, eau chaude sanitaire, évacuations, chauffe-eau et adoucisseurs, en neuf et en rénovation.",
    "geneve": "Sopjani-tech Sàrl, entreprise CVCS de Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage dans le canton de Genève.",
    "vaud": "Sopjani-tech Sàrl, entreprise CVCS de Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage dans tout le canton de Vaud.",
    "lausanne": "Sopjani-tech Sàrl, entreprise CVCS de Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage à Lausanne et environs.",
    "nyon": "Sopjani-tech Sàrl, entreprise CVCS de Romont FR : chauffage, climatisation, ventilation, sanitaire et dépannage à Nyon et sur La Côte.",
    "valais": "Sopjani-tech Sàrl, entreprise CVCS de Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage dans tout le Valais romand.",
    "fribourg": "Sopjani-tech Sàrl, entreprise CVCS basée à Romont : chauffage, ventilation, climatisation, sanitaire et dépannage dans le canton de Fribourg.",
    "romont": "Sopjani-tech Sàrl, entreprise CVCS basée Rue Pierre de Savoie 9 à Romont : chauffage, ventilation, climatisation, sanitaire et dépannage.",
    "neuchatel": "Sopjani-tech Sàrl, entreprise CVCS de Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage dans le canton de Neuchâtel.",
    "mentions-legales": "Mentions légales du site sopjanitech.ch : éditeur Sopjani-tech Sàrl, Rue Pierre de Savoie 9, 1680 Romont FR, IDE CHE-177.567.012, hébergement et droits.",
    "politique-confidentialite": "Comment Sopjani-tech Sàrl, entreprise CVCS à Romont FR, traite les données personnelles collectées sur sopjanitech.ch, conformément à la LPD suisse.",
    "plan-du-site": "Plan du site de Sopjani-tech Sàrl, entreprise CVCS à Romont FR : prestations, zones d'intervention en Suisse romande, réalisations, contact et pages légales.",
    "realisations": "Photos de chantiers de Sopjani-tech Sàrl, entreprise CVCS à Romont FR : chauffage, ventilation, sanitaire et réseaux sprinkler montés en Suisse romande.",
    "merci": "Votre demande a bien été transmise à Sopjani-tech Sàrl, entreprise CVCS à Romont FR. Pour une panne en cours, appelez directement le +41 79 932 68 62.",
    "404": "Cette page n'existe pas ou a été déplacée. Retrouvez les prestations CVCS de Sopjani-tech Sàrl, entreprise basée à Romont FR, ou appelez le +41 79 932 68 62.",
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
    "home": "Chauffage, ventilation, clim et sanitaire | Sopjani-tech",
    "a-propos": "À propos de Sopjani-tech Sàrl | Entreprise CVCS à Romont",
    "contact": "Contact, devis et dépannage CVCS | Sopjani-tech Sàrl",
    "prestations": "Prestations CVCS en Suisse romande | Sopjani-tech Sàrl",
    "zones-intervention": "Zones d'intervention | Suisse romande | Sopjani-tech Sàrl",
    "plan-du-site": "Plan du site | Sopjani-tech Sàrl",
    "chauffage": "Chauffagiste en Suisse romande | PAC, géothermie, dépannage",
    "ventilation": "Entreprise de ventilation en Suisse romande | Sopjani-tech",
    "climatisation": "Climatisation à Nyon, Lausanne & Genève | Sopjani-tech",
    "depannage-sav": "Dépannage et SAV CVCS en Suisse romande | Sopjani-tech",
    "sanitaire": "Installations sanitaires en Suisse romande | Sopjani-tech",
    "sprinkler-protection-incendie": "Montage réseaux sprinkler en sous-traitance | Sopjani-tech",
    "geneve": ZONE_PAGE_TITLES["geneve"],
    "vaud": ZONE_PAGE_TITLES["vaud"],
    "lausanne": ZONE_PAGE_TITLES["lausanne"],
    "nyon": ZONE_PAGE_TITLES["nyon"],
    "valais": ZONE_PAGE_TITLES["valais"],
    "fribourg": ZONE_PAGE_TITLES["fribourg"],
    "romont": ZONE_PAGE_TITLES["romont"],
    "neuchatel": ZONE_PAGE_TITLES["neuchatel"],
    "realisations": "Réalisations CVCS en Suisse romande | Sopjani-tech Sàrl",
    "merci": "Demande envoyée | Sopjani-tech Sàrl",
    "404": f"404 - Mauvais tuyau | {COMPANY_NAME}",
}

SERVICES = [
    ("chauffage", "Chauffage", "Pompes à chaleur, chaudières, réseaux et émetteurs : étude, pose, mise en service et entretien."),
    ("ventilation", "Ventilation", "Ventilation contrôlée simple ou double flux, monoblocs, réseaux de gaines et équilibrage des débits."),
    ("climatisation", "Climatisation", "Climatisation split et multi-split, pompes à chaleur air-air réversibles."),
    ("sanitaire", "Sanitaire", "Eau potable, eau chaude sanitaire, évacuations, chauffe-eau (boiler) et adoucisseurs."),
    ("depannage-sav", "Dépannage SAV", "Dépannage, entretien périodique et service après-vente de vos installations CVCS."),
    ("sprinkler-protection-incendie", "Sprinkler (sous-traitance)", "Montage de réseaux sprinkler en sous-traitance, selon les plans de l'entreprise sprinkler."),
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
    "description": "Entreprise de chauffage, ventilation, climatisation et sanitaire (CVCS) basée à Romont FR. Installation, entretien, SAV et dépannage dans toute la Suisse romande.",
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
    "description": "Site de Sopjani-tech Sàrl, entreprise CVCS à Romont FR : chauffage, ventilation, climatisation, sanitaire et dépannage en Suisse romande.",
    "publisher": {"@id": f"{SITE}/#organization"},
    "inLanguage": "fr-CH",
    "potentialAction": {
        "@type": "CommunicateAction",
        "name": "Demander un devis",
        "target": SITE + "/contact/",
    },
}

QUI_SOMMES_NOUS_HTML = f"""
<p>{COMPANY_NAME} est une entreprise active dans les domaines du chauffage, de la ventilation, de la climatisation, du sanitaire, du dépannage SAV et du sprinkler / protection incendie en Suisse romande. Notre siège se trouve à {ADDRESS_FULL}, dans le canton de Fribourg.</p>
<p>Nous accompagnons nos clients avec une approche simple : comprendre le besoin, proposer une solution adaptée et intervenir avec sérieux selon la nature de la demande.</p>
<p>Nous intervenons principalement à Genève, dans le canton de Vaud, à Lausanne, à Nyon, ainsi qu'en Valais et à Fribourg. Pour d'autres secteurs en Suisse romande, la possibilité d'intervention peut être étudiée selon le projet.</p>
<p>Notre activité couvre différents besoins techniques, qu'il s'agisse d'installation, de maintenance ou de dépannage. Nous accordons une attention particulière à la clarté des échanges, à la réactivité et à l'adaptation aux contraintes du terrain.</p>
<div class="cert-block" style="margin:28px 0;">
  <div class="cert-title">Nos engagements</div>
  <ul class="bullet-list">
    <li>Devis gratuit et sans engagement</li>
    <li>Un interlocuteur unique, du premier contact à la fin des travaux</li>
    <li>Échanges clairs sur la nature et le coût des travaux avant intervention</li>
    <li>Société à responsabilité limitée inscrite au registre du commerce suisse (UID {COMPANY_UID}, vérifiable sur <a href="https://www.zefix.ch" target="_blank" rel="noopener noreferrer">Zefix</a>)</li>
  </ul>
  <p style="margin-top:20px;"><a href="{GOOGLE_BUSINESS_URL}" class="text-link track-google" target="_blank" rel="noopener noreferrer">Fiche Google et avis</a></p>
</div>
<p>Vous avez une demande en {CVCS_PROSE} ou en dépannage SAV ? <a href="/contact/">Contactez-nous</a> pour échanger sur votre besoin et vérifier la disponibilité d'intervention dans votre zone.</p>
"""

HOME_ABOUT_TEASER = """
<p>Entreprise technique en Suisse romande, nous réalisons installations, maintenance et dépannage CVCS pour bâtiments résidentiels, tertiaires et industriels.</p>
<p><a href="/a-propos/" class="text-link">Présentation</a></p>
"""


def hero_side_panel():
    zone_links = "".join(f'<a class="zone-pill" href="/{z}/">{n}</a>' for z, n, _ in ZONES[:4])
    return f"""<aside class="hero-panel" aria-label="Contact et zones d'intervention">
  <div class="panel-header"><span class="panel-header-text">Où intervient Sopjani-tech Sàrl</span></div>
  <div class="panel-body">
    <div class="panel-item">
      <div>
        <div class="pi-name">Siège à {ADDRESS_LOCALITY}</div>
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
        <div class="pi-name">Zones</div>
        <div class="zone-links" style="margin-top:8px;">{zone_links}</div>
        <p class="pi-desc" style="margin-top:8px;"><a href="/zones-intervention/">Toutes les zones →</a></p>
      </div>
    </div>
  </div>
</aside>"""


def geo_presence_block(compact=False):
    zones = "".join(f'<a class="zone-pill" href="/{z}/">{n}</a>' for z, n, _ in ZONES)
    lead = (
        f"Sopjani-tech Sàrl, entreprise CVCS basée {ADDRESS_FULL}, installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire dans toute la Suisse romande, avec une équipe mobile."
        if not compact else
        "Sopjani-tech Sàrl, entreprise CVCS basée à Romont FR, intervient dans toute la Suisse romande."
    )
    return f"""<section class="geo-presence content-section{' alt' if not compact else ''}" aria-labelledby="geo-title">
  <div class="container">
    <span class="label">Proximité</span>
    <div class="rule"></div>
    <h2 class="section-title" id="geo-title">Une entreprise CVCS de Romont, active dans toute la Suisse romande</h2>
    <p class="section-lead">{lead}</p>
    <div class="zone-links">{zones}</div>
    <p style="margin-top:16px;"><a href="/contact/" class="text-link">Devis ou dépannage</a></p>
  </div>
</section>"""


def urgence_band():
    return f"""<section class="urgence-band" aria-label="Dépannage">
  <div class="container urgence-band__inner">
    <div class="urgence-band__content">
      {service_icon("depannage-sav", "urgence")}
      <div>
        <p class="urgence-band__label">Dépannage</p>
        <p class="urgence-band__text">Une panne de chauffage, de ventilation, de climatisation ou de sanitaire ? Appelez Sopjani-tech Sàrl et indiquez votre commune et ce qui est à l'arrêt.</p>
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
<p>Vous cherchez un chauffagiste à Nyon, Lausanne, Genève, Romont ou ailleurs en Suisse romande ? Nous intervenons pour l'installation, l'entretien et le dépannage — pompes à chaleur, chaudières et réseaux de chauffage.</p>
<div class="zone-links">{pills}</div>
<p style="margin-top:16px;"><a href="/climatisation/" class="text-link">Climatisation (Nyon, Lausanne, Genève)</a></p>"""


# Photos de chantiers réels (fichier, largeur, hauteur, alt SEO, catégorie, légende)
REALISATIONS = [
    ("sprinkler-poste-controle.jpg", 960, 1280, "Poste de contrôle sprinkler avec tuyauterie rouge, vannes et manomètres, monté en sous-traitance par Sopjani-tech Sàrl", "sprinkler", "Poste de contrôle sprinkler"),
    ("sprinkler-technicien-brasure.jpg", 720, 1280, "Technicien de Sopjani-tech Sàrl au travail sur une tuyauterie, sur chantier", "sprinkler", "Technicien sur chantier"),
    ("sprinkler-vanne-arret-secteur.jpg", 720, 1280, "Poste d'alarme sous eau d'un réseau sprinkler avec manomètres de contrôle, monté en sous-traitance par Sopjani-tech Sàrl", "sprinkler", "Poste d'alarme sous eau"),
    ("sprinkler-collecteur-rouges.jpg", 1280, 720, "Centrale sprinkler sous eau, tuyauterie rouge et vannes en local technique, montée en sous-traitance par Sopjani-tech Sàrl", "sprinkler", "Centrale sprinkler sous eau"),
    ("sprinkler-poste-alarme-air.jpg", 720, 1280, "Poste d'alarme sous air d'une installation sprinkler, monté en sous-traitance par Sopjani-tech Sàrl", "sprinkler", "Poste d'alarme sous air"),
    ("sprinkler-vanne-alarme-humide.jpg", 720, 1280, "Poste d'alarme sous eau avec pompe et vanne d'arrêt générale d'un réseau sprinkler, monté en sous-traitance par Sopjani-tech Sàrl", "sprinkler", "Poste d'alarme sous eau et vanne d'arrêt"),
    ("sanitaire-collecteur-galvanise.jpg", 1280, 720, "Collecteur de distribution en acier galvanisé avec raccords et vannes, posé par Sopjani-tech Sàrl", "sprinkler", "Collecteur de distribution en acier galvanisé"),
    ("ventilation-unite-hvac-gaine.jpg", 1280, 720, "Monobloc de ventilation raccordé à une gaine souple, posé par Sopjani-tech Sàrl", "ventilation", "Monobloc de ventilation"),
    ("ventilation-conduit-galvanise-chantier.jpg", 1280, 720, "Conduit de ventilation en acier galvanisé posé sur chantier par Sopjani-tech Sàrl", "ventilation", "Conduit de ventilation galvanisé"),
    ("ventilation-sanitaire-local-technique.jpg", 720, 1280, "Ventilation et pompe à chaleur en local technique, installées par Sopjani-tech Sàrl", "ventilation", "Ventilation et pompe à chaleur"),
    ("chauffage-raccordement-cad.jpg", 960, 1274, "Raccordement primaire d'un chauffage à distance à une sous-station, réalisé par Sopjani-tech Sàrl", "chauffage", "Raccordement primaire au chauffage à distance"),
    ("tuyauterie-fabrication-atelier.jpg", 720, 1280, "Assemblage de tuyauterie de chauffage préparé en atelier par Sopjani-tech Sàrl", "chauffage", "Tuyauterie de chauffage préparée en atelier"),
    ("sanitaire-tuyauterie-plafond-collecteurs.jpg", 1600, 1200, "Tuyauterie sanitaire au plafond avec collecteurs en laiton, posée par Sopjani-tech Sàrl", "sanitaire", "Tuyauterie et collecteurs au plafond"),
    ("sanitaire-reseau-plafond-tableau.jpg", 1600, 1200, "Réseau technique au plafond et tableau de distribution sur un chantier sanitaire de Sopjani-tech Sàrl", "sanitaire", "Réseau au plafond et tableau technique"),
    ("sanitaire-collecteurs-laiton-isoles.jpg", 1600, 1200, "Collecteurs sanitaires en laiton et tuyaux isolés raccordés au plafond par Sopjani-tech Sàrl", "sanitaire", "Collecteurs en laiton et tuyaux isolés"),
    ("sanitaire-local-technique-collecteurs.jpg", 1200, 1600, "Local technique avec collecteurs sanitaires et réseaux métalliques posés par Sopjani-tech Sàrl", "sanitaire", "Local technique et collecteurs sanitaires"),
    ("sanitaire-reseaux-sol-chantier.jpg", 1600, 1200, "Pose de réseaux sanitaires au sol sur chantier par Sopjani-tech Sàrl", "sanitaire", "Réseaux sanitaires au sol"),
    ("sanitaire-tuyauterie-sol-raccords.jpg", 1600, 1200, "Tuyauterie sanitaire au sol avec raccords et supportage, chantier Sopjani-tech Sàrl", "sanitaire", "Tuyauterie sanitaire au sol"),
    ("sanitaire-bati-support-geberit.jpg", 1600, 1200, "Bâti-support sanitaire avec réseaux d'eau et d'évacuation, posé par Sopjani-tech Sàrl", "sanitaire", "Bâti-support sanitaire"),
    ("sanitaire-collecteur-bati-metallique.jpg", 1200, 1600, "Collecteur sanitaire sur bâti métallique avec tuyaux isolés, posé par Sopjani-tech Sàrl", "sanitaire", "Collecteur sur bâti métallique"),
    ("sanitaire-bati-technique-boitier.jpg", 1200, 1600, "Bâti technique sanitaire avec boîtier de distribution et raccords en laiton, posé par Sopjani-tech Sàrl", "sanitaire", "Bâti technique sanitaire"),
    ("sanitaire-percements-gaines.jpg", 1600, 1200, "Percements dans le béton et gaines pour réseaux sanitaires, chantier Sopjani-tech Sàrl", "sanitaire", "Percements et gaines"),
    ("sanitaire-bati-wc-geberit-sigma.jpg", 1600, 1200, "Bâti-support WC avec colonne d'évacuation, posé par Sopjani-tech Sàrl", "sanitaire", "Bâti-support WC et colonne d'évacuation"),
    ("sanitaire-local-technique-tuyauterie.jpg", 1600, 1200, "Local technique sanitaire avec tuyauterie, manomètre et réseaux suspendus, chantier Sopjani-tech Sàrl", "sanitaire", "Local technique sanitaire"),
    ("sanitaire-collecteur-vannes-filtre.jpg", 1200, 1600, "Collecteur sanitaire avec vannes, filtre et compteur d'eau, posé par Sopjani-tech Sàrl", "sanitaire", "Collecteur, vannes et filtre"),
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
        "summary": "Réseau sous eau avec postes d'alarme et manomètres en local technique, monté en sous-traitance.",
        "image": "sprinkler-collecteur-rouges.jpg"
    },
    {
        "title": "Poste d'alarme sous air",
        "location": "Suisse romande",
        "service": "Sprinkler",
        "href": "/sprinkler-protection-incendie/",
        "summary": "Poste d'alarme sous air et réseau sprinkler, montés en sous-traitance.",
        "image": "sprinkler-poste-alarme-air.jpg"
    },
    {
        "title": "Conduits de ventilation galvanisés",
        "location": "Suisse romande",
        "service": "Ventilation",
        "href": "/ventilation/",
        "summary": "Pose de gaines en acier galvanisé sur chantier.",
        "image": "ventilation-conduit-galvanise-chantier.jpg"
    },
    {
        "title": "Local technique sanitaire",
        "location": "Suisse romande",
        "service": "Sanitaire",
        "href": "/sanitaire/",
        "summary": "Collecteurs, réseaux métalliques et distribution en local technique.",
        "image": "sanitaire-local-technique-collecteurs.jpg"
    },
    {
        "title": "Tuyauterie sanitaire au plafond",
        "location": "Suisse romande",
        "service": "Sanitaire",
        "href": "/sanitaire/",
        "summary": "Réseaux au plafond avec collecteurs en laiton et supportage.",
        "image": "sanitaire-tuyauterie-plafond-collecteurs.jpg"
    },
    {
        "title": "Tuyauterie de chauffage préparée en atelier",
        "location": "Atelier",
        "service": "Chauffage",
        "href": "/chauffage/",
        "summary": "Assemblage de tuyauterie de chauffage préparé en atelier avant la pose.",
        "image": "tuyauterie-fabrication-atelier.jpg"
    },
    {
        "title": "Monobloc de ventilation",
        "location": "Suisse romande",
        "service": "Ventilation",
        "href": "/ventilation/",
        "summary": "Monobloc de ventilation raccordé à une gaine souple en local technique.",
        "image": "ventilation-unite-hvac-gaine.jpg"
    },
    {
        "title": "Bâti-support WC",
        "location": "Suisse romande",
        "service": "Sanitaire",
        "href": "/sanitaire/",
        "summary": "Bâti-support WC avec colonne d'évacuation.",
        "image": "sanitaire-bati-wc-geberit-sigma.jpg"
    }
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
    "chauffage": ["chauffage"],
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
        f'aria-label="Galerie réalisations — {service_name}">'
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
            f'Sopjani-tech Sàrl, siège à <a href="/romont/">{ADDRESS_LOCALITY}</a>. Interventions dans toute la Suisse romande.'
        )
    else:
        topbar_left = "Interventions dans toute la Suisse romande."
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
      <p class="site-footer__tagline">Chauffage, ventilation, climatisation, sanitaire et dépannage en Suisse romande</p>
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
          <li><a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">Fiche Google</a></li>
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
  <p class="cookie-banner__text">Ce site utilise des cookies de mesure d'audience si vous les acceptez. <a href="/politique-confidentialite/">En savoir plus</a></p>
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


def trust_strip():
    """Zones d'intervention — sans badge d'avis chiffré."""
    zone_list = "".join(f'<li><a href="/{z}/">{n}</a></li>' for z, n, _ in ZONES)
    return f"""<section class="trust-bar site-trust" aria-label="Zones d'intervention">
  <div class="container trust-bar-grid trust-bar-grid--factual">
    <div class="trust-item trust-item--zones">
      <strong>Zones d'intervention</strong>
      <ul>{zone_list}</ul>
    </div>
  </div>
</section>"""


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
    if not GOOGLE_REVIEWS:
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
      <p class="g-review__when">via Google</p>
    </div>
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
    "chauffage": "Assemblage de tuyauterie de chauffage préparé en atelier par Sopjani-tech Sàrl",
    "ventilation": "Conduit de ventilation en acier galvanisé posé sur chantier par Sopjani-tech Sàrl",
    "sanitaire": "Local technique avec collecteurs sanitaires et réseaux métalliques posés par Sopjani-tech Sàrl",
    "depannage-sav": "Local technique sanitaire avec tuyauterie, manomètre et réseaux suspendus, chantier Sopjani-tech Sàrl",
    "sprinkler-protection-incendie": "Réseau sprinkler à tuyauterie rouge et vannes en local technique, monté en sous-traitance par Sopjani-tech Sàrl",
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


def cta_band(title="Besoin d'un devis ou d'un dépannage ?", text=f"Décrivez votre bâtiment et vos travaux par le formulaire, ou appelez le {PHONE_DISP}. Pour une panne en cours, le téléphone reste le plus simple.", *, phone_first=False):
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
            "Chauffage",
            "Pompe à chaleur ou chaudière : pose, entretien et dépannage.",
            "/chauffage/",
            "Voir",
            "",
        ),
        (
            "Climatisation",
            "Split, multi-split et pompes à chaleur air-air réversibles.",
            "/climatisation/",
            "Voir",
            "",
        ),
        (
            "Dépannage",
            "Pour une panne en cours, appelez directement.",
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
  <blockquote cite="{GOOGLE_BUSINESS_URL}">
    <p>« {review["body"]} »</p>
  </blockquote>
  <figcaption class="zone-quote__cap">
    <cite>{review["author"]}</cite>
    <span aria-hidden="true">·</span>
    <a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">via Google</a>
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
    show_seat = slug == "romont"
    if show_seat:
        geo_note = (
            f"Siège à {ADDRESS_FULL}. {COMPANY_NAME} intervient depuis Romont dans toute la Suisse romande. "
            f'<a href="tel:{PHONE}" class="track-phone">Appelez le {PHONE_DISP}</a> pour décrire votre projet.'
        )
    else:
        geo_note = (
            f"{COMPANY_NAME} intervient depuis Romont dans toute la Suisse romande, y compris {place}. "
            f'<a href="tel:{PHONE}" class="track-phone">Appelez le {PHONE_DISP}</a> pour décrire votre projet.'
        )
    subsidy = (
        '<h2 class="section-title">Aides et subventions</h2>'
        "<p>Selon le canton et le bâtiment, certains travaux de chauffage ou de ventilation peuvent être éligibles aux aides du Programme Bâtiments ou de programmes cantonaux/communaux (sous réserve des conditions en vigueur et d'une demande déposée avant le début des travaux).</p>"
        "<p>Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation ou de demande de subvention (déposé par vous, votre architecte ou votre bureau technique).</p>"
    )
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
<section class="content-section zone-local" aria-labelledby="local-title">
  <div class="container prose-block">
    <h2 class="section-title" id="local-title">{local_heading or f"Interventions dans {region}"}</h2>
    {local_text}
    {subsidy}
    {zone_proof_quote()}
    <p class="geo-local-note">{geo_note}</p>
  </div>
</section>
{zone_regional_project_block(ZONE_REGIONAL_PROJECTS.get(slug))}
{zone_action_paths(place)}
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head(f"FAQ — {name}")}
    {faq_html(faq_trim)}
  </div>
</section>
{cta_band(f"Un projet {place} ?", f"Appelez le {PHONE_DISP} ou décrivez votre bâtiment et vos travaux dans le formulaire de demande.", phone_first=True)}"""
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
    """3 chemins : Installation, entretien ou dépannage."""
    paths = [
        (
            "Installation",
            "Sopjani-tech Sàrl étudie, pose et met en service vos installations de chauffage, de ventilation, de climatisation et de sanitaire.",
            "/contact/#contact-form",
            "Demander un devis",
            "path-card--install",
        ),
        (
            "Entretien et SAV",
            "Une intervention ponctuelle ou un contrat d'entretien, selon votre installation.",
            "/contact/#contact-form",
            "Demander un entretien",
            "path-card--maint",
        ),
        (
            "Dépannage",
            "Pour une panne en cours, appelez directement.",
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
    return f"""<section class="path-strip" aria-label="Choisir votre besoin">
  <div class="container">
    <div class="path-strip__head">
      <h2 class="section-title">Installation, entretien ou dépannage</h2>
      <p class="section-lead">Choisissez votre besoin.</p>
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
    <label for="need">Type de travaux <span class="form-required" aria-hidden="true">*</span></label>
    <select id="need" name="need" required>
      <option value="" disabled selected>Choisir</option>
      <option value="Chauffage">Chauffage</option>
      <option value="Ventilation">Ventilation</option>
      <option value="Climatisation">Climatisation</option>
      <option value="Sanitaire">Sanitaire</option>
      <option value="Entretien ou SAV">Entretien ou SAV</option>
      <option value="Dépannage">Dépannage</option>
      <option value="Sprinkler (sous-traitance)">Sprinkler (sous-traitance)</option>
    </select>
  </div>
  <div class="form-field">
    <label for="email">E-mail <span class="form-optional">(facultatif)</span></label>
    <input id="email" name="email" type="email" autocomplete="email" placeholder="vous@exemple.ch">
  </div>
  <div class="form-field">
    <label for="canton">Commune <span class="form-optional">(facultatif)</span></label>
    <input id="canton" name="canton" type="text" placeholder="Ex. Bulle, Lausanne, Sion">
  </div>
  <fieldset class="form-urgency">
    <legend class="form-urgency__legend">Panne en cours ? <span class="form-optional">(facultatif)</span></legend>
    <div class="form-choice-grid form-choice-grid--2" role="radiogroup" aria-label="Panne en cours">
      <label class="form-choice form-choice--urgent"><input type="radio" name="urgency" value="Urgent"><span>Oui, une installation est à l'arrêt</span></label>
      <label class="form-choice"><input type="radio" name="urgency" value="Non urgent"><span>Non, devis ou travaux à planifier</span></label>
    </div>
    <div class="form-urgent-cta" data-urgent-cta hidden>
      <p>Pour une panne en cours, appelez directement :</p>
      <a href="tel:{PHONE}" class="btn btn-urgence track-phone">Appeler · {PHONE_DISP}</a>
      <a href="{WA}" class="btn btn-secondary track-whatsapp" target="_blank" rel="noopener noreferrer">WhatsApp</a>
    </div>
  </fieldset>
  <div class="form-field">
    <label for="message">Message <span class="form-optional">(facultatif)</span></label>
    <textarea id="message" name="message" rows="4" placeholder="Type de bâtiment, installation en place, travaux souhaités ou panne constatée…"></textarea>
  </div>
  <p class="form-required-note"><span class="form-required" aria-hidden="true">*</span> Champs obligatoires</p>
  <button type="submit" class="btn btn-brand track-form-submit">Envoyer la demande</button>
  <p class="form-privacy">Vos données servent uniquement à traiter votre demande. Voir la <a href="/politique-confidentialite/">politique de confidentialité</a>.</p>
  <p class="form-feedback" role="status" aria-live="polite" hidden></p>
</form>"""


def build_home():
    by_title = {c["title"]: c for c in CASE_STUDIES}
    home_cases = [
        by_title["Tuyauterie de chauffage préparée en atelier"],
        by_title["Conduits de ventilation galvanisés"],
        by_title["Local technique sanitaire"],
        by_title["Centrale sprinkler sous eau"],
    ]
    cases_html = case_studies_grid(home_cases, heading="h3")
    faq = [
        (
            "Comment obtenir un devis pour des travaux de chauffage, de ventilation, de climatisation ou de sanitaire ?",
            f"Décrivez votre bâtiment et vos travaux dans le formulaire de demande, ou appelez le {PHONE_DISP}. Sopjani-tech Sàrl vous remet ensuite un devis clair, qui explique la nature et le coût des travaux avant l'intervention.",
        ),
        (
            "Sopjani-tech Sàrl intervient-elle en dépannage ?",
            f"Oui. Sopjani-tech Sàrl assure un dépannage sur les installations de chauffage, de ventilation, de climatisation et de sanitaire. Pour une panne en cours, appelez le {PHONE_DISP}.",
        ),
        (
            "Dans quelles régions Sopjani-tech Sàrl intervient-elle ?",
            "Depuis son siège de Romont FR, Sopjani-tech Sàrl intervient dans toute la Suisse romande : Fribourg, Vaud, Genève, Valais et Neuchâtel.",
        ),
        (
            "Proposez-vous l'entretien des installations ?",
            "Oui. Sopjani-tech Sàrl assure l'entretien périodique et le SAV, ponctuellement ou dans le cadre d'un contrat d'entretien. La fréquence et les délais sont convenus avec vous selon votre installation.",
        ),
    ]
    body = f"""
<section class="hero hero--photo" aria-labelledby="hero-h1">
  <div class="hero-media">
    {responsive_img("/assets/heroes/home.png", "Réseau sprinkler en local technique, monté en sous-traitance par Sopjani-tech Sàrl en Suisse romande", 1672, 941, sizes=HERO_SIZES, loading="eager", fetchpriority="high")}
  </div>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="container hero-inner">
    <div class="hero-content">
      <p class="hero-eyebrow">Suisse romande</p>
      <h1 id="hero-h1">Chauffage, ventilation, climatisation et sanitaire en Suisse romande</h1>
      <p class="hero-sub">Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire, pour les villas, les immeubles et les bâtiments professionnels de toute la Suisse romande.</p>
      <div class="hero-ctas">
        <a href="/contact/#contact-form" class="btn btn-brand btn-brand--on-dark track-devis">Demander un devis</a>
        <a href="tel:{PHONE}" class="btn btn-urgence track-phone">Dépannage</a>
      </div>
      <ul class="hero-trust">
        <li>Siège à Romont FR</li>
        <li>Dépannage</li>
        <li>Toute la Suisse romande</li>
      </ul>
    </div>
  </div>
</section>
{mobile_quick_bar(sticky=True)}

{path_strip_html()}

<section class="home-cases" aria-labelledby="cases-title">
  <div class="container">
    <div class="home-realisations__head">
      <h2 class="section-title" id="cases-title">Chantiers réalisés</h2>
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
      <h2 class="section-title" id="about-title">Une entreprise CVCS de Romont, de l'étude à la mise en service</h2>
      <p>Sopjani-tech Sàrl, fondée en 2025, réunit une dizaine de personnes à Romont FR. L'équipe étudie, installe, met en service et entretient vos installations, avec un devis clair avant l'intervention.</p>
      <p>Siège à <a href="/romont/">{ADDRESS_FULL}</a>, interventions dans toute la Suisse romande.</p>
      <p class="about-copy-links">
        <a href="/a-propos/" class="text-link">Voir la page À propos</a>
      </p>
    </div>
    <div class="about-photo-duo">
      <figure class="about-photo">
        {responsive_img("/assets/equipe/equipe-soudure-logo-dos.jpg", "Technicien Sopjani-tech Sàrl en intervention", 900, 900, sizes=TEAM_SIZES)}
      </figure>
      <figure class="about-photo">
        {responsive_img("/assets/equipe/equipe-formation-logo-dos.jpg", "Collaborateur de Sopjani-tech Sàrl sur un chantier", 775, 1024, sizes=TEAM_SIZES)}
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
        (
            "Quelles prestations Sopjani-tech Sàrl propose-t-elle ?",
            "Sopjani-tech Sàrl installe, entretient et dépanne les installations de chauffage, de ventilation, de climatisation et de sanitaire, y compris les thermostats, le traitement d'eau, les adoucisseurs et la géothermie. L'entreprise monte aussi des réseaux sprinkler en sous-traitance.",
        ),
        (
            "Travaillez-vous en construction neuve et en rénovation ?",
            "Oui, Sopjani-tech Sàrl intervient en construction neuve et en rénovation, pour les particuliers comme pour les bureaux d'architectes, les promoteurs, les PPE, les régies et les gérances.",
        ),
        (
            "Pouvez-vous reprendre l'entretien d'une installation existante ?",
            "Oui. Sopjani-tech Sàrl assure l'entretien périodique, le dépannage et le SAV de votre installation, ponctuellement ou dans le cadre d'un contrat d'entretien convenu avec vous.",
        ),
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
        "Prestations CVCS en Suisse romande",
        "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), réalise vos travaux de chauffage, de ventilation, de climatisation et de sanitaire, assure l'entretien et le dépannage, et monte des réseaux sprinkler en sous-traitance dans toute la Suisse romande.",
        image=hero_image_for("prestations"),
    )
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
<section class="content-section" aria-labelledby="presta-cvcs-title">
  <div class="container">
    <h2 class="section-title" id="presta-cvcs-title">Chauffage, ventilation, climatisation et sanitaire</h2>
    <p class="section-lead">Étude, installation, mise en service et entretien, en construction neuve comme en rénovation.</p>
    <div class="hub-grid hub-grid--2 hub-grid--stack">{cvcs_cards}</div>
  </div>
</section>
<section class="content-section alt" aria-labelledby="presta-autres-title">
  <div class="container">
    <h2 class="section-title" id="presta-autres-title">Dépannage, SAV et sprinkler</h2>
    <p class="section-lead">Dépannage et SAV de vos installations CVCS, et montage de réseaux sprinkler pour des entreprises spécialisées.</p>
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
        (
            "Dans quelles régions Sopjani-tech Sàrl intervient-elle ?",
            "Depuis son siège de Romont FR, Sopjani-tech Sàrl intervient dans toute la Suisse romande : cantons de Fribourg, Vaud, Genève, Valais et Neuchâtel.",
        ),
        (
            "Sopjani-tech Sàrl a-t-elle des agences locales ?",
            "Non. Sopjani-tech Sàrl a un seul siège, à Romont, et son équipe mobile se déplace sur vos chantiers.",
        ),
        (
            "Le dépannage est-il assuré dans toutes les zones ?",
            f"Oui, le dépannage est assuré dans toute la Suisse romande. Appelez le {PHONE_DISP}.",
        ),
    ]
    hub_blurbs = {
        "geneve": "Villas, immeubles, PPE et locaux professionnels dans tout le canton de Genève.",
        "vaud": "Tout le canton de Vaud, en construction neuve et en rénovation.",
        "lausanne": "Chauffage, ventilation, climatisation et sanitaire à Lausanne et dans ses environs.",
        "nyon": "Nyon et La Côte, pour les villas, les immeubles et les locaux professionnels.",
        "valais": "Villas, chalets, immeubles et locaux professionnels dans le Valais romand.",
        "fribourg": "Tout le canton de Fribourg, au départ du siège de Romont.",
        "romont": "Le siège de Sopjani-tech Sàrl, Rue Pierre de Savoie 9.",
        "neuchatel": "Du littoral aux Montagnes neuchâteloises.",
    }
    def _zone_hub_blurb(z, r):
        return hub_blurbs[z]

    cards = "".join(
        f'<a class="hub-card" href="/{z}/"><h3>{n}</h3><p>{_zone_hub_blurb(z, r)}</p>'
        f'<span class="link-arrow">Voir →</span></a>'
        for z, n, r in ZONES
    )
    hero = page_hero(
        "Géographie",
        "Nos zones d'intervention en Suisse romande",
        "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire dans toute la Suisse romande, avec une équipe mobile.",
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
    <div class="hub-grid">{cards}</div>
  </div>
</section>
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
{cta_band("Votre commune n'est pas listée ?", f"Sopjani-tech Sàrl intervient dans toute la Suisse romande. Appelez le {PHONE_DISP} ou décrivez votre projet dans le formulaire.", phone_first=True)}"""
    crumbs = [("Accueil", "/"), ("Zones d'intervention", "/zones-intervention/")]
    zones_title = PAGE_TITLES["zones-intervention"]
    zones_desc = META_DESCRIPTIONS["zones-intervention"]
    graph = base_graph(zones_title, zones_desc, SITE + "/zones-intervention/", crumbs, faq)
    write_page(["zones-intervention", "index.html"], page_shell(zones_title, zones_desc, SITE + "/zones-intervention/", graph, body, crumbs))


def build_about():
    faq = [
        (
            "Où se trouve Sopjani-tech Sàrl ?",
            "Le siège de Sopjani-tech Sàrl se trouve Rue Pierre de Savoie 9, 1680 Romont (FR). L'équipe intervient dans toute la Suisse romande pour le chauffage, la ventilation, la climatisation, le sanitaire et le dépannage CVCS.",
        ),
        (
            "Depuis quand existe Sopjani-tech Sàrl, et combien de personnes y travaillent ?",
            "Sopjani-tech Sàrl a été créée en 2025 et compte une dizaine de collaborateurs.",
        ),
        (
            "Quels services propose Sopjani-tech Sàrl ?",
            "Sopjani-tech Sàrl s'occupe de chauffage, de ventilation, de climatisation et de sanitaire, ainsi que de l'entretien, du SAV et du dépannage. Elle propose aussi les thermostats, le traitement de l'eau et les adoucisseurs, la géothermie et les fluides à faible PRG. En sous-traitance : montage de réseaux sprinkler, pour le compte d'entreprises sprinkler spécialisées et selon leurs plans.",
        ),
        (
            "Pour quels clients ?",
            "Sopjani-tech Sàrl travaille pour les particuliers, les bureaux d'architectes, les promoteurs, les PPE, les régies et les gérances.",
        ),
        (
            "Comment contacter Sopjani-tech Sàrl ?",
            f'Vous pouvez joindre Sopjani-tech Sàrl par téléphone au {PHONE_DISP}, par <a href="{WA}">WhatsApp</a> ou par e-mail à <a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a>. Les horaires de travail sont tous les jours de 7h00 à 17h00.',
        ),
    ]
    hero = page_hero(
        "À propos",
        f"À propos de {COMPANY_NAME}",
        "Sopjani-tech Sàrl est une entreprise de chauffage, ventilation, climatisation et sanitaire (CVCS) basée Rue Pierre de Savoie 9, 1680 Romont (FR). Créée en 2025, elle compte une dizaine de collaborateurs qui interviennent chez vous dans toute la Suisse romande.",
        image=hero_image_for("a-propos"),
        image_alt="À propos de Sopjani-tech Sàrl",
        secondary_label=f"Appeler · {PHONE_DISP}",
        subject_right=True,
    )
    zone_pills = "".join(f'<a class="zone-pill" href="/{z}/">{n}</a>' for z, n, _ in ZONES)
    facts = [
        ("Raison sociale", COMPANY_NAME),
        ("Forme", "Société à responsabilité limitée, inscrite au registre du commerce"),
        ("IDE", COMPANY_UID),
        ("Création", "2025"),
        ("Siège", ADDRESS_FULL),
        ("Équipe", "Une dizaine de collaborateurs"),
        ("Zone", "Toute la Suisse romande, équipe mobile, sans agence locale"),
        ("Clients", "Particuliers, bureaux d'architectes, promoteurs, PPE, régies, gérances"),
        ("Téléphone", f'<a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a>'),
        ("E-mail", f'<a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a>'),
        ("Horaires de travail", "Tous les jours, de 7h00 à 17h00"),
    ]
    fact_rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
    steps = _premium_timeline(DEFAULT_PROCESS_STEPS)
    body = f"""
{hero}
{mobile_quick_bar(sticky=True)}
<section class="content-section" aria-labelledby="about-brief">
  <div class="container prose-block">
    <h2 class="section-title" id="about-brief">L'entreprise en bref</h2>
    <dl class="legal-meta">{fact_rows}</dl>
  </div>
</section>
<section class="content-section alt" aria-labelledby="about-does">
  <div class="container prose-block">
    <h2 class="section-title" id="about-does">Ce que Sopjani-tech Sàrl fait pour vous</h2>
    <p>Sopjani-tech Sàrl conçoit, installe, entretient et dépanne les installations de chauffage, de ventilation, de climatisation et de sanitaire (CVCS), de l'étude à la réalisation. Elle intervient dans des bâtiments résidentiels, tertiaires et techniques.</p>
    <ul class="bullet-list">
      <li><strong>Installation</strong> : dimensionnement, pose et mise en service, avec les dossiers d'autorisation lorsqu'ils sont nécessaires.</li>
      <li><strong>Entretien et SAV</strong> : contrats d'entretien et de service après-vente CVCS. La fréquence et les délais sont toujours convenus avec vous.</li>
      <li><strong>Dépannage</strong> : diagnostic et remise en service.</li>
      <li><strong>Aussi proposé</strong> : thermostats, traitement de l'eau et adoucisseurs, géothermie, fluides à faible PRG.</li>
      <li><strong>Sprinkler</strong> : Montage de réseaux sprinkler en sous-traitance, pour le compte d'entreprises sprinkler spécialisées et selon leurs plans.</li>
    </ul>
  </div>
</section>
<section class="content-section" aria-labelledby="about-who">
  <div class="container prose-block">
    <h2 class="section-title" id="about-who">Pour qui</h2>
    <p>Sopjani-tech Sàrl travaille pour les particuliers, les bureaux d'architectes, les promoteurs, les PPE (propriétés par étages), les régies et les gérances, partout en Suisse romande.</p>
  </div>
</section>
<section class="content-section alt" aria-labelledby="about-steps">
  <div class="container">
    <h2 class="section-title" id="about-steps">Comment se déroule votre projet</h2>
    <ol class="svc-timeline">{steps}</ol>
  </div>
</section>
<section class="content-section" aria-labelledby="about-where">
  <div class="container prose-block">
    <h2 class="section-title" id="about-where">Où Sopjani-tech Sàrl intervient</h2>
    <p>Sopjani-tech Sàrl a son siège à Romont, dans le canton de Fribourg, et son équipe mobile intervient dans toute la Suisse romande.</p>
    <div class="zone-links">{zone_pills}</div>
  </div>
</section>
<section class="content-section alt" aria-labelledby="about-team">
  <div class="container">
    <h2 class="section-title" id="about-team">L'équipe</h2>
    <p class="section-lead">L'équipe compte une dizaine de collaborateurs.</p>
    <figure class="about-photo">
      {responsive_img("/assets/equipe/equipe-soudure-logo-dos.jpg", "Technicien de Sopjani-tech Sàrl au travail, logo de l'entreprise sur la tenue", 900, 900, sizes=TEAM_SIZES)}
    </figure>
  </div>
</section>
<section class="content-section" aria-labelledby="about-proof">
  <div class="container prose-block">
    <h2 class="section-title" id="about-proof">Preuves vérifiables</h2>
    <ul class="bullet-list">
      <li>Sàrl inscrite au registre du commerce, IDE {COMPANY_UID} (vérifiable sur <a href="https://www.zefix.ch" target="_blank" rel="noopener noreferrer">Zefix</a>).</li>
      <li>Réalisations en photos : voir la page <a href="/realisations/">Réalisations</a>.</li>
      <li>Fiche Google : <a href="{GOOGLE_BUSINESS_URL}" class="track-google" target="_blank" rel="noopener noreferrer">Voir la fiche Google</a>.</li>
    </ul>
  </div>
</section>
{google_reviews_section()}
<section class="faq content-section alt" aria-labelledby="faq-title">
  <div class="container">
    {faq_section_head()}
    {faq_html(faq)}
  </div>
</section>
<section class="cta-band" aria-label="Appel à l'action">
  <div class="container">
    <h2>Besoin d'un devis ou d'un dépannage ?</h2>
    <p>Décrivez votre bâtiment et vos travaux par le formulaire, ou appelez le {PHONE_DISP}. Pour une panne en cours, le téléphone reste le plus simple.</p>
    <div class="cta-band__actions">
      <a href="/contact/" class="btn btn-brand track-devis">Demander un devis</a>
      <a href="tel:{PHONE}" class="btn btn-secondary-on-dark track-phone">Appeler · {PHONE_DISP}</a>
    </div>
  </div>
</section>"""
    crumbs = [("Accueil", "/"), ("À propos", "/a-propos/")]
    title = PAGE_TITLES["a-propos"]
    desc = META_DESCRIPTIONS["a-propos"]
    graph = base_graph(title, desc, SITE + "/a-propos/", crumbs, faq)
    write_page(["a-propos", "index.html"], page_shell(title, desc, SITE + "/a-propos/", graph, body, crumbs))


def build_contact():
    faq = [
        (
            "Comment demander un devis à Sopjani-tech Sàrl ?",
            f"Remplissez le formulaire de demande ou appelez le {PHONE_DISP}. Indiquez le type de travaux, votre commune et, si possible, le type de bâtiment et l'installation en place.",
        ),
        ("Que faire en cas de panne ?", f"Appelez le {PHONE_DISP}."),
        ("Quels sont vos horaires ?", "Les horaires de travail sont tous les jours de 7h00 à 17h00."),
        (
            "Où se trouve Sopjani-tech Sàrl ?",
            "Le siège se trouve Rue Pierre de Savoie 9, 1680 Romont (FR). L'équipe mobile intervient dans toute la Suisse romande.",
        ),
        (
            "Que deviennent les données envoyées par le formulaire ?",
            "Elles servent uniquement à traiter votre demande. Le détail figure dans la politique de confidentialité.",
        ),
    ]
    body = f"""
{urgence_band()}
{page_hero(
        "Contact",
        f"Contactez {COMPANY_NAME}",
        "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), répond à vos demandes de devis, d'entretien et de dépannage dans toute la Suisse romande. Pour une panne en cours, appelez directement.",
        image=hero_image_for("contact"),
        subject_right=True,
    )}
{mobile_quick_bar(sticky=True)}
<section class="contact content-section" aria-labelledby="contact-form-title">
  <div class="container contact-page">
    <div class="contact-inner">
      <div class="contact-form-section" id="contact-form">
        <h2 class="contact-block-title" id="contact-form-title">Décrivez votre projet</h2>
        <p class="contact-block-lead">Quelques informations suffisent pour préparer votre devis.</p>
        {smart_contact_form_html()}
      </div>
      <div class="contact-details-section">
        <h2 class="contact-block-title">Coordonnées</h2>
        <div class="contact-methods">
          <a href="tel:{PHONE}" class="contact-method track-phone">
            <div><div class="cm-label">Téléphone</div><div class="cm-value">{PHONE_DISP}</div></div>
          </a>
          <a href="mailto:{EMAIL}" class="contact-method track-email">
            <div><div class="cm-label">E-mail</div><div class="cm-value">{EMAIL}</div></div>
          </a>
          <a href="{WA}" class="contact-method track-whatsapp" target="_blank" rel="noopener noreferrer">
            <div><div class="cm-label">WhatsApp</div><div class="cm-value">Envoyer un message</div></div>
          </a>
          <a href="{MAP_URL}" class="contact-method" target="_blank" rel="noopener noreferrer">
            <div><div class="cm-label">Adresse</div><div class="cm-value">{ADDRESS_FULL}</div></div>
          </a>
          <div class="contact-method contact-method--static">
            <div><div class="cm-label">Horaires de travail</div><div class="cm-value">{HOURS}</div></div>
          </div>
          <a href="tel:{PHONE}" class="contact-method track-phone">
            <div><div class="cm-label">Dépannage</div><div class="cm-value">{PHONE_DISP}</div></div>
          </a>
          <div class="contact-method contact-method--static">
            <div><div class="cm-label">IDE</div><div class="cm-value">{COMPANY_UID}</div></div>
          </div>
          <a href="{GOOGLE_BUSINESS_URL}" class="contact-method contact-google-link track-google" target="_blank" rel="noopener noreferrer">
            <div><div class="cm-label">Google</div><div class="cm-value">Voir nos avis sur Google</div></div>
          </a>
        </div>
        <p class="contact-zone-note">Toute la Suisse romande, au départ de Romont.</p>
      </div>
    </div>
  </div>
  <div class="contact-map-wrap">
    <iframe
      src="{MAP_EMBED}"
      title="Localisation de Sopjani-tech Sàrl — {ADDRESS_FULL}"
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
    <p class="hero-sub">Sopjani-tech Sàrl a bien reçu votre demande et reprend contact avec vous. Pour une panne en cours, appelez directement le {PHONE_DISP}.</p>
    <div class="hero-ctas">
      <a href="/" class="btn btn-secondary">Retour à l'accueil</a>
      <a href="/prestations/" class="btn btn-brand track-devis">Voir les prestations</a>
    </div>
  </div>
</section>
<section class="content-section" aria-labelledby="merci-coords-title">
  <div class="container prose-block">
    <h2 class="section-title" id="merci-coords-title">Coordonnées</h2>
    <p><a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a> · <a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a></p>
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


RELATED_SERVICE_BLURBS = {
    "chauffage": "Pompes à chaleur, chaudières, émetteurs",
    "ventilation": "Ventilation contrôlée et monoblocs",
    "climatisation": "Split, multi-split, PAC air-air",
    "sanitaire": "Eau potable, chauffe-eau, évacuations",
    "depannage-sav": "Dépannage et SAV",
    "sprinkler-protection-incendie": "Montage en sous-traitance",
}

DEFAULT_PROCESS_STEPS = [
    "Vous décrivez votre besoin par téléphone ou par la demande de devis.",
    "Sopjani-tech Sàrl vous remet un devis clair, qui explique la nature et le coût des travaux avant l'intervention.",
    "Sopjani-tech Sàrl réalise l'installation et la met en service.",
    "L'entretien et le SAV sont convenus avec vous, avec une fréquence et des délais qui dépendent de votre installation.",
]

DEFAULT_BUILDINGS_NOTE = (
    "Pour les particuliers, les bureaux d'architectes, les promoteurs, les PPE, les régies et les gérances, en construction neuve comme en rénovation."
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
    if slug == "depannage-sav":
        gallery_imgs = []
        for cat in ("chauffage", "ventilation", "sanitaire"):
            gallery_imgs.extend(REALISATIONS_BY_CAT.get(cat, [])[:2])
        gallery_imgs = gallery_imgs[:5]
    else:
        gallery_imgs = carousel_images_for_service(slug, gallery_cat=gallery_cat, limit=5)
    if not gallery_imgs:
        return (
            '<p class="svc-section__link"><a href="/realisations/" class="text-link">Toutes les réalisations</a></p>'
        ), gallery_imgs
    featured, rest = gallery_imgs[0], gallery_imgs[1:]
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
    if not gallery_imgs:
        return ""
    fn, w, h, alt, _cap = gallery_imgs[min(1, len(gallery_imgs) - 1)]
    return f"""<figure class="svc-equip__visual">
  {responsive_img(f"/assets/realisations/{fn}", alt, w, h, sizes=GALLERY_SIZES)}
</figure>"""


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

    def _details_section(items, section_id, title, lead):
        if not items or not title:
            return ""
        if len(items) == 1 and items[0][0] == title:
            alt = _next_svc_alt()
            _t, tx = items[0]
            lead_html = f'<p class="section-lead">{lead}</p>' if lead else ""
            return f"""
<section class="content-section svc-premium{alt}" id="{section_id}" aria-labelledby="{section_id}-title">
  <div class="container svc-premium__narrow">
    <div class="svc-premium__head">
      <h2 class="section-title" id="{section_id}-title">{title}</h2>{lead_html}
      <p>{tx}</p>
    </div>
  </div>
</section>"""
        alt = _next_svc_alt()
        inner = "".join(
            f"""<details class="details-item" name="{slug}-{section_id}">
  <summary class="details-summary"><span class="faq-q-text">{t}</span><span class="faq-icon" aria-hidden="true"></span></summary>
  <div class="details-panel"><p>{tx}</p></div>
</details>"""
            for t, tx in items
        )
        lead_html = f'<p class="section-lead">{lead}</p>' if lead else ""
        return f"""
<section class="content-section svc-premium{alt}" id="{section_id}" aria-labelledby="{section_id}-title">
  <div class="container svc-premium__narrow">
    <div class="svc-premium__head">
      <h2 class="section-title" id="{section_id}-title">{title}</h2>{lead_html}
    </div>
    <div class="details-accordion"><div class="details-accordion__list">{inner}</div></div>
  </div>
</section>"""

    equip_alt = _next_svc_alt()
    equip_list = "".join(f"<li>{x}</li>" for x in cfg.get("equip") or [])
    equip_visual = _premium_equip_visual(gallery_imgs)
    equip_layout = "svc-equip" if equip_visual else "svc-premium__narrow"
    equip_section = ""
    if cfg.get("equip"):
        equip_section = f"""
<section class="content-section svc-premium{equip_alt}" id="equipements" aria-labelledby="equipements-title">
  <div class="container {equip_layout}">
    <div class="svc-equip__copy">
      <h2 class="section-title" id="equipements-title">{cfg["equip_title"]}</h2>
      <p class="section-lead">{cfg["equip_lead"]}</p>
      <ul class="svc-equip__list">{equip_list}</ul>
    </div>
    {equip_visual}
  </div>
</section>"""
    expertise_section = _details_section(cfg.get("expertise") or [], "expertise", cfg.get("expertise_title") or "", cfg.get("expertise_lead") or "")
    reg_section = _details_section(cfg.get("regulatory") or [], "reglementaire", cfg.get("reg_title") or "", cfg.get("reg_lead") or "")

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
      <h2 class="section-title" id="process-title">{cfg.get("process_title", "Une intervention claire, de A à Z")}</h2>
    </div>
    <ol class="svc-timeline">{timeline}</ol>
  </div>
</section>

{gallery_section}

{equip_section}
{expertise_section}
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
    {faq_section_head()}
    {faq_html(faq, group_name=f"faq-{slug}")}
  </div>
</section>

{cta_band(cfg["cta_title"], cfg["cta_text"])}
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
    """Textes verrouillés des six pages prestations."""
    return [
        {
            "slug": "chauffage",
            "name": "Chauffage",
            "h1": "Chauffagiste en Suisse romande : pompes à chaleur, installation et dépannage",
            "intro": "Sopjani-tech Sàrl, entreprise CVCS et chauffagiste basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage dans toute la Suisse romande. Pour remplacer un chauffage au mazout, au gaz ou électrique, ou pour équiper une construction neuve, Sopjani-tech Sàrl pose des pompes à chaleur air-eau et sol-eau (géothermie, avec des sondes forées par une entreprise spécialisée), raccorde les bâtiments au chauffage à distance et installe la distribution de chaleur et la production d'eau chaude.",
            "zone_slugs": ["geneve", "vaud", "lausanne", "nyon", "valais", "fribourg", "romont", "neuchatel"],
            "related_svc": ["ventilation", "climatisation", "sanitaire", "depannage-sav"],
            "problems_title": "Votre situation",
            "problems_lead": "Les demandes les plus courantes en chauffage.",
            "problems": [
                ("study", "Remplacement d'un chauffage au mazout, au gaz ou électrique", "Vous passez à une pompe à chaleur, ou au chauffage à distance si un réseau dessert votre bâtiment. Sopjani-tech Sàrl étudie le remplacement et réalise la pose."),
                ("pac", "Pompe à chaleur air-eau", "Pour une villa, en rénovation ou en construction neuve, Sopjani-tech Sàrl étudie si une pompe à chaleur air-eau convient à votre bâtiment."),
                ("install", "Géothermie", "Pour une pompe à chaleur sol-eau, une entreprise de forage spécialisée réalise les sondes géothermiques, puis Sopjani-tech Sàrl raccorde la pompe à chaleur."),
                ("pipe", "Construction neuve", "Sopjani-tech Sàrl prévoit le chauffage dès l'étude du projet, de la production de chaleur aux émetteurs, jusqu'à la mise en service."),
                ("water", "Pièces mal chauffées", "Si certaines pièces restent froides, Sopjani-tech Sàrl contrôle le réseau de distribution, les émetteurs et la régulation."),
                ("repair", "Chauffage en panne", "Si vous n'avez plus de chauffage ou d'eau chaude, appelez le dépannage."),
            ],
            "services_title": "Ce que Sopjani-tech Sàrl réalise en chauffage",
            "services_lead": "Pour les villas, les immeubles et les bâtiments professionnels.",
            "services": [
                ("study", "Pompes à chaleur air-eau", "Étude, pose, raccordement et mise en service, en rénovation comme en construction neuve."),
                ("pac", "Pompes à chaleur sol-eau et géothermie", "Raccordement de la pompe à chaleur aux sondes géothermiques forées par une entreprise spécialisée, puis mise en service."),
                ("install", "Chauffage à distance", "Raccordement de l'installation de chauffage de votre bâtiment à la sous-station du réseau de chauffage à distance, en coordination avec l'exploitant du réseau, là où un réseau existe."),
                ("pipe", "Distribution et émetteurs", "Réseaux de distribution, collecteurs, chauffage au sol à basse température et radiateurs équipés de vannes thermostatiques."),
                ("water", "Eau chaude, régulation et thermostats", "Boiler couplé à la pompe à chaleur, pose et réglage de la régulation et des thermostats."),
                ("repair", "Entretien, SAV et dépannage", "Entretien et SAV, ponctuels ou sous contrat d'entretien, et dépannage de votre chauffage en panne."),
            ],
            "audience_html": "<p><strong>Particuliers</strong> — Villas et appartements, en construction neuve ou en rénovation.</p><p><strong>Professionnels</strong> — Bureaux d'architectes, promoteurs, PPE, régies et gérances.</p>",
            "process_title": "Les étapes de votre projet",
            "gallery_title": "Chantiers de chauffage",
            "gallery_lead": "Photos de chantiers réalisés par Sopjani-tech Sàrl.",
            "gallery_cat": "chauffage",
            "equip_title": "Installations prises en charge",
            "equip_lead": "Selon votre bâtiment :",
            "equip": [
                "pompes à chaleur air-eau",
                "pompes à chaleur sol-eau et géothermie",
                "raccordement aux sous-stations de chauffage à distance",
                "chauffage au sol et radiateurs avec vannes thermostatiques",
                "boilers couplés à la pompe à chaleur",
                "chaudières à bois et à pellets",
                "régulation et thermostats",
            ],
            "expertise_title": "Bon à savoir",
            "expertise_lead": "Quelques repères avant de lancer vos travaux.",
            "expertise": [
                ("Chauffage au sol ou radiateurs", "Le chauffage au sol fonctionne à basse température, ce qui convient bien à une pompe à chaleur. Les radiateurs peuvent être équipés de vannes thermostatiques."),
                ("Remplacement d'un chauffage", "Les règles cantonales varient. Consultez la page de votre canton dans les zones d'intervention."),
            ],
            "reg_title": "Autorisations et subventions",
            "reg_lead": "Ce qui peut s'appliquer à votre projet de chauffage.",
            "regulatory": [
                ("Aides financières", "Selon le canton et le bâtiment, le remplacement d'un chauffage fossile ou électrique par une PAC peut être subventionné par le Programme Bâtiments ; la demande doit être déposée et acceptée avant le début des travaux."),
                ("Sondes géothermiques", "Selon le canton et la parcelle, le forage de sondes géothermiques demande une autorisation cantonale et un permis de construire ; certaines zones de protection des eaux l'interdisent."),
                ("Dossiers", "Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation ou de demande de subvention (déposé par vous, votre architecte ou votre bureau technique)."),
                ("Vos questions", f"Pour savoir ce qui est obligatoire dans votre canton, ce qui est conseillé pour votre bâtiment et si des aides existent pour la rénovation de votre chauffage, écrivez à Sopjani-tech Sàrl à {EMAIL}. L'entreprise répond à vos questions, puis vous envoie un devis."),
            ],
            "zones_title": "Où intervient Sopjani-tech Sàrl en chauffage",
            "zones_lead": "Depuis Romont, dans toute la Suisse romande.",
            "zones_prose": "Sopjani-tech Sàrl, chauffagiste basé à Romont (FR), intervient en chauffage à <a href=\"/romont/\">Romont</a> et dans le canton de <a href=\"/fribourg/\">Fribourg</a>, dans le canton de <a href=\"/vaud/\">Vaud</a> (dont <a href=\"/lausanne/\">Lausanne</a> et <a href=\"/nyon/\">Nyon</a>), à <a href=\"/geneve/\">Genève</a>, en <a href=\"/valais/\">Valais</a> et dans le canton de <a href=\"/neuchatel/\">Neuchâtel</a>.",
            "faq": [
                ("Quels types de chauffage Sopjani-tech Sàrl installe-t-elle ?", "Sopjani-tech Sàrl, chauffagiste basé à Romont (FR), installe dans toute la Suisse romande les pompes à chaleur air-eau et sol-eau, y compris en géothermie, et raccorde les bâtiments au chauffage à distance là où un réseau existe. L'entreprise pose aussi la distribution de chaleur, le chauffage au sol, les radiateurs, les boilers, la régulation et les thermostats."),
                ("Pouvez-vous remplacer mon chauffage au mazout, au gaz ou électrique ?", "Oui. Sopjani-tech Sàrl étudie votre bâtiment et ses besoins de chaleur, puis propose le remplacement par une pompe à chaleur ou, si un réseau dessert votre bâtiment, par un raccordement au chauffage à distance. Les règles de remplacement dépendent du canton. Consultez la page de votre canton."),
                ("Le remplacement de mon chauffage par une pompe à chaleur peut-il être subventionné ?", "Selon le canton et le bâtiment, le remplacement d'un chauffage fossile ou électrique par une PAC peut être subventionné par le Programme Bâtiments ; la demande doit être déposée et acceptée avant le début des travaux. Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à votre dossier, que vous déposez vous-même, avec votre architecte ou votre bureau technique."),
                ("Comment se passe l'installation d'une pompe à chaleur géothermique ?", "Une entreprise de forage spécialisée réalise les sondes géothermiques verticales, puis Sopjani-tech Sàrl raccorde la pompe à chaleur sol-eau et la met en service. Selon le canton et la parcelle, le forage de sondes géothermiques demande une autorisation cantonale et un permis de construire ; certaines zones de protection des eaux l'interdisent."),
                ("Faut-il changer les radiateurs pour installer une pompe à chaleur ?", "Pas forcément. Le chauffage au sol fonctionne à basse température et convient bien à une pompe à chaleur. Des radiateurs existants peuvent souvent être conservés si leur puissance suffit à chauffer les pièces avec une eau de départ plus basse. Sinon, certains radiateurs sont remplacés ou agrandis. Sopjani-tech Sàrl vérifie la distribution de chaleur de votre bâtiment avant de choisir le système."),
                ("Proposez-vous l'entretien de mon chauffage ?", "Oui. Sopjani-tech Sàrl entretient votre chauffage ponctuellement ou dans le cadre d'un contrat d'entretien. La fréquence et les délais sont convenus avec vous selon votre installation."),
                ("Que faire en cas de panne de chauffage ?", f"Appelez le {PHONE_DISP}. Sopjani-tech Sàrl assure un dépannage dans toute la Suisse romande."),
            ],
            "cta_title": "Votre projet de chauffage",
            "cta_text": f"Décrivez votre bâtiment, votre chauffage actuel et votre commune, avec vos questions sur les obligations ou les aides. Sopjani-tech Sàrl vous répond, puis vous envoie un devis. Vous pouvez aussi appeler le {PHONE_DISP}.",
        },
        {
            "slug": "ventilation",
            "name": "Ventilation",
            "h1": "Entreprise de ventilation en Suisse romande : conception et installation",
            "intro": "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe et entretient vos installations de ventilation contrôlée dans toute la Suisse romande, de la ventilation double flux avec récupération de chaleur (SIA 382/1:2025) au monobloc de ventilation, adaptées aux bâtiments neufs, rénovés ou visant le standard Minergie.",
            "zone_slugs": ["geneve", "vaud", "lausanne", "nyon", "valais", "fribourg", "romont", "neuchatel"],
            "related_svc": ["chauffage", "climatisation", "sanitaire", "depannage-sav"],
            "problems_title": "Votre situation",
            "problems_lead": "Les demandes les plus courantes en ventilation.",
            "problems": [
                ("study", "Air vicié ou humidité", "Sopjani-tech Sàrl contrôle le renouvellement d'air et vérifie le réseau."),
                ("pac", "Débits mal répartis", "Certaines pièces sont trop ou pas assez ventilées : équilibrage des débits."),
                ("install", "Installation bruyante ou à l'arrêt", "Contrôle, entretien et dépannage du monobloc."),
                ("pipe", "Rénovation", "Intégration d'une ventilation contrôlée dans un bâtiment existant."),
                ("water", "Construction neuve", "La ventilation est intégrée au projet, de l'étude à la mise en service."),
                ("repair", "Locaux professionnels", "Ventilation de bureaux, de commerces et de locaux techniques."),
            ],
            "services_title": "Ce que Sopjani-tech Sàrl réalise en ventilation",
            "services_lead": "En logement comme en locaux professionnels.",
            "services": [
                ("study", "Ventilation contrôlée", "Ventilation simple flux ou double flux avec récupération de chaleur (VMC)."),
                ("pac", "Monoblocs de ventilation", "Pose, raccordement et mise en service de la centrale de ventilation."),
                ("install", "Réseaux de gaines", "Pose de gaines et de conduits en acier galvanisé."),
                ("pipe", "Diffuseurs", "Pose des bouches et des diffuseurs de soufflage et de reprise."),
                ("water", "Équilibrage des débits", "Réglage du réseau pour que chaque pièce reçoive le bon débit d'air."),
                ("repair", "Entretien et SAV", "Entretien périodique, remplacement des filtres et dépannage."),
            ],
            "gallery_title": "Chantiers de ventilation",
            "gallery_lead": "Photos de chantiers réalisés par Sopjani-tech Sàrl.",
            "gallery_cat": "ventilation",
            "equip_title": "Installations prises en charge",
            "equip_lead": "Selon votre bâtiment :",
            "equip": [
                "ventilation contrôlée simple flux",
                "ventilation double flux avec récupération de chaleur",
                "monoblocs de ventilation",
                "gaines et diffuseurs",
                "équilibrage des débits",
            ],
            "expertise_title": "Bon à savoir",
            "expertise_lead": "Quelques repères avant de lancer vos travaux.",
            "expertise": [
                ("Double flux", "La ventilation double flux avec récupération de chaleur suit la norme SIA 382/1:2025."),
                ("Minergie", "Les installations sont adaptées aux bâtiments neufs, rénovés ou visant le standard Minergie."),
            ],
            "reg_title": "Autorisations et subventions",
            "reg_lead": "",
            "regulatory": [
                ("Aides financières", "Selon le canton et le bâtiment, le remplacement d'un chauffage fossile ou électrique par une PAC peut être subventionné par le Programme Bâtiments ; la demande doit être déposée et acceptée avant le début des travaux."),
                ("Dossiers", "Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation ou de demande de subvention (déposé par vous, votre architecte ou votre bureau technique)."),
            ],
            "zones_title": "Où intervient Sopjani-tech Sàrl en ventilation",
            "zones_lead": "Depuis Romont, dans toute la Suisse romande.",
            "zones_prose": "Sopjani-tech Sàrl intervient en ventilation à <a href=\"/fribourg/\">Fribourg</a> et <a href=\"/romont/\">Romont</a>, dans le canton de <a href=\"/vaud/\">Vaud</a> (dont <a href=\"/lausanne/\">Lausanne</a> et <a href=\"/nyon/\">Nyon</a>), à <a href=\"/geneve/\">Genève</a>, en <a href=\"/valais/\">Valais</a> et dans le canton de <a href=\"/neuchatel/\">Neuchâtel</a>.",
            "faq": [
                ("Quelle différence entre ventilation simple flux et double flux ?", "La ventilation simple flux extrait l'air vicié. La ventilation double flux insuffle aussi l'air neuf et récupère la chaleur de l'air extrait. Le choix dépend du bâtiment et du projet."),
                ("Installez-vous une ventilation contrôlée en rénovation ?", "Oui. Sopjani-tech Sàrl intègre une ventilation contrôlée dans les bâtiments rénovés comme dans les constructions neuves, en logement et en locaux professionnels."),
                ("Ces installations conviennent-elles à un bâtiment Minergie ?", "Les installations de ventilation sont adaptées aux bâtiments neufs, rénovés ou visant le standard Minergie."),
                ("Assurez-vous l'entretien de la ventilation ?", "Oui. Sopjani-tech Sàrl remplace les filtres, contrôle les débits et assure l'entretien périodique et le dépannage, ponctuellement ou dans le cadre d'un contrat d'entretien."),
                ("Ma ventilation est à l'arrêt, que faire ?", f"Appelez le {PHONE_DISP}. Sopjani-tech Sàrl assure un dépannage dans toute la Suisse romande."),
                ("Des aides existent-elles pour la ventilation ?", "Selon le canton et le bâtiment, certains travaux de chauffage ou de ventilation peuvent être éligibles aux aides du Programme Bâtiments ou de programmes cantonaux/communaux (sous réserve des conditions en vigueur et d'une demande déposée avant le début des travaux)."),
            ],
            "cta_title": "Un projet de ventilation ?",
            "cta_text": f"Décrivez votre bâtiment et votre projet, ou appelez le {PHONE_DISP}.",
        },
        {
            "slug": "climatisation",
            "name": "Climatisation",
            "h1": "Climatisation à Nyon, Lausanne et Genève : étude et installation",
            "intro": "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), réalise dans toute la Suisse romande l'installation de systèmes de climatisation et de pompes à chaleur air-air réversibles utilisant des fluides frigorigènes à faible potentiel de réchauffement global (PRG).",
            "zone_slugs": ["geneve", "vaud", "lausanne", "nyon", "valais", "fribourg", "romont", "neuchatel"],
            "related_svc": ["chauffage", "ventilation", "sanitaire", "depannage-sav"],
            "problems_title": "Votre situation",
            "problems_lead": "Les demandes les plus courantes en climatisation.",
            "problems": [
                ("study", "Pièces trop chaudes en été", "La climatisation est choisie selon la pièce et son usage."),
                ("pac", "Chauffer et rafraîchir", "Une pompe à chaleur air-air réversible assure les deux."),
                ("install", "Plusieurs pièces", "Un système multi-split dessert plusieurs pièces avec une seule unité extérieure."),
                ("pipe", "Locaux professionnels", "Climatisation de bureaux, de commerces et de locaux techniques."),
                ("water", "Installation existante", "Entretien, contrôle et dépannage de votre climatisation."),
                ("repair", "Construction ou rénovation", "Le système est prévu avec le reste des travaux, puis mis en service."),
            ],
            "services_title": "Ce que Sopjani-tech Sàrl réalise en climatisation",
            "services_lead": "Pour les logements et les locaux professionnels.",
            "services": [
                ("study", "Climatisation split", "Une unité intérieure raccordée à une unité extérieure."),
                ("pac", "Multi-split", "Plusieurs unités intérieures sur une même unité extérieure."),
                ("install", "PAC air-air réversibles", "Chauffage en hiver, rafraîchissement en été."),
                ("pipe", "Fluides à faible PRG", "Des systèmes utilisant des fluides frigorigènes à faible potentiel de réchauffement global."),
                ("water", "Mise en service", "Raccordement, contrôle et réglage de l'installation."),
                ("repair", "Entretien et SAV", "Entretien périodique et dépannage, ponctuellement ou par contrat d'entretien."),
            ],
            "show_gallery": False,
            "equip_title": "Installations prises en charge",
            "equip_lead": "Selon votre projet :",
            "equip": [
                "climatisation split",
                "multi-split",
                "pompes à chaleur air-air réversibles",
                "unités murales, consoles ou gainables",
                "entretien et contrôle",
            ],
            "expertise_title": "Bon à savoir",
            "expertise_lead": "Quelques repères avant de lancer vos travaux.",
            "expertise": [
                ("Unité extérieure", "Son emplacement se décide au début du projet, avec vous et selon les règles de votre commune."),
                ("Fluides frigorigènes", "Les systèmes posés utilisent des fluides frigorigènes à faible potentiel de réchauffement global (PRG)."),
            ],
            "reg_title": "Votre dossier",
            "reg_lead": "Les démarches dépendent de la commune et du bâtiment.",
            "regulatory": [
                ("Dossiers", "Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation ou de demande de subvention (déposé par vous, votre architecte ou votre bureau technique)."),
            ],
            "zones_title": "Où intervient Sopjani-tech Sàrl en climatisation",
            "zones_lead": "Depuis Romont, dans toute la Suisse romande.",
            "zones_prose": "Sopjani-tech Sàrl intervient en climatisation à <a href=\"/fribourg/\">Fribourg</a> et <a href=\"/romont/\">Romont</a>, dans le canton de <a href=\"/vaud/\">Vaud</a> (dont <a href=\"/lausanne/\">Lausanne</a> et <a href=\"/nyon/\">Nyon</a>), à <a href=\"/geneve/\">Genève</a>, en <a href=\"/valais/\">Valais</a> et dans le canton de <a href=\"/neuchatel/\">Neuchâtel</a>.",
            "faq": [
                ("Quelle différence entre une climatisation et une pompe à chaleur air-air réversible ?", "Une pompe à chaleur air-air réversible rafraîchit en été et chauffe en hiver. Sopjani-tech Sàrl vous aide à choisir le système qui correspond à votre bâtiment."),
                ("Un système peut-il climatiser plusieurs pièces ?", "Oui. Un système multi-split raccorde plusieurs unités intérieures à une seule unité extérieure."),
                ("Quels fluides frigorigènes utilisez-vous ?", "Sopjani-tech Sàrl installe des systèmes de climatisation et de pompes à chaleur air-air réversibles utilisant des fluides frigorigènes à faible potentiel de réchauffement global (PRG)."),
                ("Faut-il une autorisation pour installer une climatisation ?", "Cela dépend de la commune et du bâtiment. Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation (déposé par vous, votre architecte ou votre bureau technique)."),
                ("Assurez-vous l'entretien de la climatisation ?", "Oui, ponctuellement ou dans le cadre d'un contrat d'entretien, et en dépannage."),
            ],
            "cta_title": "Un projet de climatisation ?",
            "cta_text": f"Indiquez les pièces à rafraîchir et votre commune, ou appelez le {PHONE_DISP}.",
        },
        {
            "slug": "sanitaire",
            "name": "Sanitaire",
            "h1": "Installations et dépannages sanitaires en Suisse romande",
            "intro": "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), réalise vos installations sanitaires (eau potable, eau chaude sanitaire selon SIA 385/1, évacuation des eaux usées et colonnes de chute), en construction neuve et en rénovation, dans toute la Suisse romande.",
            "zone_slugs": ["geneve", "vaud", "lausanne", "nyon", "valais", "fribourg", "romont", "neuchatel"],
            "related_svc": ["chauffage", "ventilation", "climatisation", "depannage-sav"],
            "problems_title": "Votre situation",
            "problems_lead": "Les demandes les plus courantes en sanitaire.",
            "problems": [
                ("study", "Fuite ou panne", "Une fuite, plus d'eau chaude : appelez le dépannage."),
                ("pac", "Chauffe-eau à remplacer", "Remplacement du chauffe-eau (boiler) ou passage à un chauffe-eau thermodynamique (boiler PAC)."),
                ("install", "Eau calcaire", "Traitement d'eau potable et pose d'adoucisseurs."),
                ("pipe", "Rénovation de salle de bains", "Nouvelles alimentations et évacuations, bâtis-supports et raccordements."),
                ("water", "Construction neuve", "Sopjani-tech Sàrl étudie et pose les réseaux sanitaires, puis les met en service."),
                ("repair", "Réseaux anciens", "Remplacement des colonnes et des conduites d'un immeuble."),
            ],
            "services_title": "Ce que Sopjani-tech Sàrl réalise en sanitaire",
            "services_lead": "Pour les villas, les immeubles et les bâtiments professionnels.",
            "services": [
                ("study", "Eau potable", "Distribution d'eau potable, collecteurs, vannes et filtres."),
                ("pac", "Eau chaude sanitaire", "Production et distribution d'eau chaude sanitaire selon SIA 385/1."),
                ("install", "Évacuations", "Évacuation des eaux usées et colonnes de chute."),
                ("pipe", "Chauffe-eau", "Chauffe-eau (boiler) et chauffe-eau thermodynamique (boiler PAC)."),
                ("water", "Traitement d'eau", "Traitement d'eau potable et pose d'adoucisseurs, conformément à la directive SSIGE W3."),
                ("repair", "Entretien et dépannage", "Entretien, SAV et dépannage de vos installations sanitaires."),
            ],
            "gallery_title": "Chantiers sanitaires",
            "gallery_lead": "Photos de chantiers réalisés par Sopjani-tech Sàrl.",
            "gallery_cat": "sanitaire",
            "equip_title": "Installations prises en charge",
            "equip_lead": "En neuf et en rénovation :",
            "equip": [
                "eau potable et eau chaude sanitaire",
                "évacuation des eaux usées et colonnes de chute",
                "chauffe-eau (boiler) et chauffe-eau thermodynamique (boiler PAC)",
                "traitement d'eau potable et adoucisseurs",
                "bâtis-supports et appareils sanitaires",
            ],
            "expertise_title": "Bon à savoir",
            "expertise_lead": "Quelques repères avant de lancer vos travaux.",
            "expertise": [
                ("Eau chaude sanitaire", "Les installations d'eau chaude sanitaire suivent la norme SIA 385/1."),
                ("Adoucisseurs", "Le traitement d'eau potable et la pose d'adoucisseurs se font conformément à la directive SSIGE W3."),
            ],
            "reg_title": "Votre dossier",
            "reg_lead": "Pour les projets qui demandent une autorisation.",
            "regulatory": [
                ("Dossiers", "Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation ou de demande de subvention (déposé par vous, votre architecte ou votre bureau technique)."),
            ],
            "zones_title": "Où intervient Sopjani-tech Sàrl en sanitaire",
            "zones_lead": "Depuis Romont, dans toute la Suisse romande.",
            "zones_prose": "Sopjani-tech Sàrl intervient en sanitaire à <a href=\"/fribourg/\">Fribourg</a> et <a href=\"/romont/\">Romont</a>, dans le canton de <a href=\"/vaud/\">Vaud</a> (dont <a href=\"/lausanne/\">Lausanne</a> et <a href=\"/nyon/\">Nyon</a>), à <a href=\"/geneve/\">Genève</a>, en <a href=\"/valais/\">Valais</a> et dans le canton de <a href=\"/neuchatel/\">Neuchâtel</a>.",
            "faq": [
                ("Quels travaux sanitaires Sopjani-tech Sàrl réalise-t-elle ?", "Sopjani-tech Sàrl réalise les installations sanitaires (eau potable, eau chaude sanitaire selon SIA 385/1, évacuation des eaux usées et colonnes de chute), en construction neuve et en rénovation."),
                ("Pouvez-vous remplacer mon chauffe-eau ?", "Oui. Sopjani-tech Sàrl remplace les chauffe-eau (boiler) et installe des chauffe-eau thermodynamiques (boiler PAC)."),
                ("Installez-vous des adoucisseurs ?", "Oui. Sopjani-tech Sàrl traite l'eau potable et pose des adoucisseurs, conformément à la directive SSIGE W3."),
                ("J'ai une fuite, que faire ?", f"Coupez l'arrivée d'eau si vous le pouvez, puis appelez le {PHONE_DISP}. Sopjani-tech Sàrl assure un dépannage."),
            ],
            "cta_title": "Un projet sanitaire ?",
            "cta_text": f"Décrivez votre bâtiment et vos travaux, ou appelez le {PHONE_DISP}.",
        },
        {
            "slug": "depannage-sav",
            "name": "Dépannage SAV",
            "h1": "Dépannage CVCS et SAV en Suisse romande",
            "intro": "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), assure l'entretien périodique, le dépannage et le service après-vente (SAV) de vos installations CVCS, ponctuellement ou dans le cadre d'un contrat d'entretien, dans toute la Suisse romande.",
            "zone_slugs": ["geneve", "vaud", "lausanne", "nyon", "valais", "fribourg", "romont", "neuchatel"],
            "related_svc": ["chauffage", "ventilation", "climatisation", "sanitaire"],
            "problems_title": "Votre situation",
            "problems_lead": "Les pannes et demandes les plus courantes.",
            "problems": [
                ("study", "Plus de chauffage", "Un technicien pose le diagnostic et remet l'installation en service."),
                ("pac", "Plus d'eau chaude", "Contrôle du chauffe-eau ou de la production d'eau chaude."),
                ("install", "Ventilation à l'arrêt", "Contrôle du monobloc de ventilation et du réseau."),
                ("pipe", "Climatisation en panne", "Contrôle des unités intérieure et extérieure, puis remise en service."),
                ("water", "Fuite d'eau", "Intervention sur les réseaux sanitaires."),
                ("repair", "Entretien à planifier", "Entretien périodique, ponctuel ou par contrat."),
            ],
            "services_title": "Ce que couvre le service",
            "services_lead": "Entretien, dépannage et SAV.",
            "services": [
                ("study", "Dépannage", "Diagnostic et remise en service."),
                ("pac", "Entretien périodique", "Contrôle et entretien de vos installations CVCS."),
                ("install", "Contrat d'entretien", "Une fréquence et des délais convenus avec vous."),
                ("pipe", "Service après-vente", "Suivi des installations posées par Sopjani-tech Sàrl."),
                ("water", "Chauffage et eau chaude", "Pompes à chaleur, chaudières, chauffe-eau."),
                ("repair", "Ventilation et climatisation", "Monoblocs de ventilation, climatisation et PAC air-air."),
            ],
            "process_title": "Comment se passe un dépannage",
            "process_steps": [
                f"Vous appelez le {PHONE_DISP} et décrivez la panne.",
                "Un technicien de Sopjani-tech Sàrl se déplace et pose un diagnostic.",
                "L'installation est remise en service, ou les travaux nécessaires vous sont expliqués avant l'intervention.",
                "Si vous le souhaitez, un entretien périodique est convenu avec vous.",
            ],
            "show_urgence": True,
            "gallery_title": "Chantiers réalisés",
            "gallery_lead": "Photos de chantiers réalisés par Sopjani-tech Sàrl.",
            "gallery_cat": "depannage",
            "equip_title": "Installations prises en charge",
            "equip_lead": "Sur toutes les installations CVCS :",
            "equip": [
                "chauffage et pompes à chaleur",
                "eau chaude sanitaire et chauffe-eau",
                "ventilation contrôlée et monoblocs",
                "climatisation et PAC air-air",
                "réseaux sanitaires",
            ],
            "expertise_title": "Bon à savoir",
            "expertise_lead": "Ce qui aide le technicien quand vous appelez.",
            "expertise": [
                ("Les bonnes informations", "Indiquez votre commune, le type d'installation et ce qui est à l'arrêt."),
                ("Contrat d'entretien", "La fréquence et les délais sont convenus avec vous selon votre installation."),
            ],
            "zones_title": "Où intervient Sopjani-tech Sàrl en dépannage",
            "zones_lead": "Depuis Romont, dans toute la Suisse romande.",
            "zones_prose": "Sopjani-tech Sàrl intervient en dépannage à <a href=\"/fribourg/\">Fribourg</a> et <a href=\"/romont/\">Romont</a>, dans le canton de <a href=\"/vaud/\">Vaud</a> (dont <a href=\"/lausanne/\">Lausanne</a> et <a href=\"/nyon/\">Nyon</a>), à <a href=\"/geneve/\">Genève</a>, en <a href=\"/valais/\">Valais</a> et dans le canton de <a href=\"/neuchatel/\">Neuchâtel</a>.",
            "faq": [
                ("Sur quelles installations intervenez-vous en dépannage ?", "Sur les installations de chauffage, de ventilation, de climatisation et de sanitaire : pompes à chaleur, chaudières, chauffe-eau, monoblocs de ventilation, climatisation et réseaux d'eau."),
                ("Proposez-vous un contrat d'entretien ?", "Oui. Sopjani-tech Sàrl assure l'entretien périodique, ponctuellement ou dans le cadre d'un contrat d'entretien. La fréquence et les délais sont convenus avec vous selon votre installation."),
                ("Dans quelles régions assurez-vous le dépannage ?", "Depuis Romont, dans toute la Suisse romande : Fribourg, Vaud, Genève, Valais et Neuchâtel."),
            ],
            "cta_title": "Une panne en cours ?",
            "cta_text": f"Appelez le {PHONE_DISP}. Pour un entretien ou un contrat, décrivez votre installation dans le formulaire.",
        },
        {
            "slug": "sprinkler-protection-incendie",
            "name": "Sprinkler (sous-traitance)",
            "h1": "Montage sprinkler en sous-traitance",
            "intro": "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), assure en sous-traitance le montage des réseaux (tuyauteries, raccords rainurés, supportage) et essais d'étanchéité / de pression, pour le compte d'entreprises sprinkler spécialisées en Suisse romande.",
            "zone_slugs": ["geneve", "vaud", "lausanne", "nyon", "valais", "fribourg", "romont", "neuchatel"],
            "related_svc": ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
            "problems_title": "Pour les entreprises sprinkler",
            "problems_lead": "Un renfort de montage sur vos chantiers.",
            "problems": [
                ("study", "Renfort de montage", "Une équipe de montage pour vos chantiers en Suisse romande."),
                ("pac", "Selon vos plans", "Montage exécuté selon les plans fournis par l'entreprise sprinkler spécialisée (établis d'après les directives AEAI)."),
                ("install", "Essais", "Essais d'étanchéité / de pression du réseau monté."),
            ],
            "services_title": "Ce que comprend le montage",
            "services_lead": "Sur les plans de l'entreprise sprinkler.",
            "services": [
                ("study", "Tuyauteries", "Montage des tuyauteries du réseau."),
                ("pac", "Raccords rainurés", "Assemblage des tuyauteries par raccords rainurés."),
                ("install", "Supportage", "Pose des supports et fixations du réseau."),
                ("pipe", "Essais", "Essais d'étanchéité / de pression."),
            ],
            "buildings_note": "Entreprises sprinkler spécialisées (sous-traitance uniquement).",
            "process_steps": [
                "L'entreprise sprinkler transmet les plans et le planning du chantier.",
                "Sopjani-tech Sàrl monte les réseaux : tuyauteries, raccords rainurés, supportage.",
                "Les essais d'étanchéité / de pression sont réalisés.",
                "Le réseau monté est remis à l'entreprise sprinkler.",
            ],
            "gallery_title": "Réseaux sprinkler montés",
            "gallery_lead": "Photos de réseaux montés par Sopjani-tech Sàrl en sous-traitance.",
            "gallery_cat": "sprinkler",
            "equip_title": "Étendue du montage",
            "equip_lead": "Selon les plans fournis :",
            "equip": [
                "tuyauteries",
                "raccords rainurés",
                "supportage",
                "essais d'étanchéité / de pression",
            ],
            "reg_title": "Plans",
            "reg_lead": "",
            "regulatory": [
                ("Plans", "Montage exécuté selon les plans fournis par l'entreprise sprinkler spécialisée (établis d'après les directives AEAI)."),
            ],
            "zones_title": "Zone d'intervention",
            "zones_lead": "Depuis Romont.",
            "zones_prose": "Sopjani-tech Sàrl monte des réseaux sprinkler en sous-traitance dans toute la Suisse romande.",
            "faq": [
                ("Sopjani-tech Sàrl conçoit-elle des installations sprinkler ?", "Non. Sopjani-tech Sàrl assure uniquement le montage, en sous-traitance. Le montage est exécuté selon les plans fournis par l'entreprise sprinkler spécialisée (établis d'après les directives AEAI)."),
                ("Que comprend le montage ?", "Le montage des réseaux (tuyauteries, raccords rainurés, supportage) et essais d'étanchéité / de pression."),
            ],
            "cta_title": "Vous êtes une entreprise sprinkler ?",
            "cta_text": f"Envoyez le descriptif de votre chantier par le formulaire, ou appelez le {PHONE_DISP}.",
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
    "Nous pouvons vous accompagner dans cette démarche.</p>"
    "</div>"
    "</details>"
)


def build_zones():
    """Pages zones : textes verrouillés. Titres et H1 inchangés."""

    def p(t):
        return f"<p>{t}</p>"

    zone_page(
        "fribourg", "Fribourg", "le canton de Fribourg",
        PAGE_TITLES["fribourg"], META_DESCRIPTIONS["fribourg"], ZONE_H1["fribourg"],
        p("Sopjani-tech Sàrl a son siège à Romont et intervient dans tout le canton de Fribourg, en construction neuve et en rénovation, pour les particuliers, les PPE, les régies et les professionnels.") + p("Dans le canton de Fribourg, la loi sur l'énergie du 9 juin 2000 (LEn) fixe les règles applicables. Son article 16 demande des installations de ventilation et de climatisation peu énergivores, et soumet le refroidissement et la climatisation de locaux à une autorisation du Service de l'énergie. Son article 17 prévoit la récupération de la chaleur rejetée par les installations d'extraction et de ventilation. Son article 11a prévoit un certificat énergétique des bâtiments, obligatoire pour les nouveaux bâtiments et en cas d'aliénation.") + p("Pour un remplacement de chauffage ou un projet de climatisation, Sopjani-tech Sàrl étudie votre bâtiment et vous indique les démarches à prévoir."),
        [
            ("Sopjani-tech Sàrl intervient-elle dans tout le canton de Fribourg ?", "Oui. Depuis son siège de Romont, Sopjani-tech Sàrl intervient dans tout le canton de Fribourg pour le chauffage, la ventilation, la climatisation, le sanitaire et le dépannage."),
            ("Quelle loi encadre l'énergie dans les bâtiments fribourgeois ?", "La loi fribourgeoise sur l'énergie du 9 juin 2000 (LEn). Elle demande notamment des installations de ventilation et de climatisation peu énergivores (article 16) et la récupération de la chaleur rejetée par la ventilation (article 17)."),
            ("Une climatisation est-elle soumise à des règles dans le canton de Fribourg ?", "Oui. L'article 16 de la loi sur l'énergie soumet le refroidissement et la climatisation de locaux à une autorisation du Service de l'énergie. Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à votre dossier."),
            ("Des aides existent-elles pour remplacer mon chauffage ?", "Selon le canton et le bâtiment, certains travaux de chauffage ou de ventilation peuvent être éligibles aux aides du Programme Bâtiments ou de programmes cantonaux/communaux (sous réserve des conditions en vigueur et d'une demande déposée avant le début des travaux)."),
            ("Le dépannage est-il assuré dans le canton de Fribourg ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["romont", "vaud", "neuchatel"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire dans tout le canton de Fribourg.",
        local_heading="Vos travaux CVCS dans le canton de Fribourg",
    )

    zone_page(
        "romont", "Romont", "Romont et la Glâne",
        PAGE_TITLES["romont"], META_DESCRIPTIONS["romont"], ZONE_H1["romont"],
        p("Romont est le siège de Sopjani-tech Sàrl. L'équipe y installe, entretient et dépanne les installations de chauffage, de ventilation, de climatisation et de sanitaire des villas, des immeubles et des bâtiments professionnels.") + p("Les règles cantonales applicables sont celles de la loi fribourgeoise sur l'énergie du 9 juin 2000 : voir la page <a href=\"/fribourg/\">Fribourg</a>."),
        [
            ("Où se trouve Sopjani-tech Sàrl à Romont ?", "Le siège de Sopjani-tech Sàrl se trouve Rue Pierre de Savoie 9, 1680 Romont (FR)."),
            ("Quels travaux Sopjani-tech Sàrl réalise-t-elle à Romont ?", "Chauffage, ventilation, climatisation, sanitaire, entretien, SAV et dépannage, ainsi que les thermostats, le traitement d'eau, les adoucisseurs et la géothermie."),
            ("Intervenez-vous dans les communes autour de Romont ?", "Oui. Depuis Romont, Sopjani-tech Sàrl intervient dans la Glâne, dans tout le canton de Fribourg et dans toute la Suisse romande."),
            ("Quels sont vos horaires ?", "Les horaires de travail sont tous les jours de 7h00 à 17h00."),
            ("Comment obtenir un devis à Romont ?", f"Décrivez vos travaux dans le formulaire de demande ou appelez le {PHONE_DISP}. Sopjani-tech Sàrl vous remet un devis clair avant l'intervention."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["fribourg", "vaud", "neuchatel"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée Rue Pierre de Savoie 9 à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire à Romont et dans la Glâne.",
        local_heading="Votre entreprise CVCS à Romont",
    )

    zone_page(
        "vaud", "Vaud", "le canton de Vaud",
        PAGE_TITLES["vaud"], META_DESCRIPTIONS["vaud"], ZONE_H1["vaud"],
        p("Sopjani-tech Sàrl intervient depuis Romont dans tout le canton de Vaud, dont <a href=\"/lausanne/\">Lausanne</a> et <a href=\"/nyon/\">Nyon</a>, en construction neuve et en rénovation.") + p("Dans le canton de Vaud, la loi sur l'énergie (LVLEne, en vigueur dès le 1er janvier 2027) encadre le remplacement des chauffages fossiles et l'assainissement énergétique des bâtiments.") + p("Pour un remplacement de chauffage, Sopjani-tech Sàrl étudie votre bâtiment et prépare les éléments techniques de votre dossier."),
        [
            ("Sopjani-tech Sàrl intervient-elle dans tout le canton de Vaud ?", "Oui, depuis Romont, dans tout le canton de Vaud, y compris Lausanne et Nyon."),
            ("Quelle loi encadre le remplacement d'un chauffage dans le canton de Vaud ?", "Dans le canton de Vaud, la loi sur l'énergie (LVLEne, en vigueur dès le 1er janvier 2027) encadre le remplacement des chauffages fossiles et l'assainissement énergétique des bâtiments."),
            ("Qui prépare le dossier de mon projet ?", "Sopjani-tech Sàrl prépare les données techniques, fiches matériel et schémas utiles à la constitution de votre dossier d'autorisation ou de demande de subvention (déposé par vous, votre architecte ou votre bureau technique)."),
            ("Des aides existent-elles dans le canton de Vaud ?", "Selon le canton et le bâtiment, certains travaux de chauffage ou de ventilation peuvent être éligibles aux aides du Programme Bâtiments ou de programmes cantonaux/communaux (sous réserve des conditions en vigueur et d'une demande déposée avant le début des travaux)."),
            ("Le dépannage est-il assuré dans le canton de Vaud ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["lausanne", "nyon", "geneve", "fribourg"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire dans tout le canton de Vaud.",
        local_heading="Vos travaux CVCS dans le canton de Vaud",
    )

    zone_page(
        "lausanne", "Lausanne", "Lausanne et environs",
        PAGE_TITLES["lausanne"], META_DESCRIPTIONS["lausanne"], ZONE_H1["lausanne"],
        p("Sopjani-tech Sàrl intervient à Lausanne pour les villas, les immeubles, les PPE et les locaux professionnels, en construction neuve et en rénovation.") + p("Lausanne dispose d'un réseau de chauffage à distance exploité par les Services industriels de Lausanne (SiL). Le raccordement dépend de la situation de votre bâtiment : renseignez-vous auprès des SiL.") + p("Les règles cantonales applicables sont présentées sur la page <a href=\"/vaud/\">Vaud</a>."),
        [
            ("Sopjani-tech Sàrl intervient-elle à Lausanne ?", "Oui, depuis Romont, pour le chauffage, la ventilation, la climatisation, le sanitaire et le dépannage."),
            ("Mon immeuble peut-il être raccordé au chauffage à distance ?", "Cela dépend de la situation de votre bâtiment. Les Services industriels de Lausanne (SiL) vous renseignent sur le raccordement."),
            ("Quelle loi s'applique à Lausanne ?", "La loi vaudoise sur l'énergie (LVLEne, en vigueur dès le 1er janvier 2027), qui encadre le remplacement des chauffages fossiles et l'assainissement énergétique des bâtiments."),
            ("Installez-vous la climatisation à Lausanne ?", "Oui : climatisation split et multi-split, et pompes à chaleur air-air réversibles utilisant des fluides frigorigènes à faible PRG."),
            ("Le dépannage est-il assuré à Lausanne ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["nyon", "vaud", "geneve"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire à Lausanne et dans ses environs.",
        local_heading="Vos travaux CVCS à Lausanne",
    )

    zone_page(
        "nyon", "Nyon", "la région de Nyon",
        PAGE_TITLES["nyon"], META_DESCRIPTIONS["nyon"], ZONE_H1["nyon"],
        p("Sopjani-tech Sàrl intervient à Nyon et sur La Côte pour les villas, les immeubles, les PPE et les locaux professionnels, en construction neuve et en rénovation.") + p("Nyon développe un réseau thermique, ThermorésÔ. Le raccordement dépend de la situation de votre bâtiment : renseignez-vous auprès de la Ville de Nyon.") + p("Les règles cantonales applicables sont présentées sur la page <a href=\"/vaud/\">Vaud</a>."),
        [
            ("Sopjani-tech Sàrl intervient-elle à Nyon ?", "Oui, depuis Romont, à Nyon et sur La Côte."),
            ("Quelle loi s'applique à Nyon ?", "La loi vaudoise sur l'énergie (LVLEne, en vigueur dès le 1er janvier 2027), qui encadre le remplacement des chauffages fossiles et l'assainissement énergétique des bâtiments."),
            ("Installez-vous la climatisation à Nyon ?", "Oui : climatisation split et multi-split, et pompes à chaleur air-air réversibles utilisant des fluides frigorigènes à faible PRG."),
            ("Proposez-vous un contrat d'entretien à Nyon ?", "Oui. L'entretien et le SAV sont convenus avec vous, avec une fréquence et des délais qui dépendent de votre installation."),
            ("Le dépannage est-il assuré à Nyon ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["geneve", "lausanne", "vaud"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de climatisation, de ventilation et de sanitaire à Nyon et sur La Côte.",
        local_heading="Vos travaux CVCS à Nyon",
    )

    zone_page(
        "geneve", "Genève", "la région de Genève",
        PAGE_TITLES["geneve"], META_DESCRIPTIONS["geneve"], ZONE_H1["geneve"],
        p("Sopjani-tech Sàrl intervient dans le canton de Genève pour les villas, les immeubles, les PPE et les locaux professionnels.") + p("À Genève, la loi sur l'énergie du 18 septembre 1986 (LEn, L 2 30) encadre les réseaux thermiques structurants (article 22). Dans la zone d'alimentation d'un réseau thermique structurant, l'autorité peut imposer le raccordement lors d'une demande d'autorisation de construire ou d'un changement d'installation de production de chaleur.") + p("Le raccordement peut être imposé si deux conditions sont réunies : il permet une utilisation plus rationnelle de l'énergie que les autres solutions, et il reste proportionné pour l'usager (art. 22 al. 6 LEn). Pour une sous-station d'une puissance thermique nominale inférieure à 50 kW, le raccordement est volontaire (art. 13P du règlement, REn).") + p("Sopjani-tech Sàrl vérifie avec vous ce qui s'applique à votre bâtiment avant de choisir un système."),
        [
            ("Sopjani-tech Sàrl intervient-elle à Genève ?", "Oui, depuis Romont, dans tout le canton de Genève."),
            ("Mon bâtiment doit-il être raccordé à un réseau thermique ?", "Dans la zone d'alimentation d'un réseau thermique structurant, l'autorité peut imposer le raccordement lors d'une demande d'autorisation de construire ou d'un changement d'installation de production de chaleur (art. 22 al. 6 LEn). Pour une sous-station de moins de 50 kW, le raccordement est volontaire (art. 13P REn)."),
            ("Installez-vous des pompes à chaleur à Genève ?", "Oui, Sopjani-tech Sàrl étudie, pose et met en service des pompes à chaleur, y compris en géothermie."),
            ("Des aides existent-elles à Genève ?", "Selon le canton et le bâtiment, certains travaux de chauffage ou de ventilation peuvent être éligibles aux aides du Programme Bâtiments ou de programmes cantonaux/communaux (sous réserve des conditions en vigueur et d'une demande déposée avant le début des travaux)."),
            ("Le dépannage est-il assuré à Genève ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["vaud", "nyon", "lausanne"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire dans le canton de Genève.",
        local_heading="Vos travaux CVCS à Genève",
    )

    zone_page(
        "valais", "Valais", "le canton du Valais",
        PAGE_TITLES["valais"], META_DESCRIPTIONS["valais"], ZONE_H1["valais"],
        p("Sopjani-tech Sàrl intervient en Valais pour les villas, les chalets, les immeubles et les locaux professionnels, en construction neuve et en rénovation.") + p("En Valais, la loi cantonale sur l'énergie du 8 septembre 2023 (LcEne) est en vigueur depuis le 1er janvier 2025. Son article 38 fixe les exigences lors du remplacement d'un chauffage dans un bâtiment existant : les énergies renouvelables sont à privilégier ; à défaut, la part d'énergie non renouvelable pour le chauffage et l'eau chaude doit être réduite d'au moins 20 %. Les bâtiments classés D ou mieux au CECB en sont exemptés.") + p("Sopjani-tech Sàrl étudie avec vous la solution de remplacement qui convient à votre bâtiment."),
        [
            ("Sopjani-tech Sàrl intervient-elle en Valais ?", "Oui, depuis Romont, dans le Valais romand."),
            ("Quelle loi s'applique au remplacement d'un chauffage en Valais ?", "La loi cantonale sur l'énergie du 8 septembre 2023 (LcEne), en vigueur depuis le 1er janvier 2025. Son article 38 demande de privilégier les énergies renouvelables ; à défaut, la part d'énergie non renouvelable pour le chauffage et l'eau chaude doit être réduite d'au moins 20 %. Les bâtiments classés D ou mieux au CECB en sont exemptés."),
            ("Quels travaux Sopjani-tech Sàrl réalise-t-elle en Valais ?", "Chauffage, dont pompes à chaleur et géothermie, ventilation, climatisation, sanitaire avec traitement d'eau et adoucisseurs, thermostats, entretien et SAV."),
            ("Des aides existent-elles en Valais ?", "Selon le canton et le bâtiment, certains travaux de chauffage ou de ventilation peuvent être éligibles aux aides du Programme Bâtiments ou de programmes cantonaux/communaux (sous réserve des conditions en vigueur et d'une demande déposée avant le début des travaux)."),
            ("Le dépannage est-il assuré en Valais ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["geneve", "vaud", "fribourg"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire en Valais.",
        local_heading="Vos travaux CVCS en Valais",
    )

    zone_page(
        "neuchatel", "Neuchâtel", "le canton de Neuchâtel",
        PAGE_TITLES["neuchatel"], META_DESCRIPTIONS["neuchatel"], ZONE_H1["neuchatel"],
        p("Sopjani-tech Sàrl intervient dans tout le canton de Neuchâtel, du littoral aux Montagnes, pour les villas, les immeubles, les PPE et les locaux professionnels.") + p("Dans le canton de Neuchâtel, la loi cantonale sur l'énergie du 1er septembre 2020 (LCEn) fixe les règles applicables aux bâtiments. Sopjani-tech Sàrl vérifie avec vous ce qui s'applique à votre projet."),
        [
            ("Sopjani-tech Sàrl intervient-elle dans le canton de Neuchâtel ?", "Oui, depuis Romont, du littoral aux Montagnes neuchâteloises."),
            ("Quels travaux Sopjani-tech Sàrl réalise-t-elle dans le canton de Neuchâtel ?", "Chauffage, dont pompes à chaleur et géothermie, ventilation, climatisation, sanitaire avec traitement d'eau et adoucisseurs, thermostats, entretien et SAV."),
            ("Proposez-vous un contrat d'entretien ?", "Oui. L'entretien et le SAV sont convenus avec vous, avec une fréquence et des délais qui dépendent de votre installation."),
            ("Quelle loi s'applique dans le canton de Neuchâtel ?", "La loi cantonale sur l'énergie du 1er septembre 2020 (LCEn)."),
            ("Le dépannage est-il assuré dans le canton de Neuchâtel ?", f"Oui. Appelez le {PHONE_DISP}."),
        ],
        ["chauffage", "ventilation", "climatisation", "sanitaire", "depannage-sav"],
        ["vaud", "fribourg", "geneve"],
        hero_sub="Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), installe, entretient et dépanne vos installations de chauffage, de ventilation, de climatisation et de sanitaire dans le canton de Neuchâtel.",
        local_heading="Vos travaux CVCS dans le canton de Neuchâtel",
    )


def legal_identity_block():
    return f"""<dl class="legal-meta">
  <div><dt>Raison sociale</dt><dd>{COMPANY_NAME}</dd></div>
  <div><dt>Forme juridique</dt><dd>Société à responsabilité limitée (Sàrl)</dd></div>
  <div><dt>Siège social</dt><dd>{ADDRESS_FULL}, Suisse</dd></div>
  <div><dt>Numéro IDE</dt><dd>{COMPANY_UID}</dd></div>
  <div><dt>Responsable de publication</dt><dd>{PUBLICATION_MANAGER}</dd></div>
  <div><dt>Téléphone</dt><dd><a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a></dd></div>
  <div><dt>E-mail</dt><dd><a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a></dd></div>
</dl>"""


def build_legal_pages():
    mentions_body = f"""
{page_hero("Informations légales", "Mentions légales", f"Informations relatives à l'éditeur du site {SITE.replace('https://', '')} et aux conditions d'utilisation.", show_ctas=False)}
<section class="content-section">
  <div class="container prose-block">
    <h2 class="section-title">Éditeur du site</h2>
    {legal_identity_block()}
    <h3>Hébergement</h3>
    <p>Ce site est hébergé par {HOST_NAME}, {HOST_ADDRESS}. Le réseau de diffusion et la protection du site sont assurés par Cloudflare, Inc.</p>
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
{page_hero("Protection des données", "Politique de confidentialité", f"Comment {COMPANY_NAME} traite les données personnelles collectées via ce site, conformément à la loi fédérale sur la protection des données (LPD).", show_ctas=False)}
<section class="content-section">
  <div class="container prose-block">
    <h2 class="section-title">Responsable du traitement</h2>
    {legal_identity_block()}
    <h3>Données collectées</h3>
    <p>Sopjani-tech Sàrl peut traiter les catégories de données suivantes :</p>
    <ul class="bullet-list">
      <li><strong>Formulaire de contact</strong> : nom, téléphone, adresse e-mail, commune, type de travaux et message que vous transmettez volontairement.</li>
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
      <li><strong>{HOST_NAME}</strong> — hébergement du site ({HOST_ADDRESS}).</li>
      <li><strong>Cloudflare, Inc.</strong> — réseau de diffusion et protection du site, qui traite l'adresse IP et les données techniques de connexion de chaque visiteur. <a href="https://www.cloudflare.com/fr-fr/privacypolicy/" target="_blank" rel="noopener noreferrer">Politique de confidentialité de Cloudflare</a>.</li>
      <li><strong>FormSubmit</strong> — transmission sécurisée des messages du formulaire de contact vers {EMAIL}.</li>
      {"<li><strong>Google LLC</strong> — mesure d'audience via Google Analytics 4.</li>" if GA4_MEASUREMENT_ID else ""}
      <li><strong>Microsoft Clarity</strong> — mesure d'audience (pages consultées, clics, défilement). <a href="https://privacy.microsoft.com/privacystatement" target="_blank" rel="noopener noreferrer">Politique de confidentialité de Microsoft</a>.</li>
    </ul>
    <h3>Durée de conservation</h3>
    <p>Les demandes de contact sont conservées le temps nécessaire au traitement de votre demande et au suivi commercial, puis archivées ou supprimées selon les obligations légales applicables. Les données de mesure d'audience sont conservées selon les paramètres configurés dans l'outil concerné.</p>
    <h3>Cookies et mesure d'audience</h3>
    <p>Ce site peut utiliser Google Analytics 4 (ID de mesure : {GA4_MEASUREMENT_ID}) et Microsoft Clarity pour mesurer l'audience. Ces deux outils ne sont chargés qu'après un clic sur « Accepter » dans le bandeau cookies. Si vous cliquez sur « Refuser », aucun des deux n'est chargé.</p>
    <p>Google peut traiter des données techniques (adresse IP anonymisée, pages consultées, type d'appareil, navigateur). Pour en savoir plus : <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">politique de confidentialité de Google</a>. Microsoft peut déposer des cookies de mesure à cette fin. Pour en savoir plus : <a href="https://privacy.microsoft.com/privacystatement" target="_blank" rel="noopener noreferrer">Politique de confidentialité de Microsoft</a>.</p>
    <p>Vous pouvez limiter le dépôt de cookies via les paramètres de votre navigateur. La désactivation de certains cookies peut affecter le fonctionnement du site.</p>
    <h3>Vos droits</h3>
    <p>Conformément à la LPD, vous disposez notamment d'un droit d'accès, de rectification et, le cas échéant, d'effacement de vos données personnelles, ainsi que du droit de vous opposer à certains traitements ou de demander leur limitation. Pour exercer vos droits, écrivez à <a href="mailto:{EMAIL}" class="track-email">{EMAIL}</a> ou appelez le <a href="tel:{PHONE}" class="track-phone">{PHONE_DISP}</a>. En cas de litige, vous pouvez aussi saisir le Préposé fédéral à la protection des données et à la transparence (PFPDT).</p>
    <h3>Sécurité</h3>
    <p>Sopjani-tech Sàrl met en œuvre des mesures techniques et organisationnelles appropriées pour protéger vos données contre l'accès non autorisé, la perte ou la divulgation.</p>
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
    <p class="page-404__sub">Cette page n'existe pas ou a été déplacée. Revenez à l'accueil ou décrivez votre besoin à Sopjani-tech Sàrl.</p>
    <div class="page-404__ctas">
      <a href="/" class="btn page-404__btn page-404__btn--primary">Retourner à l'accueil</a>
      <a href="/contact/" class="btn page-404__btn page-404__btn--secondary track-devis">Demander un devis</a>
      <a href="tel:{PHONE}" class="btn page-404__btn page-404__btn--secondary track-phone">Appeler · {PHONE_DISP}</a>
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
  <p class="section-lead">Touchez ou survolez une photo pour lire sa légende.</p>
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
        ("sprinkler", "Sprinkler (montage en sous-traitance)"),
        "Sanitaire et sprinkler",
        alt=True,
    )

    body = f"""
{page_hero(
        "Réalisations",
        "Nos réalisations en Suisse romande",
        "Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR), présente ici des photos de ses chantiers de chauffage, de ventilation et de sanitaire, ainsi que des réseaux sprinkler montés en sous-traitance en Suisse romande.",
        image=hero_image_for("realisations"),
    )}
<section class="content-section home-cases" id="cas-chantiers" aria-labelledby="cases-h2">
  <div class="container">
    <h2 class="section-title" id="cases-h2">Chantiers en bref</h2>
    {case_studies_grid(CASE_STUDIES, heading="h3")}
  </div>
</section>
{duo_hvac}
{duo_san_spr}
<p class="gallery-legal-note container"><a href="{IMAGE_LICENSE_URL}">Droits et utilisation des images</a> · {IMAGE_COPYRIGHT_NOTICE}</p>
{trust_strip()}
{cta_band("Un projet comparable ?", f"Décrivez votre bâtiment et vos travaux, ou appelez le {PHONE_DISP}.")}"""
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
{page_hero("Navigation", "Plan du site", "Toutes les pages du site de Sopjani-tech Sàrl, entreprise CVCS basée à Romont (FR).", show_ctas=False)}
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
        feedback.textContent = '__FORM_FAIL__';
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
      entretien: 'Entretien ou SAV',
      sav: 'Entretien ou SAV',
      sprinkler: 'Sprinkler (sous-traitance)',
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
    form_fail = (
        "L'envoi du formulaire n'a pas abouti. Appelez-nous au "
        + PHONE_DISP
        + " ou écrivez à "
        + EMAIL
        + "."
    )
    js = js_head + ga4_js + js_cookie + js_tail.replace("__FORM_FAIL__", form_fail.replace("'", "\\'"))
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
