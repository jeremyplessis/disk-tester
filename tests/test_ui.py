"""Test d'intégration de l'interface (tâches 1.3, 2.2, 4.1). 🖥️

Construit la vraie fenêtre (affichage requis) et vérifie son contenu ; le
moteur est remplacé par un faux pour ne jamais toucher un vrai disque.
Les tests sont sautés automatiquement si aucun affichage n'est disponible.
"""

import os
import time
import queue
import tempfile
import unittest
from unittest import mock

try:
    import tkinter as tk
    from tkinter import ttk
except ImportError:  # python3-tk absent : la suite est inutilisable
    raise unittest.SkipTest("tkinter n'est pas installé")

from disk_tester import ui, version


class TestFenetre(unittest.TestCase):
    def setUp(self):
        if not os.environ.get("DISPLAY"):
            self.skipTest("aucun affichage disponible")
        # Détection de disques simulée : les tests ne dépendent pas des
        # disques réellement montés sur la machine qui les exécute.
        patch = mock.patch.object(
            ui.disques, "liste_disques",
            return_value=[("/dev/sda1", "/mnt/donnees", "ext4")])
        patch.start()
        self.addCleanup(patch.stop)
        self.fenetre = ui.fenetre_principale()
        self.addCleanup(self.fenetre.destroy)
        self.fenetre.update()

    def _tableau(self) -> ttk.Treeview:
        for enfant in self.fenetre.winfo_children():
            if isinstance(enfant, ttk.Treeview):
                return enfant
        raise AssertionError("arbre des disques introuvable")

    def _bouton_test(self) -> ttk.Button:
        for enfant in self.fenetre.winfo_children():
            if isinstance(enfant, ttk.Button):
                return enfant
        raise AssertionError("bouton de lancement introuvable")

    def test_version_affichee(self):
        # Tâche 1.3 : le bandeau de version contient la version calculée.
        labels = [w for w in self.fenetre.winfo_children()
                  if isinstance(w, (tk.Label, ttk.Label))]
        self.assertTrue(any(version.version() in w.cget("text")
                            for w in labels))

    def test_disques_listes(self):
        # Tâche 2.2 : les disques détectés sur la machine sont listés.
        tableau = self._tableau()
        self.assertGreater(len(tableau.get_children()), 0)
        colonnes = [tableau.heading(c)["text"]
                    for c in tableau["columns"]]
        self.assertEqual(colonnes,
                         ["Périphérique", "Point de montage", "Type"])

    def test_lancement_sans_disque_refuse(self):
        # Tâche 2.2 : sans sélection, le test ne démarre pas (message).
        with mock.patch.object(ui.messagebox, "showinfo") as info:
            self._bouton_test().invoke()
        info.assert_called_once()

    def test_moteur_en_thread_avec_progression(self):
        # Tâche 4.1 : le moteur tourne en thread, progression + bilan dans la
        # file ; ici _tourne est appelé directement (pas de vrai thread) et
        # le moteur est un faux qui rapporte une progression puis un bilan.
        def faux_moteur(point, progression):
            progression(50, 100, 150.0)
            return "bilan"

        file = queue.Queue()
        with tempfile.TemporaryDirectory() as dossier, \
                mock.patch.object(ui.test_remplissage, "teste", faux_moteur):
            ui._tourne(dossier, file)
            evenements = [file.get(timeout=2), file.get(timeout=2)]
        self.assertEqual(evenements[0], (50, 100, 150.0))
        self.assertEqual(evenements[1], "bilan")

    def test_duree_lisible(self):
        # L'estimation du temps restant s'affiche en texte lisible.
        self.assertEqual(ui._duree_lisible(0), "0 s")
        self.assertEqual(ui._duree_lisible(45), "45 s")
        self.assertEqual(ui._duree_lisible(150), "2 min 30 s")
        self.assertEqual(ui._duree_lisible(7200), "2 h 00 min")

    def _diodes(self) -> list[tk.Canvas]:
        toile = [w for w in self.fenetre.winfo_children()
                 if isinstance(w, tk.Canvas)]
        self.assertEqual(len(toile), 3, "3 diodes de vie attendues")
        return toile

    def _couleur(self, toile: tk.Canvas) -> str:
        return toile.itemcget(1, "fill")

    def _pompe(self, duree: float) -> None:
        """Fait tourner la boucle Tkinter pendant une durée (secondes)."""
        fin = time.monotonic() + duree
        while time.monotonic() < fin:
            self.fenetre.update()
            time.sleep(0.02)

    def test_diodes_eteintes_au_demarrage(self):
        # Avant tout test, les 3 diodes sont éteintes.
        self.assertTrue(all(self._couleur(t) == ui.DIODE_ETEINTE
                            for t in self._diodes()))

    def _lance_test(self) -> None:
        """Sélectionne le premier disque, confirme, et lance le test.

        Les patchs (moteur simulé, confirmation) doivent rester ouverts
        pendant toute la durée du thread : c'est l'appelant qui les gère.
        """
        tableau = self._tableau()
        tableau.selection_set(tableau.get_children()[0])
        self._bouton_test().invoke()

    def test_sequence_des_diodes(self):
        # La séquence exacte : éteintes, 1, 2, 3, puis 2, 1, et retour. 💡
        E, V = ui.DIODE_ETEINTE, ui.DIODE_VIVE
        attendu = [(E, E, E), (V, E, E), (V, V, E),
                   (V, V, V), (V, V, E), (V, E, E)]
        for etape in range(6):
            self.assertEqual(ui._couleurs_vie(etape), attendu[etape])
        self.assertEqual(ui._couleurs_vie(6), attendu[0])  # retour au début

    def test_diodes_vertes_a_la_fin_du_test(self):
        # Un moteur simulé rapporte une progression puis un bilan de succès :
        # les diodes suivent la séquence pendant le test, puis se fixent au
        # vert.
        def faux_moteur(point, progression):
            progression(50, 100, 150.0)
            time.sleep(0.6)
            return ui.test_remplissage.BILAN_SUCCES
        with mock.patch.object(ui.test_remplissage, "teste", faux_moteur), \
                mock.patch.object(ui.messagebox, "askyesno", return_value=True):
            self._lance_test()
            self._pompe(0.35)
            couleurs = {self._couleur(t) for t in self._diodes()}
            self.assertIn(ui.DIODE_VIVE, couleurs)  # au moins une allumée
            self._pompe(1.0)
            couleurs = {self._couleur(t) for t in self._diodes()}
            self.assertEqual(couleurs, {ui.DIODE_VERTE})  # fixées au vert

    def test_barre_roule_sur_stagnation_et_diodes_rouges_en_erreur(self):
        # Un moteur muet (aucun événement pendant 0,7 s) puis un bilan d'erreur.
        file = queue.Queue()
        def faux_moteur(point, progression):
            time.sleep(0.7)
            return ui.test_remplissage.BILAN_ERREUR
        with mock.patch.object(ui, "DELAI_STAGNATION", 0.4), \
                mock.patch.object(ui.test_remplissage, "teste", faux_moteur), \
                mock.patch.object(ui.messagebox, "askyesno", return_value=True):
            self._lance_test()
            self._pompe(0.6)  # sans événement : la barre passe en mode roulant
            self.assertEqual(str(self._barre()["mode"]), "indeterminate")
            self._pompe(0.9)  # bilan : la barre s'arrête, diodes au rouge
            self.assertEqual(str(self._barre()["mode"]), "determinate")
            couleurs = {self._couleur(t) for t in self._diodes()}
            self.assertEqual(couleurs, {ui.DIODE_ROUGE})

    def test_bilan_deux_relances_sur_le_meme_disque(self):
        # Relancer un test dans la même fenêtre doit refonctionner : la
        # chaîne de surveillance ne doit jamais mourir au premier bilan.
        def faux_moteur(point, progression):
            progression(50, 100, 150.0)
            time.sleep(0.3)
            return ui.test_remplissage.BILAN_SUCCES
        with mock.patch.object(ui.test_remplissage, "teste", faux_moteur), \
                mock.patch.object(ui.messagebox, "askyesno", return_value=True):
            for essai in (1, 2):
                self._lance_test()
                fin = time.monotonic() + 3
                while time.monotonic() < fin:
                    self.fenetre.update()
                    time.sleep(0.02)
                bilans = []
                for enfant in self.fenetre.winfo_children():
                    try:
                        texte = enfant.cget("text")
                    except Exception:  # Treeview et autres sans option text
                        continue
                    if texte:
                        bilans.append(texte)
                try:
                    bilans.remove("")  # l'étiquette du temps restant est vide
                except ValueError:
                    pass
                self.assertIn(
                    "Le disque est utilisable sur toute sa capacité", bilans,
                    f"bilan absent à la relance {essai}")
                self.assertEqual(str(self._barre()["mode"]), "determinate")

    def _barre(self) -> ttk.Progressbar:
        for enfant in self.fenetre.winfo_children():
            if isinstance(enfant, ttk.Progressbar):
                return enfant
        raise AssertionError("barre de progression introuvable")

    def test_liste_rafraichie_a_la_connexion_et_deconnexion(self):
        # Brancher ou débrancher un périphérique met la liste à jour toute
        # seule : ici la détection est simulée, le rythme est accéléré.
        tableau = self._tableau()
        faux = [("/dev/sdz1", "/media/uno", "vfat")]
        with mock.patch.object(ui.disques, "liste_disques",
                               side_effect=lambda: list(faux)), \
                mock.patch.object(ui, "PERIODE_RAFRAICHIS_MS", 20):
            # Connexion : le disque simulé apparaît.
            fin = time.monotonic() + 2
            while time.monotonic() < fin and [
                    tableau.item(e)["values"][1]
                    for e in tableau.get_children()] != ["/media/uno"]:
                self.fenetre.update()
                time.sleep(0.02)
            self.assertEqual([tableau.item(e)["values"][1]
                              for e in tableau.get_children()],
                             ["/media/uno"])
            # Déconnexion : le disque simulé disparaît.
            faux.clear()
            fin = time.monotonic() + 2
            while time.monotonic() < fin and tableau.get_children():
                self.fenetre.update()
                time.sleep(0.02)
            self.assertEqual(tableau.get_children(), ())


if __name__ == "__main__":
    unittest.main()
