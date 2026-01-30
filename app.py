import sys
sys.path.insert(0, '/home/ethan/projects/graph_objectives/src')

from node import Node
from objective import Objective
from ui import launch_ui

def create_sample_tree() -> Node:
    """Crée un arbre d'exemple pour tester le visualiseur"""
    # Noeud racine
    root = Node(Objective("Apprendre Python"))
    
    # Premiers enfants
    basics = Node(Objective("Apprendre les bases"))
    advanced = Node(Objective("Concepts avancés"))
    projects = Node(Objective("Réaliser des projets"))
    
    root.add_child(basics)
    root.add_child(advanced)
    root.add_child(projects)
    
    # Enfants de "Apprendre les bases"
    basics.add_child(Node(Objective("Variables et types")))
    basics.add_child(Node(Objective("Boucles et conditions")))
    basics.add_child(Node(Objective("Fonctions")))
    
    # Enfants de "Concepts avancés"
    advanced.add_child(Node(Objective("POO")))
    advanced.add_child(Node(Objective("Décorateurs")))
    
    # Enfants de "Réaliser des projets"
    projects.add_child(Node(Objective("Calculatrice")))
    projects.add_child(Node(Objective("Todo App")))
    
    # Marquer certains comme done
    basics.children[0].objective.mark_done()
    
    return root

def main() -> int:
    root = create_sample_tree()
    launch_ui(root)
    return 0

if __name__ == "__main__":
    exit(main())