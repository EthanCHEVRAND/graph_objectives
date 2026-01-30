import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, Frame, Canvas, Button, Label, Entry, Text, filedialog
from node import Node
from objective import Objective
from logic import export_tree, import_tree
import math

class GraphViewerUI:
    """Interface complète pour visualiser et gérer un arbre d'objectifs"""
    
    def __init__(self, root_node: Node, window_width=1400, window_height=900):
        self.root_node = root_node
        self.window_width = window_width
        self.window_height = window_height
        self.selected_node = None
        
        # Configuration du rendu
        self.node_radius = 35
        self.horizontal_spacing = 100
        self.vertical_spacing = 150
        
        # Couleurs
        self.color_normal = "#E8F4F8"
        self.color_done = "#90EE90"
        self.color_selected = "#FFD700"
        self.color_line = "#333333"
        
        # Cache pour les positions et largeurs
        self.node_positions = {}
        self.subtree_widths = {}
        
        self.window = tk.Tk()
        self.window.title("Gestionnaire d'Objectifs")
        self.window.geometry(f"{window_width}x{window_height}")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Configure l'interface utilisateur"""
        # Frame principal avec deux colonnes
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Colonne gauche: Graph viewer
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Canvas pour le graph
        canvas_label = ttk.Label(left_frame, text="Visualisation", font=("Arial", 10, "bold"))
        canvas_label.pack()
        
        self.canvas = Canvas(
            left_frame,
            width=self.window_width - 350,
            height=800,
            bg="white",
            relief=tk.SUNKEN,
            bd=2
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        
        # Colonne droite: Panneau de contrôle
        right_frame = ttk.Frame(main_frame, width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5)
        right_frame.pack_propagate(False)
        
        # Section infos du nœud sélectionné
        info_label = ttk.Label(right_frame, text="Détails du nœud", font=("Arial", 10, "bold"))
        info_label.pack(pady=5)
        
        self.info_text = Text(right_frame, height=6, width=35, font=("Courier", 9))
        self.info_text.pack(fill=tk.BOTH, expand=False, pady=5)
        self.info_text.config(state=tk.DISABLED)
        
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # Section actions
        actions_label = ttk.Label(right_frame, text="Actions", font=("Arial", 10, "bold"))
        actions_label.pack(pady=5)
        
        # Bouton créer enfant
        ttk.Button(
            right_frame,
            text="Ajouter enfant",
            command=self._add_child
        ).pack(fill=tk.X, pady=3)
        
        # Bouton éditer
        ttk.Button(
            right_frame,
            text="Éditer objectif",
            command=self._edit_objective
        ).pack(fill=tk.X, pady=3)
        
        # Bouton marquer comme fait
        ttk.Button(
            right_frame,
            text="Marquer comme complété",
            command=self._toggle_done
        ).pack(fill=tk.X, pady=3)
        
        # Bouton supprimer
        ttk.Button(
            right_frame,
            text="Supprimer nœud",
            command=self._delete_node
        ).pack(fill=tk.X, pady=3)
        
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # Section fichiers
        ttk.Label(right_frame, text="Fichiers", font=("Arial", 10, "bold")).pack(pady=5)
        
        ttk.Button(
            right_frame,
            text="Nouvel arbre",
            command=self._new_tree
        ).pack(fill=tk.X, pady=3)
        
        ttk.Button(
            right_frame,
            text="Exporter l'arbre",
            command=self._export_tree
        ).pack(fill=tk.X, pady=3)
        
        ttk.Button(
            right_frame,
            text="Importer un arbre",
            command=self._import_tree
        ).pack(fill=tk.X, pady=3)
        
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # Section refresh
        ttk.Button(
            right_frame,
            text="Rafraîchir",
            command=self._refresh_view
        ).pack(fill=tk.X, pady=3)
        
        # Afficher l'arbre initialement
        self._refresh_view()
    
    def _refresh_view(self):
        """Recalcule les positions et redessine l'arbre"""
        self.node_positions = {}
        self.subtree_widths = {}
        
        # Calculer les largeurs de sous-arbres
        self._calculate_subtree_widths(self.root_node)
        
        # Positionner les nœuds
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 1:
            canvas_width = self.window_width - 350
        
        self._calculate_positions(self.root_node, canvas_width // 2, 30)
        
        # Redessiner
        self._draw_tree()
        self._update_info_panel()
    
    def _calculate_subtree_widths(self, node: Node) -> float:
        """Calcule la largeur nécessaire pour un sous-arbre"""
        if not node.children:
            width = self.horizontal_spacing
        else:
            children_width = sum(self._calculate_subtree_widths(child) for child in node.children)
            width = max(children_width, self.horizontal_spacing)
        
        self.subtree_widths[id(node)] = width
        return width
    
    def _calculate_positions(self, node: Node, x: float, y: float):
        """Positionne les nœuds"""
        self.node_positions[id(node)] = (x, y)
        
        if not node.children:
            return
        
        total_children_width = sum(self.subtree_widths[id(child)] for child in node.children)
        start_x = x - total_children_width / 2
        
        current_x = start_x
        for child in node.children:
            child_width = self.subtree_widths[id(child)]
            child_x = current_x + child_width / 2
            child_y = y + self.vertical_spacing
            self._calculate_positions(child, child_x, child_y)
            current_x += child_width
    
    def _draw_tree(self):
        """Dessine l'arbre complet"""
        self.canvas.delete("all")
        self._draw_connections(self.root_node)
        self._draw_nodes(self.root_node)
    
    def _draw_connections(self, node: Node):
        """Dessine les lignes de connexion"""
        if not node.children:
            return
        
        parent_x, parent_y = self.node_positions[id(node)]
        
        for child in node.children:
            child_x, child_y = self.node_positions[id(child)]
            self.canvas.create_line(
                parent_x, parent_y,
                child_x, child_y,
                fill=self.color_line,
                width=2
            )
            self._draw_connections(child)
    
    def _draw_nodes(self, node: Node):
        """Dessine tous les nœuds"""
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
            tags=("node", str(id(node)))
        )
        
        # Dessiner le texte
        text_id = self.canvas.create_text(
            x, y,
            text=self._truncate_text(node.objective.name, 12),
            font=("Arial", 9, "bold"),
            fill="black",
            tags=("node_text", str(id(node)))
        )
        
        # Récursivement dessiner les enfants
        for child in node.children:
            self._draw_nodes(child)
    
    def _truncate_text(self, text: str, max_len: int) -> str:
        """Tronque le texte"""
        if len(text) > max_len:
            return text[:max_len-2] + ".."
        return text
    
    def _on_node_click(self, node: Node):
        """Gère le clic sur un nœud"""
        self.selected_node = node
        self._draw_tree()
        self._update_info_panel()
    
    def _on_canvas_click(self, event):
        """Gère le clic sur le canvas"""
        # Chercher si on a cliqué sur un nœud
        items = self.canvas.find_overlapping(
            event.x - 2, event.y - 2,
            event.x + 2, event.y + 2
        )
        
        # Chercher un tag "node" parmi les items cliqués
        for item in items:
            tags = self.canvas.gettags(item)
            if "node" in tags:
                # Trouver le nœud correspondant
                node_id = tags[1]  # Le deuxième tag est l'ID du nœud
                node = self._find_node_by_id(self.root_node, int(node_id))
                if node:
                    self._on_node_click(node)
                return
        
        # Clic vide
        self.selected_node = None
        self._draw_tree()
        self._update_info_panel()
    
    def _find_node_by_id(self, node: Node, target_id: int) -> Node:
        """Trouve un nœud par son ID"""
        if id(node) == target_id:
            return node
        
        for child in node.children:
            result = self._find_node_by_id(child, target_id)
            if result:
                return result
        
        return None
    
    def _update_info_panel(self):
        """Met à jour le panneau d'infos"""
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        
        if self.selected_node:
            info = f"Objectif: {self.selected_node.objective.name}\n"
            info += f"\nStatut: {'✓ Complété' if self.selected_node.objective.done else '✗ En cours'}\n"
            info += f"Enfants: {len(self.selected_node.children)}\n"
            if self.selected_node.children:
                info += "\nEnfants directs:\n"
                for child in self.selected_node.children:
                    info += f"  • {child.objective.name}\n"
        else:
            info = "Sélectionnez un nœud pour voir ses détails"
        
        self.info_text.insert(1.0, info)
        self.info_text.config(state=tk.DISABLED)
    
    def _add_child(self):
        """Ajoute un enfant au nœud sélectionné"""
        if not self.selected_node:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un nœud")
            return
        
        dialog = tk.Toplevel(self.window)
        dialog.title("Ajouter un objectif")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        
        ttk.Label(dialog, text="Nom de l'objectif:").pack(pady=5)
        entry = ttk.Entry(dialog, width=30)
        entry.pack(pady=5)
        entry.focus()
        
        def create():
            name = entry.get().strip()
            if not name:
                messagebox.showwarning("Erreur", "Veuillez entrer un nom")
                return
            
            new_objective = Objective(name)
            new_node = Node(new_objective)
            self.selected_node.add_child(new_node)
            dialog.destroy()
            self._refresh_view()
            messagebox.showinfo("Succès", f"Objectif '{name}' ajouté")
        
        ttk.Button(dialog, text="Ajouter", command=create).pack(pady=10)
        
        # Créer au Enter
        entry.bind("<Return>", lambda e: create())
    
    def _edit_objective(self):
        """Édite le nom du nœud sélectionné"""
        if not self.selected_node:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un nœud")
            return
        
        dialog = tk.Toplevel(self.window)
        dialog.title("Éditer l'objectif")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        
        ttk.Label(dialog, text="Nouveau nom:").pack(pady=5)
        entry = ttk.Entry(dialog, width=30)
        entry.insert(0, self.selected_node.objective.name)
        entry.pack(pady=5)
        entry.select_range(0, tk.END)
        entry.focus()
        
        def update():
            name = entry.get().strip()
            if not name:
                messagebox.showwarning("Erreur", "Veuillez entrer un nom")
                return
            
            self.selected_node.objective.edit_name(name)
            dialog.destroy()
            self._refresh_view()
            messagebox.showinfo("Succès", "Objectif mis à jour")
        
        ttk.Button(dialog, text="Mettre à jour", command=update).pack(pady=10)
        entry.bind("<Return>", lambda e: update())
    
    def _toggle_done(self):
        """Marque/démarque le nœud comme complété"""
        if not self.selected_node:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un nœud")
            return
        
        if self.selected_node.objective.done:
            self.selected_node.objective.mark_undone()
            status = "non complété"
        else:
            self.selected_node.objective.mark_done()
            status = "complété"
        
        self._refresh_view()
        messagebox.showinfo("Succès", f"Objectif marqué comme {status}")
    
    def _delete_node(self):
        """Supprime le nœud sélectionné (sauf root)"""
        if not self.selected_node:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un nœud")
            return
        
        if self.selected_node == self.root_node:
            messagebox.showerror("Erreur", "Impossible de supprimer le nœud racine")
            return
        
        if messagebox.askyesno("Confirmation", f"Supprimer '{self.selected_node.objective.name}' et ses enfants ?"):
            # Trouver le parent et supprimer le nœud
            self._delete_node_recursive(self.root_node, self.selected_node)
            self.selected_node = None
            self._refresh_view()
            messagebox.showinfo("Succès", "Objectif supprimé")
    
    def _delete_node_recursive(self, parent: Node, target: Node) -> bool:
        """Supprime un nœud de manière récursive"""
        if target in parent.children:
            parent.remove_child(target)
            return True
        
        for child in parent.children:
            if self._delete_node_recursive(child, target):
                return True
        
        return False
    
    def _export_tree(self):
        """Exporte l'arbre dans un fichier JSON"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".tree.json",
            filetypes=[("Fichiers d'arbre", "*.tree.json"), ("Tous les fichiers", "*.*")],
            title="Exporter l'arbre"
        )
        
        if not filepath:
            return
        
        if export_tree(self.root_node, filepath):
            messagebox.showinfo("Succès", f"Arbre exporté dans: {filepath}")
        else:
            messagebox.showerror("Erreur", "Impossible d'exporter l'arbre")
    
    def _import_tree(self):
        """Importe un arbre depuis un fichier JSON"""
        filepath = filedialog.askopenfilename(
            filetypes=[("Fichiers d'arbre", "*.tree.json"), ("Tous les fichiers", "*.*")],
            title="Importer un arbre"
        )
        
        if not filepath:
            return
        
        new_root = import_tree(filepath)
        if new_root:
            # Remplacer l'arbre actuel
            self.root_node = new_root
            self.selected_node = None
            self._refresh_view()
            messagebox.showinfo("Succès", f"Arbre importé depuis: {filepath}")
        else:
            messagebox.showerror("Erreur", "Impossible d'importer l'arbre")
    
    def _new_tree(self):
        """Crée un nouvel arbre vierge"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Créer un nouvel arbre")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        
        ttk.Label(dialog, text="Nom de l'objectif racine:").pack(pady=5)
        entry = ttk.Entry(dialog, width=30)
        entry.insert(0, "Mon objectif principal")
        entry.pack(pady=5)
        entry.select_range(0, tk.END)
        entry.focus()
        
        def create():
            name = entry.get().strip()
            if not name:
                messagebox.showwarning("Erreur", "Veuillez entrer un nom")
                return
            
            # Créer un nouvel arbre
            new_objective = Objective(name)
            self.root_node = Node(new_objective)
            self.selected_node = None
            dialog.destroy()
            self._refresh_view()
            messagebox.showinfo("Succès", f"Nouvel arbre créé: '{name}'")
        
        ttk.Button(dialog, text="Créer", command=create).pack(pady=10)
        entry.bind("<Return>", lambda e: create())
    
    def run(self):
        """Lance l'interface"""
        self.window.mainloop()


def launch_ui(root_node: Node, width=1400, height=900):
    """Lance l'interface utilisateur"""
    ui = GraphViewerUI(root_node, width, height)
    ui.run()
