"""Fenêtre principale de disk-tester : version, liste des disques, lancement
du test, barre de progression et bilan final. 🖥️
"""

from __future__ import annotations

import queue
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

from disk_tester import disques, test_remplissage, version

TITRE = "disk-tester"

# Couleurs des diodes de vie.
DIODE_ETEINTE = "#D6E0EC"   # gris plateau clair
DIODE_VERTE = "#2ECC71"     # LED verte : succès
DIODE_ROUGE = "#E74C3C"     # LED rouge : erreur
DIODE_VIVE = "#00B8D4"      # cyan LED d'activité : clignotement

# La barre passe en mode roulant après ce délai sans événement (secondes).
DELAI_STAGNATION = 3.0

# Séquence d'allumage des diodes pendant le test (1 = allumée, 0 = éteinte) :
# toutes éteintes, 1, 2, 3, puis 2, 1, et retour au début. 💡
ETAPES_VIE = ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 1, 0), (1, 0, 0))

# Durée d'une étape de la séquence, en millisecondes.
PERIODE_VIE_MS = 400

# La liste des disques est revue à ce rythme (millisecondes) : brancher ou
# débrancher un périphérique met la liste à jour sans relancer l'outil. 🔄
PERIODE_RAFRAICHIS_MS = 2000


def _couleurs_vie(etape: int) -> tuple[str, str, str]:
    """Retourne les couleurs des 3 diodes pour une étape de la séquence."""
    return tuple(DIODE_VIVE if allumee else DIODE_ETEINTE
                 for allumee in ETAPES_VIE[etape % len(ETAPES_VIE)])


def _duree_lisible(secondes: float) -> str:
    """Formate une durée en secondes en texte lisible (ex. « 2 min 30 s »)."""
    total = round(secondes)
    heures, reste = divmod(total, 3600)
    minutes, secondes = divmod(reste, 60)
    if heures:
        return f"{heures} h {minutes:02d} min"
    if minutes:
        return f"{minutes} min {secondes:02d} s"
    return f"{secondes} s"


def _tourne(point_montage: str, file: queue.Queue) -> None:
    """Fait tourner le moteur, progression et bilan passés à la file."""
    def progression(ecrits: int, libre: int, reste: float | None) -> None:
        file.put((ecrits, libre, reste))
    file.put(test_remplissage.teste(point_montage, progression))


