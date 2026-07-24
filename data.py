# ================================================================
# DATA.PY
# Toutes les données brutes du système de planification
# ================================================================

# ── UNITÉS D'ENSEIGNEMENT ────────────────────────────────────────
UNITES = [
    {'code': 'UE01', 'nom': 'Algorithmique',       'filiere': 'INFO', 'necessite_labo': False, 'surveillant': 'Prof_A'},
    {'code': 'UE02', 'nom': 'Programmation C',      'filiere': 'INFO', 'necessite_labo': True,  'surveillant': 'Prof_B'},
    {'code': 'UE03', 'nom': 'Bases de Données',     'filiere': 'INFO', 'necessite_labo': True,  'surveillant': 'Prof_C'},
    {'code': 'UE04', 'nom': 'Réseaux',              'filiere': 'INFO', 'necessite_labo': False, 'surveillant': 'Prof_A'},
    {'code': 'UE05', 'nom': 'Mathématiques',        'filiere': 'MATH', 'necessite_labo': False, 'surveillant': 'Prof_D'},
    {'code': 'UE06', 'nom': 'Statistiques',         'filiere': 'MATH', 'necessite_labo': False, 'surveillant': 'Prof_D'},
    {'code': 'UE07', 'nom': 'Théorie des Graphes',  'filiere': 'INFO', 'necessite_labo': False, 'surveillant': 'Prof_E'},
    {'code': 'UE08', 'nom': "Systèmes d'Exploit.",  'filiere': 'INFO', 'necessite_labo': False, 'surveillant': 'Prof_B'},
    {'code': 'UE09', 'nom': 'Analyse Numérique',    'filiere': 'MATH', 'necessite_labo': False, 'surveillant': 'Prof_F'},
    {'code': 'UE10', 'nom': 'Programmation Web',    'filiere': 'INFO', 'necessite_labo': True,  'surveillant': 'Prof_C'},
]

# ── INSCRIPTIONS ÉTUDIANTES ──────────────────────────────────────
INSCRIPTIONS = [
    {'etudiant': 'E01', 'ues': ['UE01', 'UE02', 'UE05', 'UE07']},
    {'etudiant': 'E02', 'ues': ['UE01', 'UE03', 'UE06', 'UE09']},
    {'etudiant': 'E03', 'ues': ['UE02', 'UE04', 'UE07', 'UE08']},
    {'etudiant': 'E04', 'ues': ['UE01', 'UE05', 'UE06', 'UE09']},
    {'etudiant': 'E05', 'ues': ['UE03', 'UE04', 'UE08', 'UE10']},
    {'etudiant': 'E06', 'ues': ['UE02', 'UE05', 'UE07', 'UE10']},
    {'etudiant': 'E07', 'ues': ['UE01', 'UE03', 'UE04', 'UE06']},
    {'etudiant': 'E08', 'ues': ['UE06', 'UE07', 'UE08', 'UE09']},
    {'etudiant': 'E09', 'ues': ['UE02', 'UE03', 'UE09', 'UE10']},
    {'etudiant': 'E10', 'ues': ['UE01', 'UE04', 'UE05', 'UE08']},
    {'etudiant': 'E11', 'ues': ['UE02', 'UE06', 'UE07', 'UE10']},
    {'etudiant': 'E12', 'ues': ['UE03', 'UE05', 'UE08', 'UE09']},
    {'etudiant': 'E13', 'ues': ['UE01', 'UE02', 'UE04', 'UE10']},
    {'etudiant': 'E14', 'ues': ['UE05', 'UE06', 'UE07', 'UE09']},
    {'etudiant': 'E15', 'ues': ['UE01', 'UE08', 'UE09', 'UE10']},
]

# ── SALLES ───────────────────────────────────────────────────────
SALLES = [
    {'code': 'S01', 'capacite': 30, 'est_labo': False},
    {'code': 'S02', 'capacite': 25, 'est_labo': False},
    {'code': 'S03', 'capacite': 20, 'est_labo': True },
    {'code': 'S04', 'capacite': 15, 'est_labo': True },
    {'code': 'S05', 'capacite': 40, 'est_labo': False},
]

# ── CRÉNEAUX (4 par jour) ────────────────────────────────────────
CRENEAUX = [
    'J1-C1', 'J1-C2', 'J1-C3', 'J1-C4',
    'J2-C1', 'J2-C2', 'J2-C3', 'J2-C4',
    'J3-C1', 'J3-C2', 'J3-C3', 'J3-C4',
]

# ── INTERDICTIONS EXPLICITES ─────────────────────────────────────
INTERDICTIONS = [
    ('UE01', 'UE10'),
    ('UE05', 'UE07'),
]


# ── FONCTIONS UTILITAIRES ────────────────────────────────────────

def get_codes_ue():
    """Retourne la liste ordonnée des codes UE."""
    return [ue['code'] for ue in UNITES]


def get_ue_by_code(code):
    """Retourne le dictionnaire UE correspondant au code."""
    for ue in UNITES:
        if ue['code'] == code:
            return ue
    return None


def get_effectif(code_ue):
    """Nombre d'étudiants inscrits à une UE."""
    return sum(1 for i in INSCRIPTIONS if code_ue in i['ues'])