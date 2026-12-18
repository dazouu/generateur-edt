"""Outils communs pour décrire les séances d'une classe et leurs antériorités."""

class Fabrique:
    def __init__(self, classe):
        self.classe, self.SEANCES, self.ANTERIORITES = classe, [], []

    def S(self, id_, ue, module, libelle, type_, public, duree, ens, salle, mode="TOUS",
          renforts="", creneaux="", fenetre="", source="", remarque=""):
        sid = f"{self.classe}_{id_}"
        self.SEANCES.append(dict(id=sid, classe=self.classe, ue=ue, module=module, libelle=libelle,
                                 type=type_, public=public, duree_min=duree, enseignants=ens,
                                 mode_enseignants=mode, renforts=renforts, type_salle=salle,
                                 creneaux_autorises=creneaux, fenetre_semaines=fenetre,
                                 source=source, remarque=remarque))
        return sid

    def A(self, avant, apres, relation="AVANT", nature="DURE", emin="", emax="", source=""):
        for a in (avant if isinstance(avant, list) else [avant]):
            for b in (apres if isinstance(apres, list) else [apres]):
                self.ANTERIORITES.append(dict(seance_avant=a, seance_apres=b, relation=relation,
                                              ecart_min_jours=emin, ecart_max_jours=emax,
                                              nature=nature, source=source))

    def chaine(self, ids, **kw):
        for a, b in zip(ids, ids[1:]):
            self.A(a, b, **kw)

    def langues_ape(self, src_lignes):
        """LV1, LV2 (créneau du mardi A1/A2) et APE, identiques pour les deux semestres de 1A."""
        l1, esp, all_, chi, ape = src_lignes
        for i in range(1, 16):
            self.S(f"LV1_{i:02d}", "LANGUES", "LV1 Anglais", f"Séance {i}", "ED", "ED", 80, "BAXTER;PERKINS;LEITCH",
                   "ED", mode="UN_PARMI", source=l1)
        for code, nom, ens, src in (("ESP", "Espagnol", "ASTAGNEAU;MORALES", esp), ("ALL", "Allemand", "SIMON", all_),
                                    ("CHI", "Chinois", "DUGATS;GARANGER", chi)):
            for i in range(1, 16):
                self.S(f"LV2{code}_{i:02d}", "LANGUES", f"LV2 {nom}", f"Séance {i}", "ED", f"{self.classe}_LV2_{code}",
                       80, ens, "ED", mode="UN_PARMI", creneaux="MAR_A2" if code == "CHI" else "MAR_A1;MAR_A2", source=src,
                       remarque="Créneau LV2 du mardi ; chaque langue garde le même créneau" if i == 1 else "")
        for i in (1, 2, 3):
            self.S(f"APE_{i}", "APE", "APE", f"Séance {i}", "ED", "ED", 160, "EQUIPE_APE", "PROJET", source=ape,
                   remarque="3h ramené à 2h40")

LV2 = [("ESP", "Espagnol"), ("ALL", "Allemand"), ("CHI", "Chinois")]

def hm(s):
    h, m = s.split("h"); return int(h) * 60 + (int(m) if m else 0)

def langues_ape_2a(F, sources):
    """2A : LV1 par groupe ED, placée librement. LV2 : un bloc commun à toute la classe (toutes les
    langues en parallèle, dans des salles différentes), placé librement. APE comme en 1A."""
    l1, l2, ape = sources
    for i in range(1, 16):
        F.S(f"LV1_{i:02d}", "LANGUES", "LV1 Anglais", f"Séance {i}", "ED", "ED", 80, "BAXTER;LEITCH", "ED",
            mode="UN_PARMI", source=l1)
        F.S(f"LV2_{i:02d}", "LANGUES", "LV2 (toutes langues en parallèle)", f"Séance {i}", "ED", "PROMO", 80,
            "ASTAGNEAU;MORALES;GILLES;SIMON;DUGATS", "ED", mode="UN_PARMI", creneaux="MAR_A2", source=l2,
            remarque="Bloc commun le mardi 14h30 (chinois mélangé avec la 1A) ; plusieurs salles ED" if i == 1 else "")
    for i in (1, 2, 3):
        F.S(f"APE_{i}", "APE", "APE", f"Séance {i}", "ED", "ED", 160, "EQUIPE_APE", "PROJET", source=ape,
            remarque="3h ramené à 2h40")
