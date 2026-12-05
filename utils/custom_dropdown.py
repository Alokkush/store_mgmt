"""
Custom dropdown implementation that avoids focus issues with standard Tkinter comboboxes.
Based on the successful pattern used in the chemical inventory project.
"""

import tkinter as tk
from tkinter import ttk

# Import focus management utility
from utils.focus_manager import ensure_all_text_widgets_enabled


class CustomDropdown(tk.Frame):
    """
    A custom dropdown widget that avoids focus issues with standard Tkinter comboboxes.
    This implementation is based on the successful pattern used in the chemical inventory project.
    """
    
    def __init__(self, parent, values=None, on_select=None, **kwargs):
        """
        Initialize the custom dropdown.
        
        Args:
            parent: Parent widget
            values: List of values for the dropdown
            on_select: Callback function when an item is selected
            **kwargs: Additional arguments
        """
        super().__init__(parent)
        
        # Store values and callback
        self.values = values or []
        self.filtered_values = self.values.copy()
        self.on_select = on_select
        self.is_open = False
        
        # Create the main button that acts as the dropdown trigger
        self.selected_value = tk.StringVar(value="Select Option")
        self.dropdown_button = tk.Button(
            self, 
            textvariable=self.selected_value,
            font=("Arial", 16),
            command=self.toggle_dropdown,
            width=kwargs.get('width', 20),
            height=1
        )
        self.dropdown_button.pack(fill=tk.X, expand=True)
        
        # Create the dropdown frame (hidden by default)
        self.dropdown_frame = tk.Frame(self, relief='solid', borderwidth=1, bg='white')
        self.dropdown_frame.pack_forget()  # Hidden by default
        
        # Search entry
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(self.dropdown_frame, textvariable=self.search_var, 
                                    font=("Arial", 16))
        self.search_entry.pack(fill=tk.X, padx=2, pady=2)
        self.search_entry.bind('<KeyRelease>', self.on_search)
        # Bind escape key to close dropdown
        self.search_entry.bind('<Escape>', lambda e: self.close_dropdown())
        
        # Create scrollable frame for options using a canvas
        self.canvas = tk.Canvas(self.dropdown_frame, height=200, bg='white')
        self.scrollbar = ttk.Scrollbar(self.dropdown_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='white')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Create option buttons
        self.option_buttons = []
        self.create_option_buttons()
        
        # Bind focus out event to close dropdown when clicking outside
        self.bind("<FocusOut>", self.on_focus_out)
        
    def toggle_dropdown(self):
        """Toggle dropdown visibility."""
        if self.is_open:
            self.close_dropdown()
        else:
            self.open_dropdown()
            
    def open_dropdown(self):
        """Open the dropdown."""
        self.dropdown_frame.pack(fill="x", pady=(2, 0))
        self.is_open = True
        # Focus on search entry when dropdown opens
        self.search_entry.focus_set()
        
    def close_dropdown(self):
        """Close the dropdown."""
        self.dropdown_frame.pack_forget()
        self.is_open = False
        
    def on_focus_out(self, event):
        """Close dropdown when focus is lost."""
        # Add a small delay to allow for button clicks
        self.after(100, self.close_dropdown_if_not_hovered)
        
    def close_dropdown_if_not_hovered(self):
        """Close dropdown if mouse is not hovering over it."""
        # This is a simplified implementation
        # In a full implementation, you'd want to check if mouse is over the dropdown
        self.close_dropdown()
        
    def create_option_buttons(self):
        """Create buttons for each option."""
        # Clear existing buttons
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.option_buttons.clear()
        
        # Create buttons for filtered values
        for value in self.filtered_values:
            button = tk.Button(
                self.scrollable_frame,
                text=value,
                command=lambda v=value: self.select_option(v),
                font=("Arial", 16),
                bg="white",
                fg="black",
                activebackground="#e0e0e0",
                activeforeground="black",
                anchor="w",
                relief="flat",
                bd=0,
                highlightthickness=0
            )
            button.pack(fill="x", padx=2, pady=1)
            self.option_buttons.append(button)
            
    def on_search(self, event):
        """Filter options based on search term."""
        search_term = self.search_var.get().lower()
        if not search_term:
            self.filtered_values = self.values.copy()
        else:
            self.filtered_values = [v for v in self.values if search_term in v.lower()]
        self.create_option_buttons()
        
    def select_option(self, value):
        """Handle option selection."""
        self.selected_value.set(value)
        self.close_dropdown()
        if self.on_select:
            try:
                self.on_select(value)
            except Exception as e:
                print(f"Dropdown select error: {e}")
        # Ensure text fields remain enabled after selection
        self.after(10, self._ensure_text_fields_enabled)
                
    def set_values(self, values):
        """Update dropdown values."""
        self.values = values or []
        self.filtered_values = self.values.copy()
        self.create_option_buttons()
        
    def get(self):
        """Get selected value."""
        value = self.selected_value.get()
        return value if value != "Select Option" else ""
        
    def set(self, value):
        """Set selected value."""
        self.selected_value.set(value)
        
    def _ensure_text_fields_enabled(self):
        """Ensure that text fields in the parent form remain enabled after dropdown interaction."""
        try:
            # Use the global focus manager to ensure all text widgets are enabled
            if hasattr(self, 'winfo_toplevel'):
                root = self.winfo_toplevel()
                ensure_all_text_widgets_enabled(root)
        except Exception:
            pass  # Silently fail to avoid disrupting user experience


def create_custom_dropdown(parent, values=None, on_select=None, **kwargs):
    """
    Create a custom dropdown widget.
    
    Args:
        parent: Parent widget
        values: List of values for the dropdown
        on_select: Callback function when an item is selected
        **kwargs: Additional arguments
        
    Returns:
        CustomDropdown: The created dropdown
    """
    return CustomDropdown(parent, values=values, on_select=on_select, **kwargs)