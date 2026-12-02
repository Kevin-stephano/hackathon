import csv
import math
import random
from dataclasses import replace
from pathlib import Path

try:
    from .graphiques import courbe_taux
    from .sac_a_dos import (
        charger_toutes,
        mesurer,
        normaliser,
        probabilite_exacte,
        qualites,
        solveur_budget,
    )
    from .verifications import (
        auto_verification,
        probabilite_uniforme,
        question1,
        question5,
        verifier_tirage_fixe,
    )
except ImportError:
    from graphiques import courbe_taux
    from sac_a_dos import (
        charger_toutes,
        mesurer,
        normaliser,
        probabilite_exacte,
        qualites,
        solveur_budget,
    )
    from verifications import (
        auto_verification,
        probabilite_uniforme,
        question1,
        question5,
        verifier_tirage_fixe,
    )


RACINE = Path(__file__).resolve().parent.parent
INSTANCES_DIR = RACINE / "instances"
RESULTATS_DIR = RACINE / "resultats"
FIGURES_DIR = RACINE / "figures"
GRAINES = (101, 202, 303)
NB_TENTATIVES = 300
BUDGET = 100
REGLAGES_PARTIE3 = [
    ("uniforme", "uniforme"),
    ("glouton_densite", 0.0),
    ("T=0,05", 0.05),
    ("T=0,15", 0.15),
    ("T=0,30", 0.30),
    ("T=0,70", 0.70),
    ("T=2", 2.0),
]
REGLAGES_APPROFONDISSEMENT = [
    ("uniforme", "uniforme"),
    ("glouton_densite", 0.0),
    ("softmax_T=0,15", 0.15),
]
FRACTIONS = (0.7, 0.9, 1.0)


def ecrire_csv(nom, lignes, colonnes):
    RESULTATS_DIR.mkdir(parents=True, exist_ok=True)
    chemin = RESULTATS_DIR / nom
    with chemin.open("w", newline="", encoding="utf-8") as flux:
        ecrivain = csv.DictWriter(flux, fieldnames=colonnes)
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
    return chemin


def lire_csv(nom):
    with (RESULTATS_DIR / nom).open(newline="", encoding="utf-8") as flux:
        return list(csv.DictReader(flux))


def taux(succes, tentatives):
    return succes / tentatives


def instance_par_nom(instances, nom):
    return next(instance for instance in instances if instance.nom == nom)


def partie1(instances):
    cours = instance_par_nom(instances, "cours_3")
    impossible = instance_par_nom(instances, "impossible_3")
    scores = qualites(cours, "densite")
    uniforme = []
    for instance in (cours, impossible):
        for graine in GRAINES:
            succes = mesurer(instance, graine, scores, "uniforme", NB_TENTATIVES)
            uniforme.append(
                {
                    "instance": instance.nom,
                    "graine": graine,
                    "tentatives": NB_TENTATIVES,
                    "succes": succes,
                    "taux": f"{taux(succes, NB_TENTATIVES):.6f}",
                }
            )
    ecrire_csv(
        "partie1_uniforme.csv",
        uniforme,
        ["instance", "graine", "tentatives", "succes", "taux"],
    )

    budget = []
    for instance in (cours, impossible):
        for graine in GRAINES:
            resultat = solveur_budget(instance, random.Random(graine), scores, "uniforme", BUDGET)
            temoin = "+".join(instance.noms[i] for i in resultat["temoins"]) or "-"
            budget.append(
                {
                    "instance": instance.nom,
                    "graine": graine,
                    "budget": BUDGET,
                    "reponse": resultat["reponse"],
                    "essais_utilises": resultat["essais"],
                    "temoins": temoin,
                    "poids": resultat["poids"],
                    "valeur": resultat["valeur"],
                }
            )
    ecrire_csv(
        "partie1_budget.csv",
        budget,
        ["instance", "graine", "budget", "reponse", "essais_utilises", "temoins", "poids", "valeur"],
    )
    return uniforme, budget


def partie2(instances):
    cours = instance_par_nom(instances, "cours_3")
    qualite = instance_par_nom(instances, "qualite_6")
    frequences = verifier_tirage_fixe(cours)
    ecrire_csv(
        "partie2_frequences.csv",
        [
            {
                "objet": ligne["objet"],
                "probabilite_attendue": f"{ligne['probabilite_attendue']:.6f}",
                "frequence_observee": f"{ligne['frequence_observee']:.6f}",
            }
            for ligne in frequences
        ],
        ["objet", "probabilite_attendue", "frequence_observee"],
    )

    reglages = [
        ("uniforme", "uniforme", "uniforme"),
        ("glouton_valeur", "valeur", 0.0),
        ("glouton_densite", "densite", 0.0),
    ]
    mesures = []
    for label, critere, temperature in reglages:
        scores = normaliser(qualites(qualite, critere if critere != "uniforme" else "densite"))
        for graine in GRAINES:
            succes = mesurer(qualite, graine, scores, temperature, NB_TENTATIVES)
            mesures.append(
                {
                    "reglage": label,
                    "critere": critere,
                    "temperature": str(temperature),
                    "graine": graine,
                    "tentatives": NB_TENTATIVES,
                    "succes": succes,
                    "taux": f"{taux(succes, NB_TENTATIVES):.6f}",
                }
            )
    ecrire_csv(
        "partie2_qualite.csv",
        mesures,
        ["reglage", "critere", "temperature", "graine", "tentatives", "succes", "taux"],
    )
    return frequences, mesures


