import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttkb

class ClearableEntry(ttk.Frame):
    """Widget d'entrée avec bouton d'effacement (X)."""
    def __init__(self, master, placeholder="", width=30, **kwargs):
        super().__init__(master)
        self.placeholder = placeholder
        
        self.container = ttk.Frame(self, style="Secondary.TFrame")
        self.container.pack(fill="x", expand=True)
        
        self.entry = ttk.Entry(self.container, width=width, **kwargs)
        self.entry.pack(side="left", fill="x", expand=True, padx=(2, 0))
        
        self.clear_btn = ttk.Label(self.container, text="✖", cursor="hand2", font=("Helvetica", 9))
        self.clear_btn.pack(side="right", padx=5)
        self.clear_btn.bind("<Button-1>", lambda e: self.clear())
        
        if placeholder:
            self.entry.insert(0, placeholder)
            self.entry.bind("<FocusIn>", self._on_focus_in)
            self.entry.bind("<FocusOut>", self._on_focus_out)

    def clear(self):
        self.entry.delete(0, tk.END)
        self.entry.focus_set()

    def get(self): return self.entry.get()
    def insert(self, index, string): self.entry.insert(index, string)
    def delete(self, first, last=None): self.entry.delete(first, last)
    def bind(self, sequence=None, func=None, add=None): return self.entry.bind(sequence, func, add)

    def _on_focus_in(self, e):
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, tk.END)

    def _on_focus_out(self, e):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)

class ClearableSearchEntry(ClearableEntry):
    """Widget de recherche avec Loupe (Gauche) et bouton d'effacement (Droite)."""
    def __init__(self, master, search_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        
        # Ajout de la loupe à gauche
        self.search_icon = ttk.Label(self.container, text="🔍", font=("Helvetica", 10))
        self.search_icon.pack(side="left", before=self.entry, padx=(5, 2))
        
        if search_callback:
            self.entry.bind("<KeyRelease>", lambda e: search_callback(self.get()))

class ValidatedClearableEntry(ClearableEntry):
    """Widget d'entrée avec bouton d'effacement et indicateur de validation (Check)."""
    def __init__(self, master, validation_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.validation_callback = validation_callback
        
        self.status_icon = ttk.Label(self.container, text="", font=("Helvetica", 10))
        self.status_icon.pack(side="right", padx=(2, 5))
        
        self.entry.bind("<KeyRelease>", self._validate)

    def _validate(self, event=None):
        if not self.validation_callback: return
        
        value = self.get()
        if not value or value == self.placeholder:
            self.status_icon.config(text="", foreground="")
            return
            
        is_valid, _ = self.validation_callback(value)
        if is_valid:
            self.status_icon.config(text="✓", foreground="green")
        else:
            self.status_icon.config(text="!", foreground="red")