def fenetre_principale() -> tk.Tk:
    """Construit et retourne la fenêtre principale."""
    fenetre = tk.Tk()
    fenetre.title(TITRE)
    fenetre.geometry("640x420")

    # Bandeau de version, en tête de fenêtre. 🏷️
    ttk.Label(fenetre, text=version.version(),
              font=("Segoe UI", 10, "bold")).pack(pady=6)

    # Liste des disques : périphérique, point de montage, type.
    colonnes = ("peripherique", "point", "type")
    tableau = ttk.Treeview(fenetre, columns=colonnes, show="headings", height=6)
    for identifiant, texte in zip(
        colonnes, ("Périphérique", "Point de montage", "Type"), strict=True
    ):
        tableau.heading(identifiant, text=texte)
        tableau.column(identifiant, width=200)
    tableau.pack(fill="both", expand=True, padx=12)
    # Disque cible choisi, affiché en clair avant le lancement.
    cible = tk.StringVar()
    ttk.Label(fenetre, textvariable=cible).pack(pady=4)
    tableau.bind("<<TreeviewSelect>>", lambda _e: cible.set(
        f"Disque cible : {tableau.item(tableau.selection()[0])['values'][0]}"
        if tableau.selection() else ""
    ))

    disques_actuels = [tuple(d) for d in disques.liste_disques()]
    for disque in disques_actuels:
        tableau.insert("", "end", values=disque)

    def _rafraichis() -> None:
        """Reconstruit la liste si les disques montés ont changé. 🔄"""
        nonlocal disques_actuels
        nouvelles = [tuple(d) for d in disques.liste_disques()]
        if nouvelles != disques_actuels:
            disques_actuels = nouvelles
            # Le point de montage choisi est retrouvé après reconstruction :
            # la sélection suit le disque qui reste branché.
            selection = tableau.selection()
            point_choisi = (tableau.item(selection[0])["values"][1]
                            if selection else None)
            tableau.delete(*tableau.get_children())
            for disque in nouvelles:
                tableau.insert("", "end", values=disque)
            retrouvé = False
            if point_choisi is not None:
                for enfant in tableau.get_children():
                    if tableau.item(enfant)["values"][1] == point_choisi:
                        tableau.selection_set(enfant)
                        retrouvé = True
                        break
            if not retrouvé:
                cible.set("")
        fenetre.after(PERIODE_RAFRAICHIS_MS, _rafraichis)

    # Première vérification immédiate, puis au rythme de la période. 🔄
    fenetre.after(0, _rafraichis)

    # Barre de progression et estimation du temps restant, pendant le test.
    progression = tk.DoubleVar()
    barre = ttk.Progressbar(fenetre, variable=progression, maximum=100)
    barre.pack(fill="x", padx=12, pady=6)
    temps_restant = tk.StringVar(value="")
    ttk.Label(fenetre, textvariable=temps_restant).pack(pady=2)

    # Indicateur de vie : 3 diodes qui clignotent pendant le test. 💡
    diodes: list[tk.Canvas] = []
    for _ in range(3):
        toile = tk.Canvas(fenetre, width=14, height=14, highlightthickness=0)
        toile.create_oval(2, 2, 12, 12, fill=DIODE_ETEINTE, outline="")
        toile.pack(side="left", padx=4)
        diodes.append(toile)
    vie = {"active": False, "etape": 0, "dernier": 0.0}

    bilan = tk.StringVar(value="Choisissez un disque, puis lancez le test.")
    ttk.Label(fenetre, textvariable=bilan).pack(pady=8)

    bouton = ttk.Button(fenetre, text="Lancer le test")
    bouton.pack(pady=4)

    file = queue.Queue[str]()

    def _lance() -> None:
        """Lance le test dans un thread, l'UI reste réactive."""
        selection = tableau.selection()
        if not selection:
            messagebox.showinfo(TITRE, "Choisissez d'abord un disque. 🔎")
            return
        point_montage = tableau.item(selection[0])["values"][1]
        if not messagebox.askyesno(
            TITRE,
            f"Le test va saturer l'espace libre de « {point_montage} » :\n"
            "plus rien ne pourra y être écrit pendant l'opération.\n"
            "Les fichiers temporaires seront effacés à la fin.\n\n"
            "Continuer ?",
        ):
            return
        bouton.config(state="disabled")
        bilan.set(f"Test en cours sur {point_montage}...")
        # Remise à zéro des indicateurs du test précédent.
        progression.set(0)
        temps_restant.set("")
        if str(barre["mode"]) == "indeterminate":
            barre.stop()
            barre.config(mode="determinate")
        _fixe_diodes(DIODE_ETEINTE)
        vie["active"] = True
        vie["etape"] = 0
        vie["dernier"] = time.monotonic()
        _clignote()
        threading.Thread(
            target=_tourne, args=(point_montage, file), daemon=True,
        ).start()

    bouton.config(command=_lance)

    def _fixe_diodes(couleur: str) -> None:
        """Fixe les 3 diodes à une même couleur (ou les éteint)."""
        for toile in diodes:
            toile.itemconfigure(1, fill=couleur)

    def _clignote() -> None:
        """Fait suivre aux diodes la séquence d'allumage tant que le test
        est actif : 0, 1, 2, 3, puis 2, 1, et retour. 💡"""
        if not vie["active"]:
            return
        vie["etape"] = (vie["etape"] + 1) % len(ETAPES_VIE)
        for toile, couleur in zip(diodes, _couleurs_vie(vie["etape"]), strict=True):
            toile.itemconfigure(1, fill=couleur)
        fenetre.after(PERIODE_VIE_MS, _clignote)

    def _surveille() -> None:
        """Lit la file du thread de test et met l'UI à jour."""
        try:
            evenement = file.get_nowait()
        except queue.Empty:
            # Barre qui roule si la progression stagne (relecture en cours…).
            if (vie["active"] and str(barre["mode"]) != "indeterminate"
                    and time.monotonic() - vie["dernier"] > DELAI_STAGNATION):
                barre.stop()
                barre.config(mode="indeterminate")
                barre.start(12)
            fenetre.after(100, _surveille)
            return
        vie["dernier"] = time.monotonic()
        if isinstance(evenement, tuple):  # (écrits, libre, reste) : progression
            ecrits, libre, reste = evenement
            if str(barre["mode"]) == "indeterminate":  # la progression revient
                barre.stop()
                barre.config(mode="determinate")
            progression.set(100 * ecrits / max(libre, 1))
            temps_restant.set(
                f"~ {_duree_lisible(reste)} restantes" if reste is not None
                else "estimation du temps restant..."
            )
            fenetre.after(100, _surveille)
        else:  # bilan final
            vie["active"] = False
            if str(barre["mode"]) == "indeterminate":
                barre.stop()
                barre.config(mode="determinate")
            bilan.set(evenement)
            temps_restant.set("")
            progression.set(100)
            _fixe_diodes(DIODE_VERTE if evenement == test_remplissage.BILAN_SUCCES
                         else DIODE_ROUGE)
            bouton.config(state="normal")
            # La chaîne de surveillance ne doit jamais mourir : un second
            # test lancé dans la même fenêtre serait sinon sans témoin.
            fenetre.after(100, _surveille)

    _surveille()
    return fenetre
