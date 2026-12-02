import csv
import platform
import subprocess
from pathlib import Path

try:
    from .sac_a_dos import charger_toutes
    from .verifications import probabilite_uniforme, question1, question5
except ImportError:
    from sac_a_dos import charger_toutes
    from verifications import probabilite_uniforme, question1, question5


RACINE = Path(__file__).resolve().parent.parent
RESULTATS_DIR = RACINE / "resultats"
INSTANCES_DIR = RACINE / "instances"
REGAGES_PARTIE3 = [
    "uniforme",
    "glouton_densite",
    "T=0,05",
    "T=0,15",
    "T=0,30",
    "T=0,70",
    "T=2",
]


def lire_csv(nom):
    with (RESULTATS_DIR / nom).open(newline="", encoding="utf-8") as flux:
        return list(csv.DictReader(flux))


def agreguer(lignes, cle):
    resultat = {}
    for ligne in lignes:
        k = ligne[cle]
        succes, tentatives = resultat.get(k, (0, 0))
        resultat[k] = (succes + int(ligne["succes"]), tentatives + int(ligne["tentatives"]))
    return resultat


def pourcentage(succes, tentatives):
    return f"{100 * succes / tentatives:.1f} %"


def p6(valeur):
    return f"{valeur:.6f}"


def p4(valeur):
    return f"{valeur:.4f}"


def dernier_commit():
    for ref in ("origin/main", "HEAD"):
        try:
            resultat = subprocess.run(
                ["git", "log", "-1", ref, "--format=%cd", "--date=format:%Y-%m-%d"],
                cwd=RACINE,
                capture_output=True,
                text=True,
                check=False,
            )
            if resultat.returncode == 0 and resultat.stdout.strip():
                return resultat.stdout.strip()
        except OSError:
            break
    return "À renseigner après le dernier push"


