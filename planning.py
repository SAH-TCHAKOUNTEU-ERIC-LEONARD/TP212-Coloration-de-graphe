# ================================================================
# PLANNING.PY — Partie 3b
# Affichage console du planning final
# Export CSV  créneau × salle
# ================================================================

import csv
from data import SALLES, get_ue_by_code


def afficher_planning(planning):
    """Affiche le planning trié par créneau dans la console."""
    sep = "=" * 68
    print(f"\n{sep}")
    print("  PLANNING FINAL DES EXAMENS")
    print(sep)
    print(f"  {'Code':<6} {'Nom UE':<26} {'Créneau':<9}"
          f" {'Salle':<6} {'Eff.':>5} {'Cap.':>5} {'Labo':>5}")
    print("-" * 68)

    for code, info in sorted(planning.items(),
                             key=lambda x: (x[1]['num_creneau'], x[0])):
        ue   = get_ue_by_code(code)
        labo = "Oui" if info.get('labo', False) else "Non"
        warn = " ⚠" if info['salle'] == 'N/A' else ""
        print(f"  {code:<6} {ue['nom'][:25]:<26}"
              f" {info['creneau']:<9}"
              f" {info['salle']:<6} {info['effectif']:>5}"
              f" {info.get('capacite', info.get('cap', 0)):>5} {labo:>5}{warn}")
    print(sep)


def exporter_csv(planning, fichier="planning.csv"):
    """
    Exporte le planning au format CSV  créneau × salle.

    Structure
    ---------
    Ligne 1 : en-tête  [Créneau, S01, S02, S03, S04, S05]
    Ligne i : créneau  [label,   UE + effectif dans chaque salle]

    Chaque cellule : "CODE_UE (N ét.)" ou vide.
    """
    codes_salles = [s['code'] for s in SALLES]
    nb_creneaux  = max(info['num_creneau']
                       for info in planning.values()) + 1

    # Grille vide
    grille = [
        {'label': '', **{s: '' for s in codes_salles}}
        for _ in range(nb_creneaux)
    ]

    for code, info in planning.items():
        nc = info['num_creneau']
        s  = info['salle']
        grille[nc]['label'] = info['creneau']
        if s in codes_salles:
            grille[nc][s] = f"{code} ({info['effectif']} ét.)"

    with open(fichier, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        # En-tête
        writer.writerow(['Créneau'] + codes_salles)
        # Données
        for row in grille:
            writer.writerow(
                [row['label']] + [row[s] for s in codes_salles]
            )

    print(f"  ✅ CSV exporté → {fichier}")


def afficher_statistiques_planning(planning):
    """Statistiques globales sur le planning généré."""
    nb_creneaux = max(i['num_creneau'] for i in planning.values()) + 1
    par_creneau = {
        c: [code for code, info in planning.items()
            if info['num_creneau'] == c]
        for c in range(nb_creneaux)
    }
    total_eff = sum(i['effectif'] for i in planning.values())

    print("\n  STATISTIQUES DU PLANNING")
    print("-" * 42)
    print(f"  UE planifiées     : {len(planning)}")
    print(f"  Créneaux utilisés : {nb_creneaux}")
    print(f"  Étudiants totaux  : {total_eff}")
    print(f"  UE par créneau    :", end="")
    for c in range(nb_creneaux):
        print(f"  C{c+1}={len(par_creneau[c])}", end="")
    print()