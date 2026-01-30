import json
from pathlib import Path
from node import Node
from objective import Objective


def node_to_dict(node: Node) -> dict:
    """Convertit un nœud et ses enfants en dictionnaire"""
    return {
        "name": node.objective.name,
        "done": node.objective.done,
        "children": [node_to_dict(child) for child in node.children]
    }


def dict_to_node(data: dict) -> Node:
    """Convertit un dictionnaire en nœud et ses enfants"""
    objective = Objective(data["name"], data.get("done", False))
    node = Node(objective)
    
    for child_data in data.get("children", []):
        child_node = dict_to_node(child_data)
        node.add_child(child_node)
    
    return node


def export_tree(root_node: Node, filepath: str) -> bool:
    """Exporte un arbre en fichier JSON"""
    try:
        data = node_to_dict(root_node)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        print(f"Erreur lors de l'export: {e}")
        return False


def import_tree(filepath: str) -> Node:
    """Importe un arbre depuis un fichier JSON"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return dict_to_node(data)
    except Exception as e:
        print(f"Erreur lors de l'import: {e}")
        return None


def list_saved_trees(directory: str = ".") -> list:
    """Liste tous les fichiers d'arbres sauvegardés"""
    path = Path(directory)
    return [f.name for f in path.glob("*.tree.json")]
