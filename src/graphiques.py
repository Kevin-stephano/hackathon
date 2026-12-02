import math


def courbe_taux(agregats, grille, chemin):
    largeur = 1000
    hauteur = 640
    marge_gauche = 85
    marge_droite = 40
    marge_haut = 50
    marge_bas = 150
    x_max = 3.0
    linthresh = 0.01
    y_max = 60.0
    police = "DejaVu Sans, Calibri, Segoe UI, sans-serif"

    def echelle_x(t):
        return math.log10(1 + t / linthresh) if t > 0 else 0.0

    def px(t):
        return marge_gauche + echelle_x(t) / echelle_x(x_max) * (
            largeur - marge_gauche - marge_droite
        )

    def py(taux):
        return hauteur - marge_bas - (100 * taux / y_max) * (
            hauteur - marge_haut - marge_bas
        )

    temperatures = sorted(t for t in agregats if isinstance(t, float) and t > 0)
    mesures = [(0.0, agregats["glouton_densite"])] + [
        (t, agregats[t]) for t in temperatures
    ]
    meilleur_t, meilleur_taux = max(mesures, key=lambda item: item[1])
    uniforme = agregats["uniforme"]
    courbe_points = " ".join(f"{px(t):.1f},{py(p):.1f}" for t, p in grille)
    elements = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{marge_gauche}" y="32" font-family="{police}" font-size="20" fill="#1f2a24">compromis_10 : taux de succès en fonction de T</text>',
    ]

    for valeur in (0, 10, 20, 30, 40, 50):
        y = py(valeur / 100)
        elements.append(
            f'<line x1="{marge_gauche}" y1="{y:.1f}" x2="{largeur - marge_droite}" y2="{y:.1f}" stroke="#e5e7eb" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{marge_gauche - 12}" y="{y + 4:.1f}" text-anchor="end" font-family="{police}" font-size="12" fill="#5b6b62">{valeur}</text>'
        )
        elements.append(
            f'<line x1="{marge_gauche - 5}" y1="{y:.1f}" x2="{marge_gauche}" y2="{y:.1f}" stroke="#1f2a24" stroke-width="1"/>'
        )

    ticks = [
        (0.0, "0", "(glouton)"),
        (0.05, "0,05", None),
        (0.15, "0,15", None),
        (0.30, "0,30", None),
        (0.70, "0,70", None),
        (2.0, "2", None),
    ]
    for t, etiquette, sous_etiquette in ticks:
        x = px(t)
        elements.append(
            f'<line x1="{x:.1f}" y1="{hauteur - marge_bas}" x2="{x:.1f}" y2="{hauteur - marge_bas + 6}" stroke="#1f2a24" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{hauteur - marge_bas + 24}" text-anchor="middle" font-family="{police}" font-size="12" fill="#1f2a24">{etiquette}</text>'
        )
        if sous_etiquette:
            elements.append(
                f'<text x="{x:.1f}" y="{hauteur - marge_bas + 42}" text-anchor="middle" font-family="{police}" font-size="12" fill="#5b6b62">{sous_etiquette}</text>'
            )

    y_uniforme = py(uniforme)
    elements.append(
        f'<line x1="{marge_gauche}" y1="{y_uniforme:.1f}" x2="{largeur - marge_droite}" y2="{y_uniforme:.1f}" stroke="#6b7280" stroke-width="1.5" stroke-dasharray="6 4"/>'
    )
    elements.append(
        f'<polyline points="{courbe_points}" fill="none" stroke="#2a6fdb" stroke-opacity="0.55" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    )
    for t, taux in mesures:
        elements.append(
            f'<circle cx="{px(t):.1f}" cy="{py(taux):.1f}" r="5.5" fill="#2a6fdb" stroke="white" stroke-width="1.5"/>'
        )

    bx, by = px(meilleur_t), py(meilleur_taux)
    meilleur_texte = f"{meilleur_t:g}".replace(".", ",")
    meilleur_taux_texte = f"{meilleur_taux * 100:.1f} %".replace(".", ",")
    elements.append(
        f'<text x="{bx + 12:.1f}" y="{by - 32:.1f}" font-family="{police}" font-size="13" fill="#1f2a24">meilleur : T = {meilleur_texte}</text>'
    )
    elements.append(
        f'<text x="{bx + 12:.1f}" y="{by - 16:.1f}" font-family="{police}" font-size="13" fill="#1f2a24">{meilleur_taux_texte}</text>'
    )

    elements.append(
        f'<line x1="{marge_gauche}" y1="{marge_haut}" x2="{marge_gauche}" y2="{hauteur - marge_bas}" stroke="#1f2a24" stroke-width="1.5"/>'
    )
    elements.append(
        f'<line x1="{marge_gauche}" y1="{hauteur - marge_bas}" x2="{largeur - marge_droite}" y2="{hauteur - marge_bas}" stroke="#1f2a24" stroke-width="1.5"/>'
    )
    centre_x = marge_gauche + (largeur - marge_gauche - marge_droite) / 2
    centre_y = marge_haut + (hauteur - marge_haut - marge_bas) / 2
    elements.append(
        f'<text x="{centre_x:.1f}" y="{hauteur - 90}" text-anchor="middle" font-family="{police}" font-size="14" fill="#1f2a24">Température T (échelle logarithmique, densités normalisées)</text>'
    )
    elements.append(
        f'<text x="28" y="{centre_y:.1f}" transform="rotate(-90 28 {centre_y:.1f})" text-anchor="middle" font-family="{police}" font-size="14" fill="#1f2a24">Taux de succès (%)</text>'
    )

    legende_y = 600
    elements.append(
        f'<line x1="100" y1="{legende_y}" x2="140" y2="{legende_y}" stroke="#2a6fdb" stroke-opacity="0.55" stroke-width="2"/>'
    )
    elements.append(
        f'<text x="150" y="{legende_y + 4}" font-family="{police}" font-size="13" fill="#1f2a24">probabilité exacte</text>'
    )
    elements.append(
        f'<circle cx="370" cy="{legende_y}" r="5.5" fill="#2a6fdb" stroke="white" stroke-width="1.5"/>'
    )
    elements.append(
        f'<text x="385" y="{legende_y + 4}" font-family="{police}" font-size="13" fill="#1f2a24">mesuré (3 graines × 300 tentatives)</text>'
    )
    elements.append(
        f'<line x1="710" y1="{legende_y}" x2="750" y2="{legende_y}" stroke="#6b7280" stroke-width="1.5" stroke-dasharray="6 4"/>'
    )
    elements.append(
        f'<text x="760" y="{legende_y + 4}" font-family="{police}" font-size="13" fill="#1f2a24">référence uniforme (mesurée)</text>'
    )
    elements.append("</svg>")

    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(elements) + "\n", encoding="utf-8")
    return chemin