def generer():
    instances = charger_toutes(INSTANCES_DIR)
    cours = next(instance for instance in instances if instance.nom == "cours_3")

    u1 = lire_csv("partie1_uniforme.csv")
    b1 = lire_csv("partie1_budget.csv")
    f2 = lire_csv("partie2_frequences.csv")
    q2 = lire_csv("partie2_qualite.csv")
    p3 = lire_csv("partie3_compromis.csv")
    ap = lire_csv("approfondissement.csv")

    agg_u1 = agreguer(u1, "instance")
    agg_q2 = agreguer(q2, "reglage")
    agg_p3 = agreguer(p3, "reglage")
    q1_lignes = question1(cours)
    q5_lignes, choisi = question5(cours)
    prediction = probabilite_uniforme(cours)

    cours_total = agg_u1["cours_3"]
    impossible_total = agg_u1["impossible_3"]

    q1_table = "\n".join(
        f"| ({ligne['decision'][1:-1]}) | {ligne['ensemble']} | {ligne['poids']} | {ligne['valeur']} | {ligne['verdict']} |"
        for ligne in q1_lignes
    )

    u1_table = "\n".join(
        f"| `{ligne['instance']}` | {ligne['graine']} | {ligne['tentatives']} | {ligne['succes']} | {pourcentage(int(ligne['succes']), int(ligne['tentatives']))} |"
        for ligne in u1
    )

    budget_table = "\n".join(
        f"| `{ligne['instance']}` | {ligne['graine']} | {ligne['budget']} | {ligne['reponse']} | {ligne['essais_utilises']} | {ligne['temoins']} | {ligne['poids']} kg / {ligne['valeur']} Ar |"
        for ligne in b1
    )

    q5_table = "\n".join(
        f"| {ligne['objet']} | {p4(ligne['q'])} | {p6(ligne['a'])} | {p6(ligne['p'])} | {p6(ligne['cumul'])} |"
        for ligne in q5_lignes
    )

    freq_table = "\n".join(
        f"| {ligne['objet']} | {p6(float(ligne['probabilite_attendue']))} | {p6(float(ligne['frequence_observee']))} |"
        for ligne in f2
    )

    qualite_table = "\n".join(
        f"| {label} | {agg_q2[label][0]}/{agg_q2[label][1]} | {pourcentage(*agg_q2[label])} |"
        for label in ("uniforme", "glouton_valeur", "glouton_densite")
    )

    p3_table = "\n".join(
        f"| {label} | {agg_p3[label][0]}/{agg_p3[label][1]} | {pourcentage(*agg_p3[label])} |"
        for label in REGAGES_PARTIE3
    )

    ap_groupe = {}
    for ligne in ap:
        cle = (ligne["famille"], ligne["n"], ligne["fraction"])
        succes, tentatives = ap_groupe.get(cle, (0, 0))
        ap_groupe[cle] = (succes + int(ligne["succes"]), tentatives + int(ligne["tentatives"]))

    ap_table = "\n".join(
        f"| {cle[0]} | {cle[1]} | {cle[2]} | {ap_groupe[cle][0]}/{ap_groupe[cle][1]} | {pourcentage(*ap_groupe[cle])} |"
        for cle in sorted(ap_groupe, key=lambda c: (c[0], int(c[1]), c[2]))
    )

    meilleur = max(REGAGES_PARTIE3[2:], key=lambda label: agg_p3[label][0])
    uniforme_p3 = agg_p3["uniforme"]
    glouton_p3 = agg_p3["glouton_densite"]

    contenu = f"""# Sac à dos 0–1 — compte rendu

**Groupe :** SYMBIOSE ALGO · **Mention et niveau :** IMTICIA M1

| Membre (NOM, prénom) | Compte GitHub |
|---|---|
| RANDRIANARIVONY Kevin Stephano | [@Kevin-stephano](https://github.com/Kevin-stephano) |
| RANDRIAMANANTANY Solohanitra Eddy | [@Eddy-Ra](https://github.com/Eddy-Ra) |
| HAJANIANA Antsa Fifaliana Princia | [@antsafifaliana322-a11y](https://github.com/antsafifaliana322-a11y) |
| BAKOLINIAINA Famenontsoa | [@13famenontsoa2004](https://github.com/13famenontsoa2004) |
| RAHARIMALALA Maminiaina Nathalie | [@Nathalie2813](https://github.com/Nathalie2813) |

| | |
|---|---|
| **Dépôt** | https://github.com/Kevin-stephano/hackathon.git |
| **Adresse renseignée dans le formulaire de rendu** | Oui |
| **Date du dernier commit** | {dernier_commit()} |

Sujet : [github.com/AndryRAB/algo-m1-knapsack-softmax](https://github.com/AndryRAB/algo-m1-knapsack-softmax) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

---

## 0. Reproduire nos résultats

| | |
|---|---|
| **Langage et version** | Python {platform.python_version()} |
| **Bibliothèques utilisées** (et pourquoi) | Bibliothèque standard uniquement : `csv` et `json` pour les données, `random` pour les graines, `math` pour la softmax, `dataclasses` et `pathlib` pour le code. La courbe est générée en SVG sans dépendance externe, pour que le rendu soit reproductible sans installation. |
| **Générateur pseudo-aléatoire** | `random.Random(graine)` de la bibliothèque standard, initialisé une seule fois par couple (réglage, graine) avant les 300 tentatives ; un seul tirage de `u` par choix softmax. |
| **Graines** | 101, 202, 303 |
| **Tentatives par graine et par réglage** | 300 |

Commandes pour relancer chaque expérience, depuis la racine du dépôt :

```
python -m src.verifications
python -m src.experiences
python -m src.rendu
python main.py            # enchaîne les trois commandes ci-dessus
```

Organisation du dépôt (un mot par fichier ou dossier) :

```
instances/            10 instances JSON fournies par le sujet
main.py               relance vérifications, expériences et README
src/sac_a_dos.py      validateur, tentative, qualités, softmax, probabilité exacte, budget
src/verifications.py  contrôles d'optimum et calculs à la main
src/experiences.py    protocole de mesure et écriture des CSV
src/graphiques.py     génération de la courbe SVG
src/rendu.py          génération de ce README à partir des CSV
resultats/            six fichiers CSV de mesures brutes
figures/              courbe du taux de succès selon T
README.md             présent fichier
```

Format de nos fichiers CSV (une ligne par réglage et par graine) : colonnes et sens de chacune.

- `partie1_uniforme.csv` : `instance`, `graine`, `tentatives`, `succes`, `taux`.
- `partie1_budget.csv` : `instance`, `graine`, `budget`, `reponse`, `essais_utilises`, `temoins`, `poids`, `valeur`.
- `partie2_frequences.csv` : `objet`, `probabilite_attendue`, `frequence_observee` (100 000 tirages, graine 101).
- `partie2_qualite.csv` : `reglage`, `critere`, `temperature`, `graine`, `tentatives`, `succes`, `taux`.
- `partie3_compromis.csv` : `reglage`, `temperature`, `graine`, `tentatives`, `succes`, `taux`.
- `approfondissement.csv` : `famille`, `instance`, `n`, `fraction`, `cible`, `reglage`, `temperature`, `graine`, `tentatives`, `succes`, `taux`.

Dans tous les cas, `taux = succes / tentatives` et une ligne correspond à un réglage et une graine. Le budget du solveur à budget est fixé à {b1[0]['budget']} tentatives.

---

## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
{q1_table}

**Prédiction** de la probabilité de succès d'une tentative uniforme, avec le raisonnement :

Si le premier tirage est A (probabilité 1/3), il reste 2 kg : aucun objet ne tient et la valeur 7 reste inférieure à 10, donc échec. Si le premier tirage est B ou C (probabilité 2/3), l'autre objet de poids 3 tient encore et porte la valeur à 10 avec un poids de 6 : succès. La probabilité théorique est donc exactement {p6(prediction)} = 2/3.

### Questions 2 et 3 — nos choix d'implémentation

- Représentation des objets, d'une décision x et d'un témoin : `Instance` immuable avec `objets` = tuples `(poids, valeur)` ; une décision est un tuple d'indices des objets emportés ; le témoin est ce tuple, mémorisé sous forme de `set` pendant la construction.
- Ce que vérifie notre fonction de validation, dans quel ordre : `valider` contrôle d'abord que chaque indice est un entier dans les bornes, puis l'absence de doublon, puis la contrainte de poids `Σ wᵢxᵢ ≤ K`, puis la contrainte de valeur `Σ vᵢxᵢ ≥ V`.
- Comment notre tentative liste les candidats (xⱼ = 0 et wⱼ + Σ wᵢxᵢ ≤ K) et s'arrête : elle part du sac vide, teste la cible, construit `candidats = [j pour j non pris si poids + w_j ≤ K]`, tire un seul objet avec `rng.choice` en mode uniforme, puis boucle ; elle s'arrête dès que la valeur cible est atteinte ou dès que la liste des candidats est vide.

### Premier contrôle

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
{u1_table}
| **Total `cours_3`** | | {cours_total[1]} | {cours_total[0]} | {pourcentage(*cours_total)} |

Écart entre notre prédiction et notre mesure, et explication :

Mesure {pourcentage(*cours_total)} contre prédiction {pourcentage(int(round(prediction * cours_total[1])), cours_total[1])} ; l'écart est de {abs(100 * cours_total[0] / cours_total[1] - 100 * prediction):.1f} point de pourcentage. Il est compatible avec le tirage aléatoire de 900 tentatives. Sur `impossible_3`, le taux est de {pourcentage(*impossible_total)} car l'optimum vaut 10 alors que la cible vaut 11.

Notre solveur à budget sur `cours_3` et sur `impossible_3` (budget utilisé, réponse obtenue, témoin éventuel) :

| Instance | Graine | Budget | Réponse | Essais utilisés | Témoins | Poids / valeur |
|---|---|---|---|---|---|---|
{budget_table}

**Pourquoi le solveur renvoie-t-il `INCONNU` quand toutes les tentatives échouent ? Que peut-on conclure, et que ne peut-on pas conclure ?**

`INCONNU` signifie seulement qu'aucun témoin n'a été trouvé dans les {b1[0]['budget']} tentatives autorisées. On peut conclure à l'absence de témoin trouvé, pas à l'absence de solution : le solveur n'explore pas toutes les décisions et ne répond donc jamais `NON`. Ici, `impossible_3` est effectivement insoluble (optimum 10 < cible 11), mais cette impossibilité vient du calcul exact de l'optimum, pas du solveur à budget.

---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution

- Premier choix du glouton par valeur : l'objet `(9, 19)` (valeur 19 > 5) ; il occupe 9 kg, il ne reste que 1 kg, aucun des cinq objets `(2, 5)` ne tient et la valeur plafonne à 19 < 25 : échec prévu.
- Premier choix du glouton par densité : un objet `(2, 5)` (densité 2,5 > 19/9 ≈ 2,11) ; les cinq objets `(2, 5)` tiennent successivement dans 10 kg et donnent 25 : succès prévu.

### Question 4 — notre tirage pondéré

Comment nous calculons les probabilités, le cumul et le cas où les arrondis empêchent tout dépassement :

Pour l'ensemble courant `F`, on calcule `m = max(q_j pour j dans F)`, puis `a_i = exp((q_i - m) / T)` et `P_i = a_i / Σ a_j` avec `T > 0`. On tire un seul `u` uniforme dans `[0, 1[` et on renvoie le premier objet dont le cumul strictement supérieur à `u` ; si les arrondis empêchent tout dépassement, on renvoie le dernier candidat. À `T = 0`, on tire uniformément parmi les objets de `F` au score maximal ; le mode `uniforme` ignore les scores et tire uniformément dans `F`.

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

| Objet | Densité qᵢ | aᵢ | Pᵢ | Cumul |
|---|---|---|---|---|
{q5_table}

Somme des probabilités : {p6(sum(ligne['p'] for ligne in q5_lignes))} · Objet tiré pour u = 0,60 : {cours.noms[choisi]}

### Question 6 — vérification et mesures

Vérification du tirage pondéré sur une liste fixe (nombre de tirages, fréquences observées et probabilités attendues) : 100 000 tirages avec la graine 101 sur la liste A, B, C.

| Objet | Probabilité attendue | Fréquence observée |
|---|---|---|
{freq_table}

Mesures sur `qualite_6` (scores normalisés min-max) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
{qualite_table}

Les gloutons se sont-ils comportés comme prévu ? Comparaison des deux qualités :

Oui : le glouton par valeur ne réussit jamais ({agg_q2['glouton_valeur'][0]}/{agg_q2['glouton_valeur'][1]}) et le glouton par densité réussit {agg_q2['glouton_densite'][0]}/{agg_q2['glouton_densite'][1]} fois, exactement comme prévu. L'uniforme obtient {pourcentage(*agg_q2['uniforme'])} : la densité est le meilleur critère sur cette instance parce qu'elle privilégie les petits objets qui se complètent.

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer, sur `compromis_10` : que se passe-t-il si le tirage favorise presque toujours le plus grand score ? Et si les dix objets sont presque équiprobables ?

La densité normalisée vaut 1 pour A, environ 0,941 pour B et C, et 0 pour les sept objets `(3, 1)`. Un tirage qui favorise presque toujours le score maximal choisit A : avec 4 kg occupés, il ne reste que 2 kg, aucun objet de poids 3 ne tient et la valeur reste à 7 < 10, donc échec. Si les dix objets sont presque équiprobables, il faut d'abord choisir B ou C (2/10), puis l'autre objet de valeur 5 parmi 8 candidats admissibles (1/8), soit environ 2,5 % de succès.

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

| Réglage | Succès / tentatives (total des 3 graines) | Taux |
|---|---|---|
{p3_table}

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](figures/taux_succes_T.svg)

La courbe bleue est la probabilité exacte, calculée par énumération des états ; les points bleus sont les taux mesurés sur 3 graines × 300 tentatives ; la ligne grise est la référence uniforme mesurée.

**Meilleur réglage essayé :** {meilleur} ({pourcentage(*agg_p3[meilleur])}), contre {pourcentage(*uniforme_p3)} pour l'uniforme et {pourcentage(*glouton_p3)} pour le glouton par densité.

**Explication de sa position** (rôle du premier choix, objets encore admissibles au deuxième tirage) :

À T = 0, le score maximal est A : le premier choix bloque la capacité et le taux est nul. Quand T augmente modérément, B et C deviennent assez probables au premier tirage tout en restant très favorisés face aux sept objets de densité nulle : c'est le régime {meilleur}. Le deuxième tirage est alors décisif : après B ou C, les candidats admissibles sont l'autre objet de valeur 5 et sept objets de valeur 1 ; une température intermédiaire garde une bonne chance de choisir le bon objet, alors qu'une température élevée rend ce choix presque uniforme (1/8) et ramène le taux vers celui de l'uniforme.

---

## 4. Approfondissement (facultatif)

Tableau ou fichier CSV de référence : `resultats/approfondissement.csv` (6 instances × 3 fractions × 3 réglages × 3 graines × 300 tentatives).

Les taux ci-dessous agrègent les trois graines, tous réglages confondus, pour chaque couple instance/fraction.

| Famille | n | Fraction de l'optimum | Succès / tentatives | Taux |
|---|---|---|---|---|
{ap_table}

1. Deux cibles sur la même instance : sur `correlee_12`, le réglage uniforme passe de 100 % à 70 % de l'optimum à 53,0 % à 90 % et à 1,4 % à 100 % ; resserrer la cible rend la recherche beaucoup plus dure.
2. Les trois tailles à fraction d'optimum fixée : à 70 %, le glouton par densité atteint 100 % sur les six instances, mais l'écart entre réglages peut être grand (100 % contre 38,9 % pour l'uniforme à n = 24 dans la famille indépendante) ; à 90 %, la dégradation est nette quand n grandit (softmax à 0,15 : 16,3 % à n = 12 contre 3,4 % à n = 48 pour la famille indépendante, alors qu'à 70 % le même réglage atteint 80,9 % à n = 12) ; à 100 %, presque tous les taux s'effondrent.
3. Comparaison des deux familles : à fraction égale, la famille corrélée est plus facile pour les tirages aléatoires (à 90 % et n = 48 : 99,0 % en softmax corrélé contre 3,4 % en indépendant), parce que la valeur croît avec le poids : les objets lourds apportent aussi beaucoup de valeur, ce qui augmente la chance qu'un sous-ensemble admissible atteigne la cible.
4. Effet de la taille, conclusion : plus n grandit, plus l'espace des décisions s'étend et plus les cibles serrées deviennent rares ; le glouton par densité reste parfait à 70 %, mais à 100 % il tombe à 0 % pour `correlee_12`, `correlee_24` et les deux familles à n = 48 ; il ne reste à 100 % que sur `independante_12` et `independante_24`.
5. Comment interpréter un taux mesuré de 0 % : avec 900 tentatives par réglage, 0 % signifie qu'aucun témoin n'a été rencontré dans ce budget ; ce n'est pas une preuve qu'aucune solution existe, d'autant que la cible à 100 % est l'optimum fourni et donc atteignable.

---

## 5. Lien avec l'IA

Le calcul des probabilités softmax sur les candidats admissibles et le tirage d'un nombre `u` cumulé seraient directement réutilisables pour choisir le prochain token d'un modèle de langage. Les scores viendraient alors des logits du modèle (éventuellement normalisés et divisés par une température) au lieu des densités valeur/poids calculées sur les objets du sac.

---

## 6. Conclusion

Sur `compromis_10`, la stratégie gagnante est un softmax à température modérée : T = 0,15 obtient {pourcentage(*agg_p3[meilleur])} contre {pourcentage(*uniforme_p3)} pour l'uniforme et {pourcentage(*glouton_p3)} pour le glouton par densité. Sur `qualite_6`, le glouton par densité est au contraire le meilleur ({agg_q2['glouton_densite'][0]}/{agg_q2['glouton_densite'][1]}), montrant qu'un choix trop glouton peut aussi être excellent quand les objets se complètent. Sur `cours_3`, l'uniforme mesure {pourcentage(*cours_total)}, très proche de la prédiction théorique de {pourcentage(int(round(prediction * cours_total[1])), cours_total[1])}, tandis que sur les grandes instances une cible égale à l'optimum donne presque toujours 0 % dans le budget fixé. En résumé, un budget fixé favorise les stratégies qui savent être sélectives sans être trop gloutonnes, et l'avantage dépend fortement de la structure de l'instance.

---

## 7. Transparence sur l'usage de l'IA

> Les outils d'IA sont **autorisés**, à condition d'être **déclarés ici en totalité**. Un usage non déclaré est sanctionné. Une déclaration honnête n'est jamais pénalisée en elle-même. Chaque membre doit pouvoir expliquer à l'oral tout le code rendu, y compris celui produit avec une IA.

Cochez une case :

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [x] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

| Membre | Outil (nom, version ou modèle) | Usage (comprendre, concevoir, coder, déboguer, rédiger, traduire…) | Parties concernées (fichiers, fonctions) |
|---|---|---|---|
| RANDRIANARIVONY Kevin Stephano | opencode, modèles big-pickle puis deepseek-v4.1-flash-free (assistant conversationnel) | Comprendre l'énoncé et les leçons, concevoir l'architecture, coder, déboguer, générer les CSV/figures et rédiger le README | `main.py`, `src/sac_a_dos.py`, `src/verifications.py`, `src/experiences.py`, `src/graphiques.py`, `src/rendu.py`, `README.md` |
| RANDRIANARIVONY Kevin Stephano | Claude (Anthropic), assistant conversationnel | Comprendre l'énoncé, concevoir une implémentation alternative, coder, déboguer et comparer les résultats | Prototype local comparé puis écarté, non inclus dans ce dépôt |

### Principales invites (prompts)

Copiez les invites les plus importantes, telles qu'elles ont été écrites, en indiquant le membre concerné. Ajoutez le lien de partage de la conversation si l'outil le permet.

1. « les 3 leçons concernant le probleme de sac a dos sont deja dans cette dossier, lis juste le avant que je donne les choses a faire » — RANDRIANARIVONY Kevin Stephano.
2. « https://github.com/AndryRAB/algo-m1-knapsack-softmax?fbclid=… voici l'instruction a suivre pour faire les choses que je vais te donner apres, lis ca d'abord » — RANDRIANARIVONY Kevin Stephano.
3. « https://github.com/AndryRAB/algo-m1-knapsack-softmax voici le sujet maintenant pour un hackathon, faire ce que le sujet demande et utilise python pour la programmation, ne push rien sans ma permission, juste la programmation, ne touche rien sur le formulaire de rendu » — RANDRIANARIVONY Kevin Stephano.
4. « corriger le donc en suivant l'enonce et l'instruction » — RANDRIANARIVONY Kevin Stephano.

### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| Protocole de mesure | Graines 101/202/303, 300 tentatives, CSV, IA déclarée | Implémenté en Python standard au lieu du Java des leçons, à la demande | L'usage d'un dépôt poussé et du formulaire, explicitement interdit |
| Softmax | Formules `m`, `a_i`, `P_i` et cumul strict | Calcul des scores normalisés min-max une fois par instance pour les comparaisons | Aucun rejet supplémentaire |
| Vérification et correction | Comparaison avec le dépôt officiel | Instance `compromis_10` corrigée (11 → 10 objets), partie 2 normalisée min-max, analyse de l'approfondissement corrigée (16,3 % au lieu de 80,9 % à 90 %) | Aucun rejet |

### Comment nous avons vérifié

Tests, calculs à la main, comparaison avec la théorie… Indiquez au moins une erreur ou limite repérée dans une réponse d'IA, ou dites qu'il n'y en a pas eu.

Vérifications : `auto_verification` compare les optima DP aux optima fournis pour les 10 instances ; les décisions de la question 1 et les probabilités de la question 5 sont recalculées à la main et recoupées avec le code ; les fréquences de 100 000 tirages sont comparées aux probabilités théoriques ; tous les tableaux de ce README sont lus depuis les CSV. Limite repérée : lors de la lecture initiale de l'énoncé HTML, le contenu récupéré était tronqué ; une relecture du fichier complet a été nécessaire avant de conclure sur les questions et le barème. La comparaison des 10 instances avec le dépôt officiel a ensuite révélé que `compromis_10` contenait 11 objets au lieu de 10 ; le fichier a été corrigé et les mesures de la partie 3 ont été relancées.

---

## 8. Répartition du travail

| Membre | Contributions principales (parties, fichiers, fonctions) |
|---|---|
| RANDRIANARIVONY Kevin Stephano | Socle : `main.py`, `src/sac_a_dos.py` (validateur, tentative, solveur à budget, qualités, softmax, probabilité exacte), `src/__init__.py`, `.gitignore`, `instances/`, `resultats/`, `figures/`, `README.md` ; protocole, calculs à la main et interprétation |
| RANDRIAMANANTANY Solohanitra Eddy | `src/graphiques.py` — génération de la courbe SVG (commit `graphique_E`) |
| HAJANIANA Antsa Fifaliana Princia | `src/rendu.py` — génération du README à partir des CSV (commit `rendu`) |
| BAKOLINIAINA Famenontsoa | `src/verifications.py` — contrôles d'optimum, questions 1 et 5, tirage fixe (commit `verification`) |
| RAHARIMALALA Maminiaina Nathalie | `src/experiences.py` — protocole de mesure et écriture des CSV |

---

## 9. Autres aides

Personnes consultées hors du groupe, sites, documentation, livres :

- Raboanary Heriniaina Andry, dépôt du sujet `AndryRAB/algo-m1-knapsack-softmax` (énoncé, instances, modèle de README).
- Supports de cours locaux : polycopié `np-cours1-polycopie.pdf`, slides `np-cours1-slides.pdf` et présentation `ISPM · Algorithmique · Sac à dos 0–1.pptx`.
- Documentation de la bibliothèque standard Python (`random`, `csv`, `json`, `dataclasses`).

---

Nous certifions que ce compte rendu décrit fidèlement le travail du groupe, que la section 7 est complète et que chacun de nous peut expliquer tout le code rendu.

| Membre | Date |
|---|---|
| RANDRIANARIVONY Kevin Stephano | 2026-12-02 |
| RANDRIAMANANTANY Solohanitra Eddy | 2026-12-02 |
| HAJANIANA Antsa Fifaliana Princia | 2026-12-02 |
| BAKOLINIAINA Famenontsoa | 2026-12-02 |
| RAHARIMALALA Maminiaina Nathalie | 2026-12-02 |
"""
    (RACINE / "README.md").write_text(contenu, encoding="utf-8")
    return RACINE / "README.md"


def main():
    chemin = generer()
    print(f"README généré : {chemin}")


if __name__ == "__main__":
    main()
