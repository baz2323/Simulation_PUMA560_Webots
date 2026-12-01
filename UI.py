import socket
import struct
import threading
import time
import tkinter as tk

root = tk.Tk()
root.title("Joint Control")

pas_liste = [0.001, 0.01, 0.1, 1]
valeur_var = tk.DoubleVar(value=0.0)
port = 12345
periode_envoi = 0.05  # 50 ms (~20 envois/sec)

# Valeur partagée entre le thread UI (Tkinter) et le thread réseau (socket)
valeur_verrou = threading.Lock()
valeur_courante = 0.0


def mettre_a_jour_valeur_partagee(nouvelle_val):
    global valeur_courante
    with valeur_verrou:
        valeur_courante = float(nouvelle_val)


def lire_valeur_partagee():
    with valeur_verrou:
        return valeur_courante


def ajuster(delta):
    nouvelle_val = round(scale.get() + delta, 3)
    scale.set(nouvelle_val)


def reinitialiser():
    scale.set(0.0)


def afficher_valeur(valeur):
    val_float = float(valeur)
    mettre_a_jour_valeur_partagee(val_float)
    print("Valeur actuelle :", val_float)


def diffuser_vers_client(c, addr):
    print(f"Flux démarré pour {addr}")
    try:
        while True:
            val = lire_valeur_partagee()
            data = struct.pack("!f", val)
            c.sendall(data)
            time.sleep(periode_envoi)
    except (BrokenPipeError, ConnectionResetError, OSError):
        print(f"Client déconnecté : {addr}")
    finally:
        c.close()


def serveur_socket():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("127.0.0.1", port))
        s.listen(5)
        print(f"Serveur en écoute sur 127.0.0.1:{port}")

        while True:
            c, addr = s.accept()
            diffuser_vers_client(c, addr)
    except OSError as e:
        print("Erreur socket :", e)
    finally:
        s.close()


# Démarrage du serveur en arrière-plan pour ne pas bloquer Tkinter
thread_serveur = threading.Thread(target=serveur_socket, daemon=True)
thread_serveur.start()

scale = tk.Scale(
    root,
    from_=-2.792,
    to=2.792,
    resolution=0.001,
    digits=4,
    orient="horizontal",
    length=520,
    sliderlength=22,
    width=18,
    variable=valeur_var,
    command=afficher_valeur,
)
scale.set(0.0)
scale.pack(padx=20, pady=(16, 10))

# Cadre visible autour de tous les boutons de pas et du bouton 0.0
cadre_boutons = tk.LabelFrame(
    root,
    text="Pas / Reset",
    padx=10,
    pady=8,
    relief="groove",
    borderwidth=2,
)
cadre_boutons.pack(padx=20, pady=(0, 18))

for p in reversed(pas_liste):
    tk.Button(
        cadre_boutons,
        text=f"-{p}",
        width=6,
        command=lambda d=p: ajuster(-d),
    ).pack(side=tk.LEFT, padx=3)

tk.Button(
    cadre_boutons,
    text="0.0",
    width=6,
    command=reinitialiser,
).pack(side=tk.LEFT, padx=8)

for p in pas_liste:
    tk.Button(
        cadre_boutons,
        text=f"+{p}",
        width=6,
        command=lambda d=p: ajuster(d),
    ).pack(side=tk.LEFT, padx=3)

# Force le calcul de la géométrie avant l'affichage pour éviter les boutons coupés
root.update_idletasks()
root.minsize(root.winfo_reqwidth(), root.winfo_reqheight())
root.geometry(f"{root.winfo_reqwidth()}x{root.winfo_reqheight()}")

root.mainloop()