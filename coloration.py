# ================================================================
# COLORATION.PY — Algorithmes Welsh-Powell et DSATUR
#
# PRINCIPE DE LA COLORATION DE GRAPHE :
#   Attribuer à chaque sommet (UE) une couleur (créneau) de sorte
#   que deux sommets voisins (en conflit) n'aient jamais
#   la même couleur.
#   → Chaque couleur = un créneau horaire distinct.
#
# WELSH-POWELL :
#   Trier les UE par degré décroissant, puis attribuer
#   la plus petite couleur non utilisée par les voisins.
#
# DSATUR :
#   À chaque étape, choisir l'UE non colorée dont le
#   "degré de saturation" est maximal (= nombre de couleurs
#   distinctes déjà utilisées par ses voisins).
# ================================================================

import time
from data import get_codes_ue, get_ue_by_code, get_effectif


# ── WELSH-POWELL ─────────────────────────────────────────────────

def welsh_powell(codes, adj_list):
    """
    Algorithme de coloration Welsh-Powell.

    ALGORITHME :
    1. Calculer le degré de chaque sommet.
    2. Trier les sommets par degré décroissant
       (en cas d'égalité, priorité à l'effectif le plus grand).
    3. Pour chaque sommet dans cet ordre :
       a. Lister les couleurs de ses voisins déjà colorés.
       b. Attribuer la plus petite couleur absente de cette liste.

    Paramètres :
        codes    : liste des codes UE
        adj_list : dict { code: [voisins] }

    Retourne :
        coloration : dict { code: numéro_couleur }
        nb_couleurs : nombre total de couleurs utilisées
        duree_ms    : temps d'exécution en millisecondes
    """
    debut = time.time()

    # ── Étape 1 & 2 : tri par degré décroissant ──
    degres = {c: len(adj_list[c]) for c in codes}
    tries  = sorted(codes,
                    key=lambda c: (degres[c], get_effectif(c)),
                    reverse=True)

    coloration = {}  # { code_ue : numéro_couleur }

    for ue in tries:
        # Couleurs utilisées par les voisins déjà colorés
        couleurs_voisins = {
            coloration[v]
            for v in adj_list[ue]
            if v in coloration
        }

        # Plus petite couleur non utilisée (commence à 0)
        couleur = 0
        while couleur in couleurs_voisins:
            couleur += 1

        coloration[ue] = couleur

    nb_couleurs = max(coloration.values()) + 1
    duree_ms    = (time.time() - debut) * 1000

    return coloration, nb_couleurs, duree_ms


# ── DSATUR ───────────────────────────────────────────────────────

def dsatur(codes, adj_list):
    """
    Algorithme DSATUR (Degree of SATURation).

    ALGORITHME :
    1. Initialiser : aucun sommet coloré.
    2. Calculer le degré de saturation de chaque sommet :
       sat[u] = nombre de couleurs DISTINCTES chez les voisins de u.
    3. Choisir le sommet u non coloré avec :
       - la saturation maximale,
       - en cas d'égalité : le degré maximal,
       - en cas d'égalité : l'effectif maximal.
    4. Attribuer à u la plus petite couleur disponible.
    5. Mettre à jour les saturations des voisins de u.
    6. Répéter jusqu'à ce que tous les sommets soient colorés.

    Paramètres :
        codes    : liste des codes UE
        adj_list : dict { code: [voisins] }

    Retourne :
        coloration  : dict { code: numéro_couleur }
        nb_couleurs : nombre total de couleurs utilisées
        duree_ms    : temps d'exécution en millisecondes
    """
    debut = time.time()

    degres     = {c: len(adj_list[c]) for c in codes}
    coloration = {}                         # { code: couleur }
    saturation = {c: 0 for c in codes}     # degré de saturation
    # couleurs_voisins[u] = ensemble des couleurs chez les voisins de u
    couleurs_voisins = {c: set() for c in codes}

    non_colores = set(codes)

    while non_colores:
        # ── Choisir le sommet le plus saturé ──
        candidat = max(
            non_colores,
            key=lambda u: (
                saturation[u],        # critère 1 : saturation max
                degres[u],            # critère 2 : degré max
                get_effectif(u)       # critère 3 : effectif max
            )
        )

        # ── Plus petite couleur disponible ──
        couleur = 0
        while couleur in couleurs_voisins[candidat]:
            couleur += 1

        coloration[candidat] = couleur
        non_colores.remove(candidat)

        # ── Mise à jour des saturations des voisins ──
        for voisin in adj_list[candidat]:
            if voisin in non_colores:
                avant = len(couleurs_voisins[voisin])
                couleurs_voisins[voisin].add(couleur)
                # La saturation augmente seulement si c'est une nouvelle couleur
                saturation[voisin] = len(couleurs_voisins[voisin])

    nb_couleurs = max(coloration.values()) + 1
    duree_ms    = (time.time() - debut) * 1000

    return coloration, nb_couleurs, duree_ms


# ── COMPARAISON DES DEUX ALGORITHMES ────────────────────────────

def comparer(codes, adj_list):
    """
    Lance les deux algorithmes et affiche un tableau comparatif.

    Retourne :
        meilleure_coloration : dict { code: couleur }
        nom_algo             : nom de l'algorithme le plus efficace
    """
    print("\n" + "="*60)
    print("  COMPARAISON DES ALGORITHMES DE COLORATION")
    print("="*60)

    # ── Welsh-Powell ──
    col_wp, nb_wp, ms_wp = welsh_powell(codes, adj_list)
    print(f"\n  ► Welsh-Powell")
    print(f"    Créneaux utilisés : {nb_wp}")
    print(f"    Temps d'exécution : {ms_wp:.4f} ms")
    _afficher_coloration(col_wp, "Welsh-Powell")

    # ── DSATUR ──
    col_ds, nb_ds, ms_ds = dsatur(codes, adj_list)
    print(f"\n  ► DSATUR")
    print(f"    Créneaux utilisés : {nb_ds}")
    print(f"    Temps d'exécution : {ms_ds:.4f} ms")
    _afficher_coloration(col_ds, "DSATUR")

    # ── Bilan ──
    print("\n" + "-"*60)
    print("  BILAN COMPARATIF")
    print("-"*60)
    print(f"  {'Algorithme':<20} {'Créneaux':>10} {'Temps (ms)':>12}")
    print(f"  {'-'*20} {'-'*10} {'-'*12}")
    print(f"  {'Welsh-Powell':<20} {nb_wp:>10} {ms_wp:>12.4f}")
    print(f"  {'DSATUR':<20} {nb_ds:>10} {ms_ds:>12.4f}")

    if nb_ds < nb_wp:
        print("\n  ✅ DSATUR est plus efficace (moins de créneaux).")
        meilleure = col_ds
        nom       = "DSATUR"
    elif nb_wp < nb_ds:
        print("\n  ✅ Welsh-Powell est plus efficace (moins de créneaux).")
        meilleure = col_wp
        nom       = "Welsh-Powell"
    else:
        print("\n  🤝 Égalité en nombre de créneaux.")
        meilleure = col_ds  # DSATUR souvent de meilleure qualité
        nom       = "DSATUR (choix par défaut)"

    print("="*60)
    return meilleure, nom


def _afficher_coloration(coloration, nom_algo):
    """Affiche la coloration sommet par sommet."""
    nb = max(coloration.values()) + 1
    print(f"    Répartition par créneau :")
    for creneau in range(nb):
        ues = [c for c, col in coloration.items() if col == creneau]
        print(f"      Créneau {creneau+1} : {', '.join(ues)}")