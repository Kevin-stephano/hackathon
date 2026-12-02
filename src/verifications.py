import math
import random
from functools import lru_cache
from pathlib import Path

try:
    from .sac_a_dos import (
        charger_toutes,
        choisir,
        normaliser,
        optimum_exact,
        probabilites_softmax,
        qualites,
        totaux,
        valider,
        verdict,
    )
except ImportError:
    from sac_a_dos import (
        charger_toutes,
        choisir,
        normaliser,
        optimum_exact,
        probabilites_softmax,
        qualites,
        totaux,
        valider,
        verdict,
    )


def controle_instances(instances):
    lignes = []
    for instance in instances:
        calcule = optimum_exact(instance)
        ok = calcule == instance.optimum
        if instance.famille:
            ok = ok and instance.capacite == sum(w for w, _ in instance.objets) // 2
        lignes.append((instance.nom, instance.optimum, calcule, ok))
    if not all(ligne[3] for ligne in lignes):
        raise AssertionError("Les optima fournis ne correspondent pas au calcul exact")
    return lignes


def question1(instance):
    decisions = [(0, 1), (0,), (1, 2)]
    lignes = []
    for indices in decisions:
        poids, valeur = totaux(instance, indices)
        noms = "+".join(instance.noms[i] for i in indices)
        lignes.append(
            {
                "decision": str(tuple(1 if i in indices else 0 for i in range(len(instance.objets)))),
                "ensemble": noms,
                "poids": poids,
                "valeur": valeur,
                "verdict": verdict(instance, indices),
            }
        )
    return lignes


def probabilite_uniforme(instance):
    n = len(instance.objets)

    @lru_cache(maxsize=None)
    def prob(selection):
        poids, valeur = totaux(instance, selection)
        if valeur >= instance.cible:
            return 1.0 if valider(instance, selection) else 0.0
        candidats = [
            j
            for j in range(n)
            if j not in selection and poids + instance.objets[j][0] <= instance.capacite
        ]
        if not candidats:
            return 0.0
        return sum(prob(tuple(sorted(selection + (j,)))) for j in candidats) / len(candidats)

    return prob(())


def question5(instance, temperature=0.1, u=0.60):
    scores = qualites(instance, "densite")
    indices = list(range(len(instance.objets)))
    probs = probabilites_softmax(scores, indices, temperature)
    m = max(scores)
    lignes = []
    cumul = 0.0
    choisi = indices[-1]
    for i, nom, q, p in zip(indices, instance.noms, scores, probs):
        a = math.exp((q - m) / temperature)
        cumul += p
        if cumul > u and choisi == indices[-1]:
            choisi = i
        lignes.append(
            {
                "objet": nom,
                "q": q,
                "a": a,
                "p": p,
                "cumul": cumul,
            }
        )
    total = sum(ligne["p"] for ligne in lignes)
    if abs(total - 1.0) > 1e-9:
        raise AssertionError("La distribution de probabilités ne totalise pas 1")
    return lignes, choisi


def verifier_tirage_fixe(instance, graine=101, nb_tirages=100000, temperature=0.1):
    scores = qualites(instance, "densite")
    indices = list(range(len(instance.objets)))
    probs = probabilites_softmax(scores, indices, temperature)
    rng = random.Random(graine)
    comptages = {i: 0 for i in indices}
    for _ in range(nb_tirages):
        comptages[choisir(indices, scores, rng, temperature)] += 1
    return [
        {
            "objet": instance.noms[i],
            "probabilite_attendue": probs[k],
            "frequence_observee": comptages[i] / nb_tirages,
        }
        for k, i in enumerate(indices)
    ]


def auto_verification(instances):
    controle_instances(instances)
    cours = next(instance for instance in instances if instance.nom == "cours_3")
    _, choisi = question5(cours)
    if cours.noms[choisi] != "B":
        raise AssertionError("u = 0,60 doit sélectionner B")
    if abs(probabilite_uniforme(cours) - 2 / 3) > 1e-9:
        raise AssertionError("La prédiction uniforme de cours_3 doit valoir 2/3")
    if max(normaliser([1.0, 1.0, 1.0])) != 1.0:
        raise AssertionError("La normalisation de scores égaux doit donner 1")
    return True


def main():
    instances = charger_toutes(Path(__file__).resolve().parent.parent / "instances")
    print("Contrôles automatiques :", auto_verification(instances))
    cours = next(instance for instance in instances if instance.nom == "cours_3")
    print("Question 1 :")
    for ligne in question1(cours):
        print(ligne)
    print("Prédiction uniforme cours_3 :", probabilite_uniforme(cours))
    lignes, choisi = question5(cours)
    print("Question 5 :")
    for ligne in lignes:
        print(ligne)
    print("Objet tiré pour u = 0,60 :", cours.noms[choisi])


if __name__ == "__main__":
    main()
