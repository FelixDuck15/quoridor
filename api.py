"""Module d'API du jeu Quoridor

Attributes:
    URL (str): Constante représentant le début de l'url du serveur de jeu.

Functions:
    * créer_une_partie - Créer une nouvelle partie et retourne l'état de cette dernière.
    * récupérer_une_partie - Retrouver l'état d'une partie spécifique.
    * appliquer_un_coup - Exécute un coup et retourne le nouvel état de jeu.
"""

import requests

URL = "https://pax.ulaval.ca/quoridor/api/a25/"


def créer_une_partie(idul, secret):
    """Créer une partie

    Args:
        idul (str): idul du joueur
        secret (str): secret récupéré depuis le site de PAX

    Raises:
        PermissionError: Erreur levée lorsque le serveur retourne un code 401.
        RuntimeError: Erreur levée lorsque le serveur retourne un code 406.
        ConnectionError: Erreur levée lorsque le serveur retourne un code autre que 200, 401 ou 406

    Returns:
        tuple: Tuple constitué de l'identifiant de la partie en cours
            et de l'état courant du jeu, après avoir décodé
            le JSON de sa réponse.
    """

    rep = requests.get(f"{URL}/jeux", auth=("fagui17",secret))  # Création de la partie
    rep = requests.post(f"{URL}/jeux",auth=(idul, secret),)

    # Gestion des erreurs
    if rep.status_code == 401:
        raise PermissionError("Erreur 401: Permission refusée.")
    elif rep.status_code == 406:
        raise RuntimeError("Erreur 406: Requête non acceptable.")
    elif rep.status_code != 200:
        raise ConnectionError(f"Erreur {rep.status_code}: Problème de connexion au serveur.")
    
    # Décodage de la réponse JSON
    try:
        reponse_json = rep.json()
        identifiant_partie = reponse_json.get("id")
        etat_courant = reponse_json.get("état")
        return identifiant_partie, etat_courant

    # Gestion d'erreur si le JSON ne peut pas être décodé
    except requests.exceptions.JSONDecodeError:
        raise RuntimeError("Succès (200) mais impossible de décoder la réponse JSON.")


def appliquer_un_coup(id_partie, coup, position, idul, secret):
    """Appliquer un coup

    Args:
        id_partie (str): Identifiant de la partie.
        coup (str): Type de coup du joueur :
                            'D' pour déplacer le jeton,
                            'MH' pour placer un mur horizontal,
                            'MV' pour placer un mur vertical;
        position (list): La position [x, y] du coup.
        idul (str): idul du joueur
        secret (str): secret récupéré depuis le site de PAX

    Raises:
        StopIteration: Erreur levée lorsqu'il y a un gagnant dans la réponse du serveur.
        PermissionError: Erreur levée lorsque le serveur retourne un code 401.
        ReferenceError: Erreur levée lorsque le serveur retourne un code 404.
        RuntimeError: Erreur levée lorsque le serveur retourne un code 406.
        ConnectionError: Erreur levée lorsque le serveur retourne un code autre que 200, 401 ou 406

    Returns:
        tuple: Tuple constitué du coup joué par le serveur et de la position du coup,
    """ 
    # Envoi de la requête au serveur
    rep = requests.put( f"{URL}/jeux/{id_partie}", auth=(idul, secret),
                       json={
                                "coup": coup,
                                "position": position
                        }
    )
    rep.json()

    # Gestion des erreurs
    if rep.status_code == 401:
        raise PermissionError("Erreur 401: Permission refusée.")
    elif rep.status_code == 406:
        raise RuntimeError("Erreur 406: Coup interdit.")
    elif rep.status_code != 200:
        raise ConnectionError(f"Erreur {rep.status_code}: Problème de connexion au serveur.")
    if rep.json().get("gagnant") is not None:   # Vérification de la présence d'un gagnant
        raise StopIteration(rep.json().get("gagnant"))
    return rep.json().get("coup"), rep.json().get("position")   # Retourne le coup et la position joués par le serveur

def récupérer_une_partie(id_partie, idul, secret):
    """Récupérer une partie

    Args:
        id_partie (str): identifiant de la partie à récupérer
        idul (str): idul du joueur
        secret (str): secret récupéré depuis le site de PAX

    Raises:
        PermissionError: Erreur levée lorsque le serveur retourne un code 401.
        ReferenceError: Erreur levée lorsque le serveur retourne un code 404.
        RuntimeError: Erreur levée lorsque le serveur retourne un code 406.
        ConnectionError: Erreur levée lorsque le serveur retourne un code autre que 200, 401 ou 406

    Returns:
        tuple: Tuple constitué de l'identifiant de la partie en cours
            et de l'état courant du jeu, après avoir décodé
            le JSON de sa réponse.
    """
    rep = requests.get(f"{URL}/jeux/{id_partie}", auth=(idul, secret))  # Récupération de la partie

    # Gestion des erreurs
    if rep.status_code == 401:
        raise PermissionError("Erreur 401: Permission refusée.")
    elif rep.status_code == 406:
        raise RuntimeError("Erreur 406: Requête non acceptable.")
    elif rep.status_code != 200:
        raise ConnectionError(f"Erreur {rep.status_code}: Problème de connexion au serveur.")

    # Décodage de la réponse JSON
    json = rep.json()
    identifiant_partie = json.get("id")
    etat_courant = json.get("état")
    gagnant = json.get("gagnant")
    return identifiant_partie, etat_courant, gagnant  # Retourne l'identifiant de la partie et l'état courant du jeu
