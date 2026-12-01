import socket
import struct # convertit les octets binaires en nombre  

port = 12345


def lire_exact(sock, nb_octets):
    buffer = bytearray()
    while len(buffer) < nb_octets:
        chunk = sock.recv(nb_octets - len(buffer))
        if not chunk:
            return None
        buffer.extend(chunk)
    return bytes(buffer)


def recevoir_en_continu(host="127.0.0.1", port=12345):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    derniere_val = None

    try:
        s.connect((host, port))
        print("Connecté, lecture continue des valeurs...")

        while True:
            data = lire_exact(s, 4)
            if data is None:
                print("Connexion fermée par l'émetteur.")
                break

            (val,) = struct.unpack("!f", data)
            val = round(val, 3)

            # Affiche uniquement quand la valeur change
            if val != derniere_val:
                derniere_val = val
                print(f"Nouvelle valeur reçue : {val:.3f}")

    except ConnectionRefusedError:
        print("Émetteur non disponible (connexion refusée).")
    except KeyboardInterrupt:
        print("\nArrêt de la lecture.")
    finally:
        s.close()


if __name__ == "__main__":
    recevoir_en_continu(port=port)