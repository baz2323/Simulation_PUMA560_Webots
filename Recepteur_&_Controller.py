import socket
import struct # convertit les octets binaires en nombre
import math
from controller import Robot 

robot = Robot()
timestep = int(robot.getBasicTimeStep())
motor1 = robot.getDevice("joint1")

step_count = 0
target_pos = 0

# while robot.step(timestep) != -1:
#     val = scale.get()
#     motor1.setPosition(val)
#     step_count += 1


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

        while True and robot.step(timestep) != -1:
            step_count = 0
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

            motor1.setPosition(derniere_val)
            step_count += 1

    except ConnectionRefusedError:
        print("Émetteur non disponible (connexion refusée).")
    except KeyboardInterrupt:
        print("\nArrêt de la lecture.")
    finally:
        s.close()


if __name__ == "__main__":
    recevoir_en_continu(port=port)