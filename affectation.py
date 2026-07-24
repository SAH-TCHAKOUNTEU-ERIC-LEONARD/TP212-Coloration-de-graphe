# ================================================================
# AFFECTATION.PY — Affectation des salles et génération du planning
#
# APRÈS COLORATION :
#   Pour chaque créneau (couleur), affecter chaque UE à une salle
#   en vérifiant :
#     1. La salle n'est pas déjà prise dans ce créneau.
#     2. La capacité est suffisante.
#     3. Si l'UE nécessite un labo, la salle doit être un labo.
#
# RAPPORT D'AUDIT :
#   Vérifier toutes les contraintes obligatoires et afficher
#   le résultat pour chaque règle.
#
# EXPORT CSV :
#   Tableau créneau × salle avec le code UE et l'effectif.
# ================================================================

import csv
from data import (
    UNITES, SALLES, CRENEAUX, INTERDICTIONS,
    get_ue_by_code, get_effectif, get_codes_ue
)


# ── AFFECTATION DES SALLES ───────────────────────────────────────

def affecter_salles(coloration):
    """
    Affecte une salle à chaque UE après coloration.

    ALGORITHME :
    Pour chaque créneau (couleur) :
      Pour chaque UE de ce créneau :
        Chercher la première salle disponible telle que :
          - non occupée dans ce créneau
          - capacité >= effectif de l'UE
          - labo si l'UE le nécessite

    Paramètres :
        coloration : dict { code_ue: numéro_créneau }

    Retourne :
        planning : dict { code_ue: { 'creneau': str, 'salle': str, 'effectif': int } }
        echecs   : liste des UE n'ayant pas pu être affectées
    """
    nb_creneaux = max(coloration.values()) + 1
    planning    = {}
    echecs      = []

    for num_creneau in range(nb_creneaux):
        label_creneau = CRENEAUX[num_creneau] if num_creneau < len(CRENEAUX) else f"J?-C{num_creneau+1}"
        # Salles déjà occupées dans ce créneau
        salles_occupees = set()

        ues_du_creneau = [c for c, col in coloration.items() if col == num_creneau]

        # Trier les UE du créneau par effectif décroissant
        # (les plus grandes UE choisissent en premier)
        ues_du_creneau.sort(key=lambda c: get_effectif(c), reverse=True)

        for code_ue in ues_du_creneau:
            ue  = get_ue_by_code(code_ue)
            eff = get_effectif(code_ue)
            salle_choisie = None

            for salle in SALLES:
                # Condition 1 : salle libre dans ce créneau
                if salle['code'] in salles_occupees:
                    continue
                # Condition 2 : capacité suffisante
                if salle['capacite'] < eff:
                    continue
                # Condition 3 : type de salle compatible
                if ue['necessite_labo'] and not salle['est_labo']:
                    continue

                salle_choisie = salle['code']
                break

            if salle_choisie:
                salles_occupees.add(salle_choisie)
                planning[code_ue] = {
                    'creneau'  : label_creneau,
                    'num_creneau': num_creneau,
                    'salle'    : salle_choisie,
                    'effectif' : eff,
                }
            else:
                echecs.append(code_ue)
                planning[code_ue] = {
                    'creneau'    : label_creneau,
                    'num_creneau': num_creneau,
                    'salle'      : 'NON_AFFECTÉE',
                    'effectif'   : eff,
                }

    return planning, echecs


# ── AFFICHAGE DU PLANNING ────────────────────────────────────────

def afficher_planning(planning):
    """Affiche le planning final dans la console."""
    print("\n" + "="*70)
    print("  PLANNING FINAL DES EXAMENS")
    print("="*70)
    print(f"  {'Code UE':<8} {'Nom UE':<28} {'Créneau':<10} {'Salle':<8} {'Effectif':>9}")
    print("-"*70)

    # Trier par créneau puis par code UE
    for code, info in sorted(planning.items(),
                              key=lambda x: (x[1]['num_creneau'], x[0])):
        ue    = get_ue_by_code(code)
        labo  = " 💻" if ue['necessite_labo'] else ""
        alert = " ⚠" if info['salle'] == 'NON_AFFECTÉE' else ""
        print(f"  {code:<8} {ue['nom'][:27]:<28} "
              f"{info['creneau']:<10} {info['salle']:<8}"
              f"{info['effectif']:>9}{labo}{alert}")

    print("="*70)


# ── RAPPORT D'AUDIT ──────────────────────────────────────────────

