# -*- coding: utf-8 -*-
"""Ajoute le bouton de géolocalisation dans la barre de recherche de modele_carte.html.

Chaque remplacement est vérifié : il doit tomber exactement une fois.
Si le bouton est déjà présent, le script ne fait rien (évite une boucle)."""
import io
import sys

CHEMIN = "modele_carte.html"

CSS_OLD = '  .recherche input { width: 100%; box-sizing: border-box; border: none; padding: 8px 10px; font: 14px "Segoe UI", sans-serif; outline: none; }'
CSS_NEW = (
    '  .recherche-ligne { display: flex; align-items: stretch; }\n'
    '  .recherche input { flex: 1; min-width: 0; width: 100%; box-sizing: border-box; border: none; padding: 8px 10px; font: 14px "Segoe UI", sans-serif; outline: none; }\n'
    '  .recherche-geo { flex: none; width: 34px; border: none; border-left: 1px solid #e6e6e6; background: #fff; cursor: pointer;\n'
    '    display: flex; align-items: center; justify-content: center; padding: 0; color: #2f7fd0; }\n'
    '  .recherche-geo:hover { background: #eef3f8; }\n'
    '  .recherche-geo:disabled { cursor: default; color: #9aa4ad; }\n'
    '  .recherche-geo svg { display: block; width: 18px; height: 18px; }\n'
    '  .recherche-geo.attente svg { animation: geoPulse 1s ease-in-out infinite; }\n'
    '  @keyframes geoPulse { 0%, 100% { opacity: 1; } 50% { opacity: .35; } }'
)

MOBILE_OLD = '    .recherche { width: 180px; }\n    .recherche input { font-size: 15px; padding: 9px 10px; }'
MOBILE_NEW = '    .recherche { width: 210px; }\n    .recherche input { font-size: 15px; padding: 9px 10px; }\n    .recherche-geo { width: 40px; }'

HTML_OLD = '<div class="recherche-ligne"><input id="rechercheVille" type="search" placeholder="\U0001F50D Chercher une ville" autocomplete="off"></div>'
HTML_NEW = (
    '<div class="recherche-ligne"><input id="rechercheVille" type="search" placeholder="\U0001F50D Chercher une ville" autocomplete="off">'
    '<button class="recherche-geo" id="boutonGeo" type="button" title="Me localiser" aria-label="Me localiser">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
    '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2" fill="currentColor" stroke="none"/>'
    '<path d="M12 1v4M12 19v4M1 12h4M19 12h4"/></svg></button></div>'
)

ALLER_OLD = (
    "  const aller = v => {\n"
    "    liste.innerHTML = ''; champ.value = v.nom; champ.blur();\n"
    "    carte.flyTo([v.lat, v.lon], Math.max(carte.getZoom(), 10), { duration: 0.8 });"
)
ALLER_NEW = (
    "  const aller = (v, zoom) => {\n"
    "    liste.innerHTML = ''; champ.value = v.nom; champ.blur();\n"
    "    carte.flyTo([v.lat, v.lon], zoom || Math.max(carte.getZoom(), 10), { duration: 0.8 });"
)

CLIC_OLD = "  carte.on('click', () => { liste.innerHTML = ''; });"
CLIC_NEW = (
    "  // bouton de géolocalisation : place la carte sur la position de l'appareil\n"
    "  const boutonGeo = document.getElementById('boutonGeo');\n"
    "  const message = t => { liste.innerHTML = '<div class=\"recherche-vide\">' + t + '</div>'; };\n"
    "  boutonGeo.addEventListener('click', ev => {\n"
    "    L.DomEvent.stop(ev);\n"
    "    if (!navigator.geolocation) { message(\"La géolocalisation n'est pas disponible sur cet appareil.\"); return; }\n"
    "    boutonGeo.disabled = true; boutonGeo.classList.add('attente');\n"
    "    message('Recherche de votre position...');\n"
    "    navigator.geolocation.getCurrentPosition(async pos => {\n"
    "      boutonGeo.disabled = false; boutonGeo.classList.remove('attente');\n"
    "      const lat = pos.coords.latitude, lon = pos.coords.longitude;\n"
    "      let nom = 'Ma position';\n"
    "      try {\n"
    "        const r = await fetch(`https://data.geopf.fr/geocodage/reverse?lon=${lon.toFixed(5)}&lat=${lat.toFixed(5)}&limit=1`);\n"
    "        if (r.ok) {\n"
    "          const j = await r.json(), p = (j.features || [])[0];\n"
    "          if (p) nom = p.properties.city || p.properties.name || p.properties.label || nom;\n"
    "        }\n"
    "      } catch (e) {}\n"
    "      aller({ nom, lat, lon }, 13);\n"
    "    }, err => {\n"
    "      boutonGeo.disabled = false; boutonGeo.classList.remove('attente');\n"
    "      message(err.code === 1 ? \"Vous avez refusé la géolocalisation. Autorisez-la dans les réglages du navigateur pour ce site.\"\n"
    "        : err.code === 3 ? \"La position n'a pas été trouvée à temps. Réessayez dehors ou près d'une fenêtre.\"\n"
    "        : \"Position indisponible. Vérifiez que la localisation est activée sur l'appareil.\");\n"
    "    }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 });\n"
    "  });\n"
    "  carte.on('click', () => { liste.innerHTML = ''; });"
)

REMPLACEMENTS = [
    (CSS_OLD, CSS_NEW),
    (MOBILE_OLD, MOBILE_NEW),
    (HTML_OLD, HTML_NEW),
    (ALLER_OLD, ALLER_NEW),
    (CLIC_OLD, CLIC_NEW),
]


def main():
    with io.open(CHEMIN, encoding="utf-8", newline="") as f:
        texte = f.read()

    if "recherche-geo" in texte:
        print("Bouton déjà présent : rien à faire.")
        return 0

    for vieux, neuf in REMPLACEMENTS:
        n = texte.count(vieux)
        if n != 1:
            print("ECHEC : motif trouvé %d fois au lieu de 1 :\n%s" % (n, vieux[:120]))
            return 1
        texte = texte.replace(vieux, neuf)

    with io.open(CHEMIN, "w", encoding="utf-8", newline="") as f:
        f.write(texte)
    print("Patch appliqué : %d remplacements." % len(REMPLACEMENTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
