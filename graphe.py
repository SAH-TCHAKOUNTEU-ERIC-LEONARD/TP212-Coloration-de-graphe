# ================================================================
# GRAPHE.PY — Construction et visualisation du graphe de conflits
#
# MODÉLISATION :
#   - Sommet  = une UE
#   - Arête   = deux UE partagent au moins un étudiant commun
#             OU partagent le même surveillant
#             OU sont dans la liste des interdictions explicites
#
# REPRÉSENTATIONS :
#   - Matrice d'adjacence : adj_matrix[i][j] = 1 si conflit
#   - Liste d'adjacence   : adj_list[code_ue] = [codes voisins]
# ================================================================

import matplotlib
matplotlib.use('Agg')           # Pas d'écran requis (compatible Render)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

try:
    import networkx as nx
    NX_DISPONIBLE = True
except ImportError:
    NX_DISPONIBLE = False
    print("⚠ networkx non installé. Visualisation limitée.")

from data import (
    UNITES, INSCRIPTIONS, INTERDICTIONS,
    get_codes_ue, get_ue_by_code, get_effectif
)


# ── CONSTRUCTION DU GRAPHE ───────────────────────────────────────

def construire_graphe():
    """
    Construit le graphe de conflits entre UE.

    ALGORITHME :
    1. Pour chaque étudiant, récupérer ses UE inscrites.
    2. Pour chaque paire (UEi, UEj) dans ses UE → ajouter une arête.
    3. Ajouter des arêtes pour les surveillants partagés.
    4. Ajouter les interdictions explicites.

    Retourne :
        codes    : liste ordonnée des codes UE
        matrix   : matrice d'adjacence (liste de listes)
        adj_list : dictionnaire { code_ue : [voisins] }
    """
    codes = get_codes_ue()
    n     = len(codes)
    idx   = {code: i for i, code in enumerate(codes)}  # code → indice

    # Initialisation de la matrice carrée n×n à zéro
    matrix = [[0] * n for _ in range(n)]

    def add_edge(c1, c2):
        """Ajoute l'arête (c1, c2) dans la matrice (non orienté)."""
        if c1 == c2:
            return
        i, j = idx[c1], idx[c2]
        matrix[i][j] = 1
        matrix[j][i] = 1

    # ── Conflits par étudiants communs ──
    for inscription in INSCRIPTIONS:
        ues = inscription['ues']
        for a in range(len(ues)):
            for b in range(a + 1, len(ues)):
                add_edge(ues[a], ues[b])

    # ── Conflits par surveillant commun ──
    for i in range(len(UNITES)):
        for j in range(i + 1, len(UNITES)):
            if UNITES[i]['surveillant'] == UNITES[j]['surveillant']:
                add_edge(UNITES[i]['code'], UNITES[j]['code'])

    # ── Interdictions explicites ──
    for (c1, c2) in INTERDICTIONS:
        add_edge(c1, c2)

    # ── Construction de la liste d'adjacence ──
    adj_list = {code: [] for code in codes}
    for i, ci in enumerate(codes):
        for j, cj in enumerate(codes):
            if matrix[i][j] == 1 and cj not in adj_list[ci]:
                adj_list[ci].append(cj)

    return codes, matrix, adj_list


# ── STATISTIQUES DU GRAPHE ───────────────────────────────────────

def afficher_statistiques(codes, matrix, adj_list):
    """
    Affiche :
      - Nombre de sommets (UE)
      - Nombre d'arêtes (conflits)
      - Degré de chaque sommet
    """
    n       = len(codes)
    aretes  = sum(matrix[i][j] for i in range(n) for j in range(i+1, n))
    degres  = {code: len(voisins) for code, voisins in adj_list.items()}

    print("\n" + "="*55)
    print("  STATISTIQUES DU GRAPHE DE CONFLITS")
    print("="*55)
    print(f"  Nombre de sommets (UE)   : {n}")
    print(f"  Nombre d'arêtes (conflits): {aretes}")
    print(f"  Degré moyen              : {sum(degres.values())/n:.2f}")
    print("-"*55)
    print(f"  {'Code UE':<8} {'Nom UE':<25} {'Degré':>6} {'Effectif':>9}")
    print("-"*55)

    for code in codes:
        ue  = get_ue_by_code(code)
        eff = get_effectif(code)
        print(f"  {code:<8} {ue['nom']:<25} {degres[code]:>6} {eff:>9}")

    print("="*55)


