import zipfile
import os
from datetime import datetime

# Fichiers à inclure dans le ZIP
FICHIERS_CODE = [
    'data.py',
    'graphe.py',
    'coloration.py',
    'affectation.py',
    'planning.py',
    'main.py',
]

# Fichiers générés (après exécution de main.py)
FICHIERS_GENERES = [
    'graphe_conflits.png',
    'graphe_colore.png',
    'planning.csv',
]

def creer_zip():
    """
    Crée exam_planner_livrable.zip contenant :
      - Tout le code source Python commenté
      - Les images PNG générées
      - Le fichier CSV du planning
    """
    horodatage = datetime.now().strftime("%Y%m%d_%H%M")
    nom_zip    = f"exam_planner_livrable_{horodatage}.zip"

    with zipfile.ZipFile(nom_zip, 'w',
                         compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as zf:
        # ── Code source ──
        for f in FICHIERS_CODE:
            if os.path.exists(f):
                zf.write(f, arcname=f"code/{f}")
                print(f"  + code/{f}")
            else:
                print(f"  ⚠ Manquant : {f}")

        # ── Fichiers générés ──
        for f in FICHIERS_GENERES:
            if os.path.exists(f):
                zf.write(f, arcname=f"livrables/{f}")
                print(f"  + livrables/{f}")
            else:
                print(f"  ⚠ Pas encore généré : {f}  "
                      f"(lancez main.py d'abord)")

    taille = os.path.getsize(nom_zip) / 1024
    print(f"\n  ✅ ZIP créé → {nom_zip}  ({taille:.1f} Ko)")
    return nom_zip


if __name__ == "__main__":
    print("\n  CRÉATION DU ZIP LIVRABLE")
    print("  " + "-" * 40)
    creer_zip()