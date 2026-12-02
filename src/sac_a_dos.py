import json
import math
import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Instance:
    nom: str
    capacite: int
    cible: int
    optimum: int
    objets: tuple
    noms: tuple = ()
    famille: str = ""


def charger_instance(chemin):
    donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
    objets = tuple(tuple(objet) for objet in donnees["objets"])
    noms = tuple(donnees.get("noms", [f"o{i}" for i in range(len(objets))]))
    return Instance(
        nom=donnees["nom"],
        capacite=donnees["capacite"],
        cible=donnees["cible"],
        optimum=donnees["optimum"],
        objets=objets,
        noms=noms,
        famille=donnees.get("famille", ""),
    )


def charger_toutes(instances_dir):
    return [charger_instance(chemin) for chemin in sorted(Path(instances_dir).glob("*.json"))]


def totaux(instance, indices):
    poids = sum(instance.objets[i][0] for i in indices)
    valeur = sum(instance.objets[i][1] for i in indices)
    return poids, valeur


def valider(instance, indices):
    n = len(instance.objets)
    if any(not isinstance(i, int) or i < 0 or i >= n for i in indices):
        return False
    if len(set(indices)) != len(indices):
        return False
    poids, valeur = totaux(instance, indices)
    return poids <= instance.capacite and valeur >= instance.cible


def verdict(instance, indices):
    poids, valeur = totaux(instance, indices)
    if poids > instance.capacite:
        return f"REFUSÉ : poids {poids} > K {instance.capacite}"
    if valeur < instance.cible:
        return f"REFUSÉ : valeur {valeur} < V {instance.cible}"
    return "ACCEPTÉ"


def qualites(instance, critere):
    if critere == "valeur":
        return [float(v) for _, v in instance.objets]
    if critere == "densite":
        return [v / w for w, v in instance.objets]
    raise ValueError(f"critère inconnu : {critere}")


def normaliser(valeurs):
    mini, maxi = min(valeurs), max(valeurs)
    if mini == maxi:
        return [1.0 for _ in valeurs]
    return [(x - mini) / (maxi - mini) for x in valeurs]


def probabilites_softmax(scores, indices, temperature):
    m = max(scores[i] for i in indices)
    a = [math.exp((scores[i] - m) / temperature) for i in indices]
    total = sum(a)
    return [x / total for x in a]


def choisir(indices, scores, rng, temperature):
    if temperature == "uniforme":
        return rng.choice(indices)
    if temperature == 0:
        m = max(scores[i] for i in indices)
        meilleurs = [i for i in indices if scores[i] == m]
        return rng.choice(meilleurs)
    probs = probabilites_softmax(scores, indices, temperature)
    u = rng.random()
    cumul = 0.0
    for i, p in zip(indices, probs):
        cumul += p
        if cumul > u:
            return i
    return indices[-1]


def tentative(instance, rng, scores, temperature="uniforme"):
    selection = []
    pris = set()
    poids = 0
    valeur = 0
    while True:
        if valeur >= instance.cible:
            return tuple(selection) if valider(instance, selection) else None
        candidats = [
            j
            for j in range(len(instance.objets))
            if j not in pris and poids + instance.objets[j][0] <= instance.capacite
        ]
        if not candidats:
            return None
        j = choisir(candidats, scores, rng, temperature)
        selection.append(j)
        pris.add(j)
        w, v = instance.objets[j]
        poids += w
        valeur += v


def solveur_budget(instance, rng, scores, temperature, budget):
    for essai in range(1, budget + 1):
        witness = tentative(instance, rng, scores, temperature)
        if witness is not None:
            return {
                "reponse": "OUI",
                "essais": essai,
                "temoins": witness,
                "poids": totaux(instance, witness)[0],
                "valeur": totaux(instance, witness)[1],
            }
    return {"reponse": "INCONNU", "essais": budget, "temoins": (), "poids": 0, "valeur": 0}


def optimum_exact(instance):
    dp = [0] * (instance.capacite + 1)
    for w, v in instance.objets:
        for c in range(instance.capacite, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return max(dp)


def mesurer(instance, graine, scores, temperature, nb_tentatives):
    rng = random.Random(graine)
    succes = 0
    for _ in range(nb_tentatives):
        if tentative(instance, rng, scores, temperature) is not None:
            succes += 1
    return succes


def probabilite_exacte(instance, scores, temperature):
    n = len(instance.objets)
    if n > 20:
        raise ValueError("probabilité exacte réservée aux petites instances")
    if temperature <= 0:
        raise ValueError("température strictement positive attendue")

    @lru_cache(maxsize=None)
    def p(masque):
        poids = sum(instance.objets[i][0] for i in range(n) if masque >> i & 1)
        valeur = sum(instance.objets[i][1] for i in range(n) if masque >> i & 1)
        if valeur >= instance.cible:
            return 1.0
        candidats = [
            i
            for i in range(n)
            if not (masque >> i & 1)
            and poids + instance.objets[i][0] <= instance.capacite
        ]
        if not candidats:
            return 0.0
        probs = probabilites_softmax(scores, candidats, temperature)
        return sum(
            prob * p(masque | (1 << i))
            for i, prob in zip(candidats, probs)
        )

    return p(0)
