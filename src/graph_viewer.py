import tkinter as tk
from tkinter import ttk, Canvas, Frame
from node import Node
from objective import Objective
import math

class GraphViewer:
    """Visualiseur d'arbre pour les objectifs"""
    
    def __init__(self, root_node: Node, window_width=1200, window_height=800):
        self.root_node = root_node
        self.window_width = window_width
        self.window_height = window_height
        
        # Configuration du rendu
        self.node_radius = 40
        self.horizontal_spacing = 100  # espacement minimal entre les nœuds
        self.vertical_spacing = 150
        self.selected_node = None
        self.min_x_margin = 80
        self.max_x_margin = 80
        self.subtree_widths = {}  # Cache des largeurs de sous-arbres
        
        # Couleurs
        self.color_normal = "#E8F4F8"
        self.color_done = "#90EE90"
        self.color_selected = "#FFD700"
        self.color_line = "#333333"
        
    def display(self):
        """Affiche le viewer dans une fenêtre Tkinter"""
        root = tk.Tk()
        root.title("Visualiseur d'Objectifs")
        root.geometry(f"{self.window_width}x{self.window_height}")
        
        # Canvas pour dessiner l'arbre
        self.canvas = Canvas(
            root,
            width=self.window_width,
            height=self.window_height,
            bg="white",
            relief=tk.SUNKEN,
            bd=2
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Bind des événements
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)
        
        # Calcul des positions
        self.node_positions = {}
        self.subtree_widths = {}
        
        # D'abord calculer la largeur de chaque sous-arbre
        self._calculate_subtree_widths(self.root_node)
        
        # Puis positionner les nœuds
        self._calculate_positions(self.root_node, self.window_width // 2, 50)
        
        # Dessiner l'arbre
        self._draw_tree()
        
        root.mainloop()
    
    def _calculate_subtree_widths(self, node: Node) -> float:
        """Calcule la largeur totale nécessaire pour un sous-arbre (y compris les enfants)"""
        if not node.children:
            # Une feuille a une largeur minimale
            width = self.horizontal_spacing
        else:
            # La largeur est la somme des largeurs des enfants
            children_width = sum(self._calculate_subtree_widths(child) for child in node.children)
            width = max(children_width, self.horizontal_spacing)
        
        self.subtree_widths[id(node)] = width
        return width
    
    def _calculate_positions(self, node: Node, x: float, y: float):
        """Positionne les nœuds en utilisant les largeurs de sous-arbres pré-calculées"""
        self.node_positions[id(node)] = (x, y)
        
        if not node.children:
            return
        
        # Calculer la position de départ pour les enfants
        total_children_width = sum(self.subtree_widths[id(child)] for child in node.children)
        start_x = x - total_children_width / 2
        
        # Positionner chaque enfant
        current_x = start_x
        for child in node.children:
            child_width = self.subtree_widths[id(child)]
            # Positionner l'enfant au centre de sa largeur allouée
            child_x = current_x + child_width / 2
            child_y = y + self.vertical_spacing
            self._calculate_positions(child, child_x, child_y)
            current_x += child_width
    
    def _draw_tree(self):
        """Dessine l'arbre complet"""
        self.canvas.delete("all")
        
        # D'abord les lignes
        self._draw_connections(self.root_node)
        
        # Ensuite les noeuds
        self._draw_nodes(self.root_node)
    
    def _draw_connections(self, node: Node):
        """Dessine les lignes de connexion parent->enfant"""
        if not node.children:
            return
        
        parent_x, parent_y = self.node_positions[id(node)]
        
        for child in node.children:
            child_x, child_y = self.node_positions[id(child)]
            
            # Dessiner une ligne
            self.canvas.create_line(
                parent_x, parent_y,
                child_x, child_y,
                fill=self.color_line,
                width=2,
                tags="connection"
            )
            
            # Continuer avec les enfants
            self._draw_connections(child)
    
    def _draw_nodes(self, node: Node):
        """Dessine tous les noeuds de manière récursive"""
        x, y = self.node_positions[id(node)]
        
        # Déterminer la couleur
        if id(node) == id(self.selected_node):
            color = self.color_selected
        elif node.objective.done:
            color = self.color_done
        else:
            color = self.color_normal
        
        # Dessiner le cercle
        node_id = self.canvas.create_oval(
            x - self.node_radius, y - self.node_radius,
            x + self.node_radius, y + self.node_radius,
            fill=color,
            outline=self.color_line,
            width=2,
            tags=("node", id(node))
        )
        
        # Dessiner le texte (objectif)
        text_id = self.canvas.create_text(
            x, y,
            text=self._truncate_text(node.objective.name, 15),
            font=("Arial", 10, "bold"),
            fill="black",
            tags=("node_text", id(node))
        )
        
        # Associer les clics
        self.canvas.tag_bind(node_id, "<Button-1>", lambda e: self._on_node_click(node))
        self.canvas.tag_bind(text_id, "<Button-1>", lambda e: self._on_node_click(node))
        
        # Récursivement dessiner les enfants
        for child in node.children:
            self._draw_nodes(child)
    
    def _truncate_text(self, text: str, max_len: int) -> str:
        """Tronque le texte s'il est trop long"""
        if len(text) > max_len:
            return text[:max_len-2] + ".."
        return text
    
    def _on_node_click(self, node: Node):
        """Gère le clic sur un noeud"""
        self.selected_node = node
        self._draw_tree()
        self._show_node_info(node)
    
    def _show_node_info(self, node: Node):
        """Affiche les informations du noeud sélectionné"""
        info = f"Objectif: {node.objective.name}\n"
        info += f"Statut: {'✓ Complété' if node.objective.done else '✗ En cours'}\n"
        info += f"Enfants: {len(node.children)}"
        print(info)
    
    def _on_canvas_click(self, event):
        """Gère le clic sur le canvas (déselectionner)"""
        if event.widget == self.canvas:
            self.selected_node = None
            self._draw_tree()
    
    def _on_mousewheel(self, event):
        """Gère le zoom à la molette"""
        # Implémentation de zoom si nécessaire
        pass


def visualize_tree(root_node: Node, width=1200, height=800):
    """Fonction helper pour visualiser rapidement un arbre"""
    viewer = GraphViewer(root_node, width, height)
    viewer.display()