def rapport_audit(coloration, planning, adj_list):
    """
    Vérifie automatiquement toutes les contraintes et affiche le rapport.

    Contraintes vérifiées :
      C1 — Pas deux UE en conflit sur le même créneau
      C2 — Pas deux UE sur la même salle au même créneau
      C3 — Capacité de la salle respectée
      C4 — Pas deux UE du même surveillant au même créneau
      C5 — Type de salle correct (labo si nécessaire)
      C6 — Toutes les UE ont une salle
    """
    print("\n" + "="*60)
    print("  RAPPORT D'AUDIT DES CONTRAINTES")
    print("="*60)

    violations = []

    # ── C1 : Deux UE en conflit → créneaux différents ──
    print("\n  [C1] Conflits étudiants / créneaux :")
    ok_c1 = True
    codes = get_codes_ue()
    for i in range(len(codes)):
        for j in range(i+1, len(codes)):
            ci, cj = codes[i], codes[j]
            if cj in adj_list.get(ci, []):
                if coloration[ci] == coloration[cj]:
                    msg = f"    ❌ {ci} et {cj} en conflit sur créneau {coloration[ci]+1}"
                    print(msg)
                    violations.append(msg)
                    ok_c1 = False
    if ok_c1:
        print("    ✅ Aucun conflit détecté.")

    # ── C2 : Deux UE sur la même salle au même créneau ──
    print("\n  [C2] Conflit de salle par créneau :")
    ok_c2 = True
    creneau_salle = {}  # (num_creneau, salle) → [UE]
    for code, info in planning.items():
        clé = (info['num_creneau'], info['salle'])
        creneau_salle.setdefault(clé, []).append(code)
    for (num_c, salle), ues in creneau_salle.items():
        if len(ues) > 1 and salle != 'NON_AFFECTÉE':
            msg = f"    ❌ Salle {salle} occupée par {', '.join(ues)} au créneau {num_c+1}"
            print(msg)
            violations.append(msg)
            ok_c2 = False
    if ok_c2:
        print("    ✅ Aucun conflit de salle.")

    # ── C3 : Capacité de la salle ──
    print("\n  [C3] Capacité des salles :")
    ok_c3 = True
    salle_caps = {s['code']: s['capacite'] for s in SALLES}
    for code, info in planning.items():
        if info['salle'] == 'NON_AFFECTÉE':
            continue
        cap = salle_caps.get(info['salle'], 0)
        if info['effectif'] > cap:
            msg = (f"    ❌ {code} : {info['effectif']} étudiants "
                   f"dans salle {info['salle']} (capacité {cap})")
            print(msg)
            violations.append(msg)
            ok_c3 = False
    if ok_c3:
        print("    ✅ Toutes les capacités respectées.")

    # ── C4 : Surveillants ──
    print("\n  [C4] Conflits de surveillant :")
    ok_c4 = True
    surv_creneau = {}  # (surveillant, num_creneau) → [UE]
    for code, info in planning.items():
        ue   = get_ue_by_code(code)
        surv = ue['surveillant']
        clé  = (surv, info['num_creneau'])
        surv_creneau.setdefault(clé, []).append(code)
    for (surv, num_c), ues in surv_creneau.items():
        if len(ues) > 1:
            msg = f"    ❌ {surv} surveille {', '.join(ues)} au même créneau {num_c+1}"
            print(msg)
            violations.append(msg)
            ok_c4 = False
    if ok_c4:
        print("    ✅ Aucun conflit de surveillant.")

    # ── C5 : Type de salle ──
    print("\n  [C5] Type de salle (labo si requis) :")
    ok_c5 = True
    est_labo = {s['code']: s['est_labo'] for s in SALLES}
    for code, info in planning.items():
        ue = get_ue_by_code(code)
        if ue['necessite_labo'] and info['salle'] != 'NON_AFFECTÉE':
            if not est_labo.get(info['salle'], False):
                msg = (f"    ❌ {code} nécessite un labo "
                       f"mais est en salle {info['salle']}")
                print(msg)
                violations.append(msg)
                ok_c5 = False
    if ok_c5:
        print("    ✅ Types de salles corrects.")

    # ── C6 : Toutes les UE affectées ──
    print("\n  [C6] Affectation complète :")
    non_affectees = [c for c, i in planning.items()
                     if i['salle'] == 'NON_AFFECTÉE']
    if non_affectees:
        msg = f"    ❌ UE non affectées : {', '.join(non_affectees)}"
        print(msg)
        violations.append(msg)
    else:
        print("    ✅ Toutes les UE ont une salle.")

    # ── Résumé ──
    print("\n" + "-"*60)
    if not violations:
        print("  🎉 PLANNING VALIDE — Toutes les contraintes respectées !")
    else:
        print(f"  ⚠ {len(violations)} violation(s) détectée(s).")
    print("="*60)

    return violations


# ── EXPORT CSV ───────────────────────────────────────────────────

def exporter_csv(planning, fichier="planning.csv"):
    """
    Génère un fichier CSV au format créneau × salle.

    Structure du CSV :
        Colonne 1 : Créneau
        Colonnes suivantes : une par salle
        Cellule  : "CODE_UE (N ét.)" ou vide

    Paramètres :
        planning : dict retourné par affecter_salles()
        fichier  : nom du fichier de sortie
    """
    codes_salles = [s['code'] for s in SALLES]
    nb_creneaux  = max(info['num_creneau'] for info in planning.values()) + 1

    # Construire une grille créneau × salle
    # grille[num_creneau][code_salle] = "UE01 (8 ét.)" ou ""
    grille = [
        {s: '' for s in codes_salles}
        for _ in range(nb_creneaux)
    ]

    for code, info in planning.items():
        nc = info['num_creneau']
        s  = info['salle']
        if s in grille[nc]:
            grille[nc][s] = f"{code} ({info['effectif']} ét.)"

    # Mapping num_creneau → label
    labels = {}
    for code, info in planning.items():
        labels[info['num_creneau']] = info['creneau']

    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # En-tête
        writer.writerow(['Créneau'] + codes_salles)
        # Lignes
        for nc in range(nb_creneaux):
            ligne = [labels.get(nc, f"Créneau {nc+1}")]
            for s in codes_salles:
                ligne.append(grille[nc][s])
            writer.writerow(ligne)

    print(f"  ✅ Planning CSV exporté → {fichier}")