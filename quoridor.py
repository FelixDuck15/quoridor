"""Module de la classe Quoridor

Classes:
    * Quoridor - Classe pour encapsuler le jeu Quoridor.
    * interpréter_la_ligne_de_commande - Génère un interpréteur de commande.
"""

import argparse
from copy import deepcopy
import networkx as nx
from quoridor_error import QuoridorError
from graphe import construire_graphe

grille = """   -----------------------------------
9 | .   .   .   .   .   .   .   .   . |
  |                                   |
8 | .   .   .   .   .   .   .   .   . |
  |                                   |
7 | .   .   .   .   .   .   .   .   . |
  |                                   |
6 | .   .   .   .   .   .   .   .   . |
  |                                   |
5 | .   .   .   .   .   .   .   .   . |
  |                                   |
4 | .   .   .   .   .   .   .   .   . |
  |                                   |
3 | .   .   .   .   .   .   .   .   . |
  |                                   |
2 | .   .   .   .   .   .   .   .   . |
  |                                   |
1 | .   .   .   .   .   .   .   .   . |
--|-----------------------------------
  | 1   2   3   4   5   6   7   8   9
"""


class Quoridor:
    """Classe pour encapsuler le jeu Quoridor.

    Vous ne devez pas créer d'autre attributs pour votre classe.

    Attributes:
        joueurs (List): Un itérable de deux dictionnaires joueurs
            dont le premier est toujours celui qui débute la partie.
        murs (Dict): Un dictionnaire contenant une clé 'horizontaux' associée à
            la liste des positions [x, y] des murs horizontaux, et une clé 'verticaux'
            associée à la liste des positions [x, y] des murs verticaux.
        tour (int): Un entier positif représentant le tour du jeu (1 pour le premier tour).
    """

    def __init__(self, joueurs, murs=None, tour=1):
        """Constructeur de la classe Quoridor.

        Initialise une partie de Quoridor avec les joueurs, les murs et le tour spécifiés,
        en s'assurant de faire une copie profonde de tout ce qui a besoin d'être copié.

        Cette méthode ne devrait pas être modifiée.

        Args:
            joueurs (List): un itérable de deux dictionnaires joueurs
                dont le premier est toujours celui qui débute la partie.
            murs (Dict, optionnel): Un dictionnaire contenant une clé 'horizontaux' associée à
                la liste des positions [x, y] des murs horizontaux, et une clé 'verticaux'
                associée à la liste des positions [x, y] des murs verticaux.
                tour (int, optionnel): Un entier positif représentant le tour du jeu 
                (1 pour le premier tour).
        """
        self.tour = tour
        self.joueurs = deepcopy(joueurs)
        self.murs = deepcopy(murs or {"horizontaux": [], "verticaux": []})

    def état_partie(self):
        """Produire l'état actuel du jeu.

        Cette méthode ne doit pas être modifiée.

        Returns:
            Dict: Une copie de l'état actuel du jeu sous la forme d'un dictionnaire.
                  Notez que les positions doivent être sous forme de liste [x, y] uniquement.
        """
        return deepcopy(
            {
                "tour": self.tour,
                "joueurs": self.joueurs,
                "murs": self.murs,
            }
        )

    def formater_entête(self):
        """Formater la représentation graphique de la légende.

        Returns:
            str: Chaîne de caractères représentant la légende.
        """
        dictio = {}
        tete = "Légende:\n"
        player = []
        for x in range(len(self.joueurs)):
            player.append(self.joueurs[x]["nom"])

        # Numéro des joueurs
        if len(player[0]) >= len(player[1]):
            player[1] += "," + " " * (len(player[0]) - len(player[1]))
            player[0] = (f"{player[0]},")
        else:
            player[0] += "," + " " * (len(player[1]) - len(player[0]))
            player[1] = (f"{player[1]},")

        # Parcourir la liste des joueurs pour formater la légende
        for joueur in self.joueurs:
            dictio.update({"nom": player[self.joueurs.index(joueur)]})
            dictio.update({"murs": joueur["murs"]})
            dictio.update({"position": joueur["position"]})
            tete += f"   {self.joueurs.index(joueur)+1}={dictio['nom']} murs={'|' * dictio['murs']}\n"

        # Retourne la légende formatée
        return tete  

    def formater_le_damier(self):
        """Formater la représentation graphique du damier.

        Returns:
            str: Chaîne de caractères représentant le damier.
        """
        global grille
        old_grille = [list(ligne) for ligne in grille.splitlines()]

        # Placer les pions des joueurs sur le damier
        for joueur in self.joueurs:
            x, y = joueur["position"]
            damier_y = (10 - y) * 2 - 1
            damier_x = (x * 4)
            old_grille[damier_y][damier_x] = str(self.joueurs.index(joueur) + 1)

        # Placer les murs horizontaux sur le damier
        for mur in self.murs["horizontaux"]:
            x, y = mur
            damier_y = (10 - y) * 2
            damier_x = (x * 4) - 1
            
            # On peut utiliser un "slice" pour remplacer 7 caractères d'un coup
            old_grille[damier_y][damier_x : damier_x + 7] = ["-"] * 7

        # Placer les murs verticaux sur le damier
        for mur in self.murs["verticaux"]:
            x, y = mur
            damier_y = (10 - y) * 2 - 1
            damier_x = (x * 4) - 2
            
            # Modification directe sur 3 lignes
            for i in range(3):
                old_grille[damier_y - i][damier_x] = "|"

        game_grille = ["".join(ligne) for ligne in old_grille]
        game_grille = "\n".join(game_grille)
        return str(game_grille) + "\n"

    def __str__(self):
        """Représentation en art ascii de l'état actuel de la partie.

        Cette représentation est la même que celle du projet précédent.

        Returns:
            str: La chaîne de caractères de la représentation.
        """
        head = self.formater_entête()
        board = self.formater_le_damier()
        return head + board

    def déplacer_un_joueur(self, joueur, position):
        """Déplace un jeton.

        Pour le joueur spécifié, déplacer son jeton à la position spécifiée.

        Args:
            joueur (str): le nom du joueur.
            position (List[int, int]): La liste [x, y] de la position du jeton (1<=x<=9 et 1<=y<=9).

        Raises:
            QuoridorError: La position est invalide (en dehors du damier).
            QuoridorError: La position est invalide pour l'état actuel du jeu.
        """
        for p in self.joueurs:
            if p["nom"] == joueur:
                x_old, y_old = p["position"]
                x, y = position
                x = abs((x * 4))
                y = abs(((10 - y) * 2) - 1)
                x_old = abs((x_old * 4))
                y_old = abs(((10 - y_old) * 2) - 1)

                dx = x - x_old
                dy = y - y_old

                # Limite du damier
                if x < 2 or x > 38 or y < 1  or y > 18:
                    raise QuoridorError("La position est invalide (en dehors du damier).")
                
                # Deplacement
                elif dx == 0 and dy == 0:
                    raise QuoridorError("La position est invalide (pas de déplacement).")
                
                # 1 case seulement
                if (abs(dx) > 4 and dy == 0) or (abs(dy) > 2 and dx == 0):
                    adversaire_present = False
                    for autre_j in self.joueurs:
                        if autre_j["nom"] != joueur:
                            mid_x, mid_y = p["position"]
                            # s'il y a un joueur en avant
                            if autre_j["position"] == [mid_x, mid_y - 1]:
                                adversaire_present = True
                            elif autre_j["position"] == [mid_x - 1, mid_y]:
                                adversaire_present = True
                            elif autre_j["position"] == [mid_x, mid_y + 1]:
                                adversaire_present = True
                            elif autre_j["position"] == [mid_x + 1, mid_y]: 
                                adversaire_present = True
                    
                    if not adversaire_present:
                        raise QuoridorError("La position est invalide pour l'état actuel du jeu.")
                    
                    # Verifie s'il y a un mur 
                    elif adversaire_present:
                        for m in self.murs["horizontaux"]:
                            m_y = abs((10 - m[1]) * 2)
                            m_debut = (abs(m[0] * 4))-1
                            m_fin = abs((m[0] * 4) -1) +6
                            
                            if dy == -2: # avance
                                if (y_old - 1) ==  m_y: 
                                    if m_debut< x < m_fin :
                                        raise QuoridorError("La position est invalide pour l'état actuel du jeu.")
                                    
                            elif dy == 2: # recule
                                if (y_old + 1) ==  m_y: 
                                    if m_debut< x < m_fin :
                                        raise QuoridorError("La position est invalide pour l'état actuel du jeu.")

                        for m in self.murs["verticaux"]:
                            m_x = (abs(m[0] * 4) - 2)
                            m_height = abs((10 - m[1]) * 2) -1

                            if  dx== -4: #gauche
                                if m_x == x_old - 2:
                                    if (m_height - 3) <= y <= m_height:
                                        raise QuoridorError("La position est invalide pour l'état actuel du jeu.")

                            
                            if  dx== 4: #droite
                                if m_x == x_old + 2:
                                    if (m_height - 3) <= y <= m_height:
                                        raise QuoridorError("La position est invalide pour l'état actuel du jeu.")
                        

                # Diagonale
                elif (abs(dx) == 4 and abs(dy) == 2) :
                    raise QuoridorError("La position est invalide pour l'état actuel du jeu.")
                
                # Murs horizontaux
                for m in self.murs["horizontaux"]:
                    m_y = abs((10 - m[1]) * 2)
                    m_debut = (abs(m[0] * 4))-1
                    m_fin = abs((m[0] * 4) -1) +6
                    
                    if dy == -2: # avance
                        if (y_old - 1) ==  m_y: 
                            if m_debut< x < m_fin :
                                raise QuoridorError("La position est invalide pour l'état actuel du jeu.")
                            
                    elif dy == 2: # recule
                        if (y_old + 1) ==  m_y: 
                            if m_debut< x < m_fin :
                                raise QuoridorError("La position est invalide pour l'état actuel du jeu.")
                            
                # Murs Verticaux
                for m in self.murs["verticaux"]:
                    m_x = (abs(m[0] * 4) - 2)
                    m_height = abs((10 - m[1]) * 2) -1

                    if  dx== -4: #gauche
                        if m_x == x_old - 2:
                            if (m_height - 3) <= y <= m_height:
                                raise QuoridorError("La position est invalide pour l'état actuel du jeu.")

                    
                    if  dx== 4: #droite
                        if m_x == x_old + 2:
                            if (m_height - 3) <= y <= m_height:
                                raise QuoridorError("La position est invalide pour l'état actuel du jeu.")

                else:
                    p["position"] = position
        
    def placer_un_mur(self, joueur, position, orientation):
        """Placer un mur.

        Pour le joueur spécifié, placer un mur à la position spécifiée.

        Args:
            joueur (str): le nom du joueur.
            position (List[int, int]): la liste [x, y] de la position du mur.
            orientation (str): l'orientation du mur ('MH' ou 'MV').

        Raises:
            QuoridorError: Le joueur a déjà placé tous ses murs.
            QuoridorError: La position est invalide (en dehors du damier).
            QuoridorError: Un mur occupe déjà cette position.
            QuoridorError: Vous ne pouvez pas enfermer un joueur.
        """
        for p in self.joueurs:
            if p["nom"] == joueur:
                if p["murs"] == 0:
                    raise QuoridorError("Le joueur a déjà placé tous ses murs.")
                
                # Vérife si les murs sont sont dans le damier
                x, y = position
                if x < 0 or x > 9 or y < 0 or y > 9:
                    raise QuoridorError("La position est invalide (en dehors du damier).")
                
                # Murs horizontaux
                if orientation == 'MH':
                    if position in self.murs["horizontaux"]:
                        raise QuoridorError("Un mur occupe déjà cette position.")
                    else:
                        self.murs["horizontaux"].append(position)
                        p["murs"] -= 1
            
                # Murs verticaux
                elif orientation == 'MV':
                    if position in self.murs["verticaux"]:
                        raise QuoridorError("Un mur occupe déjà cette position.")
                    else:
                        self.murs["verticaux"].append(position)
                        p["murs"] -= 1
                
                else:
                    raise QuoridorError("Orientation de mur invalide.")

    def appliquer_un_coup(self, joueur, coup, position):
        """Appliquer un coup

        Cette méthode permet d'appliquer un coup à l'état actuel du jeu.

        Si le coup appliqué provient du joueur 2, vous devez incrémenter le tour.

        Args:
            joueur (str): le nom du joueur.
            coup (str): Le type de coup
                'D' pour déplacer le jeton
                'MH' pour placer un mur horizontal
                'MV' pour placer un mur vertical
            position (List[int, int]): La liste [x, y] de la position du coup.

        Raises:
            QuoridorError: Le joueur n'existe pas.
            QuoridorError: Le type de coup est invalide.
            QuoridorError: La partie est déjà terminée.

            --- Peuvent être levées par déplacer_un_joueur ou placer_un_mur ---
            QuoridorError: Le joueur a déjà placé tous ses murs.
            QuoridorError: Un mur occupe déjà cette position.
            QuoridorError: Vous ne pouvez pas enfermer un joueur.
            QuoridorError: La position est invalide (en dehors du damier).
            QuoridorError: La position est invalide pour l'état actuel du jeu.

        Returns:
            tuple: Un tuple composé d'un type de coup et de la position.
               Le type de coup est une chaîne de caractères.
               La position est une liste de 2 entier [x, y].
        """
        # Validation si partie fini
        if self.partie_terminée():
            raise QuoridorError("La partie est déjà terminée.")
        
        #vérification si le joueur existe
        joueur_existe = False
        for p in self.joueurs:
            if p["nom"] == joueur:
                joueur_existe = True
                break
        
        if not joueur_existe:
            raise QuoridorError("Le joueur n'existe pas.")
        
        # coup de déplacement
        if coup == 'D':
            self.déplacer_un_joueur(joueur, position)
        
        # coup de murs
        elif coup == 'MH' or coup == 'MV':
            self.placer_un_mur(joueur, position, coup)
        
        else:
            raise QuoridorError("Le type de coup est invalide.")
        
        # Incrémenter le tour si le coup provient du joueur 2
        if self.joueurs.index(p) == 1:
            self.tour += 1
        
        return coup, position

    def sélectionner_un_coup(self, joueur):
        """Récupérer le coup

        Notez que seul 2 questions devrait être posée à l'utilisateur.

        Notez aussi que cette méthode ne devrait pas modifier l'état du jeu.

        En cas de coup invalide, cette méthode doit afficher le message d'erreur
        et redemander un coup jusqu'à ce qu'un coup valide soit entré.

        Args:
            joueur (str): le nom du joueur.

        Returns:
            tuple: Un tuple composé d'un type de coup et de la position.
               Le type de coup est une chaîne de caractères.
               La position est une liste de 2 entier [x, y].
        """
        while True:
            try:
                # si on veut selectionner les coups
                coup = input("Entrez le type de coup (D, MH, MV) : ")
                position_str = input("Entrez la coordonnée: ")
                position = [int(coord) for coord in position_str.split(",")]
            
                try:    # Vérification du coup si fonctionnel ou pas
                    copie_validation = self.état_partie()
                    copie_validation_quoridor = Quoridor(
                        copie_validation["joueurs"],
                        copie_validation["murs"],
                        copie_validation["tour"],)

                    copie_validation_quoridor.appliquer_un_coup(joueur, coup, position)
                    return coup, position
                    

                except QuoridorError as e:
                    # Gérer l'exception si le coup est invalide
                    print(f"\nERREUR ! Coup invalide : {e}")
                    print("Veuillez réessayer.")
                    # La boucle 'while True' recommence
            
            except ValueError:
                print("\nERREUR ! Format de position invalide.\nVeuillez réessayer.")
            
    def partie_terminée(self):
        """Déterminer si la partie est terminée.

        Returns:
            str/bool: Le nom du gagnant si la partie est terminée; False autrement.
        """
        for joueur in self.joueurs: # vérification de la position des joueurs
            x, y = joueur["position"]
            # s'il y a un gagnant
            if (joueur == self.joueurs[0] and y == 9) or (joueur == self.joueurs[1] and y == 1):
                return joueur["nom"]
        
        return False
    
    def jouer_un_coup(self, joueur):
        """Jouer un coup automatique pour un joueur.

        Pour le joueur spécifié, jouer automatiquement son meilleur coup pour l'état actuel
        de la partie. Ce coup est soit le déplacement de son jeton, soit le placement d'un
        mur horizontal ou vertical.

        Args:
            joueur (str): le nom du joueur.

        Raises:
            QuoridorError: Le joueur n'existe pas.
            QuoridorError: La partie est déjà terminée.

        Returns:
            tuple: Un tuple composé d'un type de coup et de la position.
               Le type de coup est une chaîne de caractères.
               La position est une liste de 2 entier [x, y].
        """
        #verif si partie fini 
        if self.partie_terminée():
            raise QuoridorError("La partie est déjà terminée.")
        
        # Verif si joueur existe
        index_joueur = -1
        for i, j_data in enumerate(self.joueurs):
            if j_data['nom'] == joueur:
                index_joueur = i
                break

        if index_joueur == -1:
            raise QuoridorError("Le joueur n'existe pas.")
        
        joueurs_positions = [tuple(j['position']) for j in self.joueurs]
        graphe = construire_graphe(joueurs_positions, self.murs["horizontaux"], self.murs["verticaux"])
        target = "B1" if index_joueur == 0 else "B2"

        try:
            chemin = nx.shortest_path(graphe, joueurs_positions[0], target)
        except nx.NetworkXNoPath:
            raise QuoridorError("Aucun chemin trouvé vers la victoire.")

        prochain_coup = chemin[1]
        pos_finale = list(prochain_coup)
        self.appliquer_un_coup(joueur, 'D', pos_finale)
        return ('D', pos_finale)
        
def interpréter_la_ligne_de_commande():
    """Génère un interpréteur de commande.

    Returns:
        Namespace: Un objet Namespace tel que retourné par parser.parse_args().
                   Cette objet aura l'attribut «idul» représentant l'idul du joueur.
    """
    parser = argparse.ArgumentParser(description="Jeu nécessitant l'IDUL du joueur pour obtenir un secret.")    # Création de l'interpréteur de commande
    parser.add_argument(
        # Pour debugging, on met une valeur par défaut
        "--idul",
        default="fagui17",
        dest="idul",

        # Pour le code final
        # "idul",
        # type=str,
        help="IDUL du joueur"
    )
    return parser.parse_args()