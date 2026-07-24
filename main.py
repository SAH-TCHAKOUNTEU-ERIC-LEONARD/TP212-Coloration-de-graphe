# ================================================================
# MAIN.PY — Point d'entrée
# Lance les 3 parties dans l'ordre et génère tous les livrables
# ================================================================

from data        import get_codes_ue
from graphe      import (construire_graphe, afficher_statistiques,
                          afficher_matrice, afficher_liste_adjacence,
                          visualiser_graphe)
from coloration  import comparer
from affectation import affecter_salles, rapport_audit
from planning    import (afficher_planning, exporter_csv,
                          afficher_statistiques_planning)


def main():
    titre = "PLANIFICATION D'EXAMENS — COLORATION DE GRAPHES"
    print("\n" + "█" * 62)
    print(f"  {titre}")
    print("  L2 Informatique | Théorie des Graphes | 2025-2026")
    print("█" * 62)

    # ══════════════════════════════════════════════════════════════
    # PARTIE 1 — Construction du graphe
    # ══════════════════════════════════════════════════════════════
    print("\n" + "▓" * 62)
    print("  PARTIE 1 — GRAPHE DE CONFLITS")
    print("▓" * 62)

    codes, matrix, adj_list = construire_graphe()

    afficher_statistiques(codes, matrix, adj_list)
    afficher_matrice(codes, matrix)
    afficher_liste_adjacence(adj_list)

    # Graphe sans coloration (par filière)
    visualiser_graphe(
        codes, adj_list,
        coloration=None,
        titre="Graphe de conflits — par filière",
        fichier="graphe_conflits.png"
    )

    # ══════════════════════════════════════════════════════════════
    # PARTIE 2 — Coloration
    # ══════════════════════════════════════════════════════════════
    print("\n" + "▓" * 62)
    print("  PARTIE 2 — ALGORITHMES DE COLORATION")
    print("▓" * 62)

    meilleure_col, nom_algo = comparer(codes, adj_list)

    print(f"\n  → Algorithme retenu : {nom_algo}")

    # Graphe avec coloration (créneaux)
    visualiser_graphe(
        codes, adj_list,
        coloration=meilleure_col,
        titre=f"Graphe coloré — {nom_algo}",
        fichier="graphe_colore.png"
    )

    # ══════════════════════════════════════════════════════════════
    # PARTIE 3 — Affectation + Planning + CSV
    # ══════════════════════════════════════════════════════════════
    print("\n" + "▓" * 62)
    print("  PARTIE 3 — AFFECTATION DES SALLES & PLANNING")
    print("▓" * 62)

    planning, echecs = affecter_salles(meilleure_col)

    if echecs:
        print(f"\n  ⚠  UE non affectées : {', '.join(echecs)}")

    afficher_planning(planning)
    afficher_statistiques_planning(planning)
    rapport_audit(meilleure_col, planning, adj_list)
    exporter_csv(planning, fichier="planning.csv")

    # ══════════════════════════════════════════════════════════════
    # RÉSUMÉ FINAL
    # ══════════════════════════════════════════════════════════════
    print("\n" + "█" * 62)
    print("  ✅ LIVRABLES GÉNÉRÉS")
    print("─" * 62)
    print("  📊  graphe_conflits.png  — graphe de conflits (par filière)")
    print("  🎨  graphe_colore.png    — graphe coloré (par créneau)")
    print("  📅  planning.csv         — tableau créneau × salle")
    print("█" * 62 + "\n")


if __name__ == "__main__":
    main()