def partie3(instances):
    compromis = instance_par_nom(instances, "compromis_10")
    scores = normaliser(qualites(compromis, "densite"))
    mesures = []
    for label, temperature in REGLAGES_PARTIE3:
        for graine in GRAINES:
            succes = mesurer(compromis, graine, scores, temperature, NB_TENTATIVES)
            mesures.append(
                {
                    "reglage": label,
                    "temperature": str(temperature),
                    "graine": graine,
                    "tentatives": NB_TENTATIVES,
                    "succes": succes,
                    "taux": f"{taux(succes, NB_TENTATIVES):.6f}",
                }
            )
    ecrire_csv(
        "partie3_compromis.csv",
        mesures,
        ["reglage", "temperature", "graine", "tentatives", "succes", "taux"],
    )

    agregats = {}
    for label, _ in REGLAGES_PARTIE3:
        lignes = [ligne for ligne in mesures if ligne["reglage"] == label]
        succes = sum(int(ligne["succes"]) for ligne in lignes)
        essais = sum(int(ligne["tentatives"]) for ligne in lignes)
        agregats[label] = {"succes": succes, "tentatives": essais, "taux": taux(succes, essais)}
    courbe = {label: agregats[label]["taux"] for label, _ in REGLAGES_PARTIE3}
    for label, temperature in REGLAGES_PARTIE3:
        if isinstance(temperature, float):
            courbe[temperature] = agregats[label]["taux"]
    courbe["uniforme"] = agregats["uniforme"]["taux"]
    grille = []
    for k in range(61):
        temperature = 10 ** (
            math.log10(0.005)
            + k * (math.log10(3.0) - math.log10(0.005)) / 60
        )
        grille.append((temperature, probabilite_exacte(compromis, scores, temperature)))
    courbe_taux(courbe, grille, FIGURES_DIR / "taux_succes_T.svg")
    return mesures, agregats


def approfondissement(instances):
    mesures = []
    for instance in instances:
        if not instance.famille:
            continue
        scores = normaliser(qualites(instance, "densite"))
        for fraction in FRACTIONS:
            cible = math.ceil(instance.optimum * fraction)
            variante = replace(instance, cible=cible)
            for label, temperature in REGLAGES_APPROFONDISSEMENT:
                for graine in GRAINES:
                    succes = mesurer(variante, graine, scores, temperature, NB_TENTATIVES)
                    mesures.append(
                        {
                            "famille": instance.famille,
                            "instance": instance.nom,
                            "n": len(instance.objets),
                            "fraction": f"{fraction:.0%}",
                            "cible": cible,
                            "reglage": label,
                            "temperature": str(temperature),
                            "graine": graine,
                            "tentatives": NB_TENTATIVES,
                            "succes": succes,
                            "taux": f"{taux(succes, NB_TENTATIVES):.6f}",
                        }
                    )
    ecrire_csv(
        "approfondissement.csv",
        mesures,
        [
            "famille",
            "instance",
            "n",
            "fraction",
            "cible",
            "reglage",
            "temperature",
            "graine",
            "tentatives",
            "succes",
            "taux",
        ],
    )
    return mesures


def main():
    instances = charger_toutes(INSTANCES_DIR)
    auto_verification(instances)
    cours = instance_par_nom(instances, "cours_3")
    print("Q1 :")
    for ligne in question1(cours):
        print(ligne)
    print(f"Prédiction uniforme cours_3 : {probabilite_uniforme(cours):.6f}")
    lignes5, choisi = question5(cours)
    print("Q5 :")
    for ligne in lignes5:
        print(ligne)
    print(f"Choisi pour u=0,60 : {cours.noms[choisi]}")

    partie1(instances)
    partie2(instances)
    _, agregats = partie3(instances)
    approfondissement(instances)
    print("Taux agrégés compromis_10 :")
    for label, donnees in agregats.items():
        print(f"{label}: {donnees['succes']}/{donnees['tentatives']} = {donnees['taux']:.6f}")
    print("Fichiers CSV et courbe générés dans resultats/ et figures/.")


if __name__ == "__main__":
    main()