def afficher_matrice(codes, matrix):
    """Affiche la matrice d'adjacence dans la console."""
    n = len(codes)
    print("\n  MATRICE D'ADJACENCE")
    print("       " + " ".join(f"{c:>5}" for c in codes))
    for i, ci in enumerate(codes):
        ligne = " ".join(str(matrix[i][j]) for j in range(n))
        print(f"  {ci}  " + " ".join(f"{matrix[i][j]:>5}" for j in range(n)))


def afficher_liste_adjacence(adj_list):
    """Affiche la liste d'adjacence dans la console."""
    print("\n  LISTE D'ADJACENCE")
    print("-"*50)
    for code, voisins in adj_list.items():
        ue = get_ue_by_code(code)
        print(f"  {code} ({ue['nom'][:20]}) → {', '.join(voisins) if voisins else 'aucun'}")


# ── VISUALISATION ────────────────────────────────────────────────

def visualiser_graphe(codes, adj_list, coloration=None,
                      titre="Graphe de conflits", fichier="graphe.png"):
    """
    Génère et sauvegarde une image PNG du graphe.

    Paramètres :
        codes      : liste des codes UE
        adj_list   : liste d'adjacence
        coloration : dict {code_ue: numéro_couleur} ou None
        titre      : titre du graphe
        fichier    : nom du fichier PNG de sortie
    """
    if not NX_DISPONIBLE:
        print("  ⚠ networkx non disponible. Visualisation ignorée.")
        return

    G = nx.Graph()

    # ── Ajout des nœuds ──
    for code in codes:
        ue  = get_ue_by_code(code)
        eff = get_effectif(code)
        G.add_node(code, label=f"{code}\n({eff} ét.)",
                   filiere=ue['filiere'])

    # ── Ajout des arêtes ──
    for code, voisins in adj_list.items():
        for v in voisins:
            if not G.has_edge(code, v):
                G.add_edge(code, v)

    # ── Palette de couleurs ──
    PALETTE = [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
        '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9',
        '#F0B27A', '#82E0AA',
    ]

    if coloration:
        node_colors = [PALETTE[coloration[c] % len(PALETTE)] for c in codes]
    else:
        # Couleur par filière
        filieres = list({get_ue_by_code(c)['filiere'] for c in codes})
        fil_idx  = {f: i for i, f in enumerate(filieres)}
        node_colors = [PALETTE[fil_idx[get_ue_by_code(c)['filiere']]] for c in codes]

    # ── Mise en page ──
    plt.figure(figsize=(14, 10))
    pos = nx.spring_layout(G, seed=42, k=2.0)

    nx.draw_networkx_nodes(G, pos,
                           node_color=node_colors,
                           node_size=1800,
                           alpha=0.9)

    nx.draw_networkx_labels(G, pos,
                            labels={c: f"{c}\n({get_effectif(c)} ét.)" for c in codes},
                            font_size=7,
                            font_weight='bold')

    nx.draw_networkx_edges(G, pos,
                           edge_color='#555555',
                           width=1.5,
                           alpha=0.6)

    # ── Légende ──
    if coloration:
        nb_couleurs = max(coloration.values()) + 1
        legendes    = [
            mpatches.Patch(color=PALETTE[c % len(PALETTE)],
                           label=f"Créneau {c+1}")
            for c in range(nb_couleurs)
        ]
        plt.legend(handles=legendes, loc='upper left',
                   fontsize=8, title="Créneaux")

    plt.title(titre, fontsize=14, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(fichier, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✅ Graphe sauvegardé → {fichier}")