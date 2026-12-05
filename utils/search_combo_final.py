"""
Final implementation of searchable combobox using a custom approach.
"""

import tkinter as tk
from tkinter import ttk

# Import focus management utility
from utils.focus_manager import ensure_all_text_widgets_enabled

class SearchableCombobox(ttk.Frame):
    """
    A custom searchable combobox widget.
    This is a frame containing an entry and a button that opens a searchable dropdown.
    """
    
    def __init__(self, parent, values=None, **kwargs):
        """
        Initialize the searchable combobox.
        
        Args:
            parent: Parent widget
            values: List of values for the combobox
            **kwargs: Additional arguments
        """
        super().__init__(parent)
        
        # Store values
        self.values = values or []
        self.selected_value = tk.StringVar()
        
        # Create entry
        self.entry = ttk.Entry(self, textvariable=self.selected_value, 
                              font=("Arial", 16), width=kwargs.get('width', 20))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Create dropdown button
        self.button = ttk.Button(self, text="▼", width=3, 
                                command=self._toggle_dropdown)
        self.button.pack(side=tk.RIGHT)
        
        # Create dropdown window (hidden initially)
        self.dropdown = None
        self.listbox = None
        self.search_var = None
        self.root_click_binding = None
        self.focus_check_id = None
        
        # Bind entry events
        self.entry.bind('<KeyRelease>', self._on_key_release)
        self.entry.bind('<FocusIn>', self._on_entry_focus_in)
        self.entry.bind('<Button-1>', self._on_entry_click)
        self.entry.bind('<Down>', self._on_down_key)
        self.entry.bind('<Up>', self._on_up_key)
    
    def _ensure_text_fields_enabled(self):
        """Ensure that text fields in the parent form remain enabled after combobox interaction."""
        try:
            # Use the global focus manager to ensure all text widgets are enabled
            if hasattr(self, 'winfo_toplevel'):
                root = self.winfo_toplevel()
                ensure_all_text_widgets_enabled(root)
        except Exception:
            pass  # Silently fail to avoid disrupting user experience
    
    def _ensure_all_text_fields_in_app(self):
        """Ensure all text fields in the entire application remain enabled and focusable."""
        try:
            # Use the global focus manager to ensure all text widgets are enabled
            if hasattr(self, 'winfo_toplevel'):
                root = self.winfo_toplevel()
                ensure_all_text_widgets_enabled(root)
                # Also try to restore focus to the main application
                root.focus_set()
        except Exception:
            pass  # Silently fail to avoid disrupting user experience
    
    def _toggle_dropdown(self):
        """Toggle the dropdown visibility."""
        if self.dropdown:
            self._close_dropdown()
        else:
            self._show_dropdown()
    
    def _show_dropdown(self):
        """Show the searchable dropdown."""
        # Close any existing dropdown
        self._close_dropdown()
        
        # Create dropdown window
        self.dropdown = tk.Toplevel(self)
        self.dropdown.overrideredirect(True)
        self.dropdown.configure(bg='white')
        # Prevent dropdown from grabbing focus
        self.dropdown.transient(self.winfo_toplevel())
        self.dropdown.grab_release()
        
        # Position dropdown below the entry
        x = self.entry.winfo_rootx()
        y = self.entry.winfo_rooty() + self.entry.winfo_height()
        self.dropdown.geometry(f"400x200+{x}+{y}")
        
        # Make sure dropdown stays on top but doesn't grab focus
        self.dropdown.lift()
        
        # Create search entry
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(self.dropdown, textvariable=self.search_var, 
                                font=("Arial", 16))
        search_entry.pack(fill=tk.X, padx=2, pady=2)
        
        # Create listbox with scrollbar
        listbox_frame = ttk.Frame(self.dropdown)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(listbox_frame, font=("Arial", 16), 
                                 yscrollcommand=scrollbar.set, selectmode=tk.SINGLE)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        # Bind mouse wheel events to the listbox for scrolling
        self.listbox.bind("<MouseWheel>", self._on_mousewheel)
        self.listbox.bind("<Button-4>", self._on_mousewheel_linux_up)
        self.listbox.bind("<Button-5>", self._on_mousewheel_linux_down)
        
        # Populate listbox
        self._populate_listbox(self.values)
        
        # Bind events
        self.search_var.trace('w', self._filter_listbox)
        self.listbox.bind('<Double-Button-1>', self._select_item)
        self.listbox.bind('<Return>', self._select_item)
        self.listbox.bind('<Button-1>', self._on_listbox_click)
        search_entry.bind('<Return>', self._select_item)
        search_entry.bind('<Escape>', lambda e: self._close_dropdown())
        search_entry.bind('<Down>', self._on_search_down_key)
        search_entry.bind('<Up>', self._on_search_up_key)
        
        # Focus the search entry
        search_entry.focus_set()
        
        # Close dropdown when clicking outside
        self.dropdown.bind('<FocusOut>', self._on_dropdown_focus_out)
        
        # Bind to root window to detect clicks outside
        self._bind_root_events()
    
    def _bind_root_events(self):
        """Bind events to root window to detect clicks outside dropdown."""
        if self.dropdown:
            root = self.dropdown.winfo_toplevel()
            self.root_click_binding = root.bind('<Button-1>', self._on_root_click, add="+")
    
    def _unbind_root_events(self):
        """Unbind events from root window."""
        try:
            if self.dropdown and self.root_click_binding:
                root = self.dropdown.winfo_toplevel()
                root.unbind('<Button-1>', self.root_click_binding)
                self.root_click_binding = None
        except:
            self.root_click_binding = None
    
    def _on_root_click(self, event):
        """Handle clicks on root window to close dropdown."""
        # Check if click is outside dropdown
        if self.dropdown and self.dropdown.winfo_exists():
            try:
                x, y = event.x_root, event.y_root
                dropdown_x = self.dropdown.winfo_rootx()
                dropdown_y = self.dropdown.winfo_rooty()
                dropdown_width = self.dropdown.winfo_width()
                dropdown_height = self.dropdown.winfo_height()
                
                # If click is outside dropdown, close it
                if not (dropdown_x <= x <= dropdown_x + dropdown_width and 
                        dropdown_y <= y <= dropdown_y + dropdown_height):
                    self._close_dropdown()
            except:
                self._close_dropdown()
    
    def _populate_listbox(self, values):
        """Populate the listbox with values."""
        if self.listbox:
            self.listbox.delete(0, tk.END)
            for value in values:
                self.listbox.insert(tk.END, value)
    
    def _filter_listbox(self, *args):
        """Filter listbox based on search text."""
        if self.search_var:
            search_text = self.search_var.get().lower()
            
            # Filter values
            if not search_text:
                filtered_values = self.values
            else:
                filtered_values = [value for value in self.values 
                                 if search_text in value.lower()]
            
            # Update listbox
            self._populate_listbox(filtered_values)
            
            # Select first item if available
            if filtered_values and self.listbox:
                self.listbox.selection_set(0)
                self.listbox.activate(0)
    
    def _select_item(self, event=None):
        """Select an item from the listbox."""
        if self.listbox:
            selection = self.listbox.curselection()
            if selection:
                selected_value = self.listbox.get(selection[0])
                self.selected_value.set(selected_value)
                # Focus the entry first to prevent focus issues
                self.entry.focus_set()
                # Ensure the entry is properly enabled
                self.entry.configure(state='normal')
                # Use after_idle to ensure focus is properly set before closing dropdown
                self.after_idle(self._close_dropdown)
                # Ensure all text fields in the application remain enabled
                self.after(5, self._ensure_text_fields_enabled)
                # Additional focus restoration to main application
                self.after(10, self._return_focus_to_form)
    
    def _force_focus_restoration(self):
        """Force focus restoration to the main application."""
        try:
            if hasattr(self, 'winfo_toplevel'):
                root = self.winfo_toplevel()
                # Try multiple approaches to restore focus
                root.focus_set()
                # Also try to ensure the root window is active
                root.lift()
                root.attributes('-topmost', True)
                root.after(10, lambda: root.attributes('-topmost', False))
        except:
            pass
    
    def _return_focus_to_form(self):
        """Return focus to the parent form after selection."""
        try:
            # Try to find the top-level form and set focus to it
            widget = self
            while widget.master:
                widget = widget.master
                # Check if this is a top-level window
                if hasattr(widget, 'focus_set') and hasattr(widget, 'winfo_toplevel'):
                    widget.focus_set()
                    break
        except:
            # Fallback: try to set focus to immediate parent
            try:
                if self.master:
                    self.master.focus_set()
            except:
                pass
        # Ensure the combobox entry is properly enabled
        self.after(10, lambda: self.entry.configure(state='normal'))
    
    def _on_listbox_click(self, event):
        """Handle listbox click event."""
        self._select_item(event)
    
    def _close_dropdown(self, event=None):
        """Close the dropdown."""
        # Cancel any pending focus check
        if self.focus_check_id:
            self.after_cancel(self.focus_check_id)
            self.focus_check_id = None
            
        if self.dropdown:
            self._unbind_root_events()
            self.dropdown.destroy()
            self.dropdown = None
            self.listbox = None
            self.search_var = None
            
        # Ensure all text fields in the application remain enabled after closing dropdown
        self.after(5, self._ensure_all_text_fields_in_app)
    
    def _on_dropdown_focus_out(self, event=None):
        """Handle dropdown focus out event."""
        # Cancel any previous focus check
        if self.focus_check_id:
            self.after_cancel(self.focus_check_id)
        # Use after to avoid closing dropdown immediately
        self.focus_check_id = self.after(100, self._check_dropdown_focus)
        # Ensure all text fields in the application remain enabled
        self.after(5, self._ensure_all_text_fields_in_app)
    
    def _check_dropdown_focus(self):
        """Check if dropdown should be closed."""
        # Clear the focus check ID
        self.focus_check_id = None
        
        if self.dropdown and self.dropdown.winfo_exists():
            try:
                focused_widget = self.dropdown.focus_get()
                # Only close if focused widget is not part of our dropdown components
                if focused_widget not in [self.dropdown, self.listbox]:
                    self._close_dropdown()
            except:
                self._close_dropdown()
    
    def _on_key_release(self, event):
        """Handle key release in entry."""
        # If user types in entry, show dropdown
        if not self.dropdown:
            self._show_dropdown()
            if self.search_var and self.selected_value:
                self.search_var.set(self.selected_value.get())
    
    def _on_entry_focus_in(self, event):
        """Handle entry focus in event."""
        # Show dropdown when entry gets focus
        if not self.dropdown:
            self._show_dropdown()
        # Ensure the entry is properly enabled
        self.entry.configure(state='normal')
        # Ensure focus is properly managed
        self.after(5, lambda: self.entry.focus_set())
        # Additional focus management
        self.after(10, self._ensure_text_fields_enabled)
        # Ensure all text fields in the application remain enabled
        self.after(15, self._ensure_all_text_fields_in_app)
    
    def _on_entry_click(self, event):
        """Handle entry click event."""
        if not self.dropdown:
            self._show_dropdown()
        # Ensure the entry is properly enabled
        self.entry.configure(state='normal')
        # Ensure all text fields in the application remain enabled
        self.after(5, self._ensure_all_text_fields_in_app)
    
    def _on_down_key(self, event):
        """Handle down arrow key in entry."""
        if not self.dropdown:
            self._show_dropdown()
        else:
            # Move focus to search entry or listbox
            if self.dropdown.winfo_children():
                search_entry = self.dropdown.winfo_children()[0]
                search_entry.focus_set()
        return "break"
    
    def _on_up_key(self, event):
        """Handle up arrow key in entry."""
        if not self.dropdown:
            self._show_dropdown()
        return "break"
    
    def _on_search_down_key(self, event):
        """Handle down arrow key in search entry."""
        if self.listbox and self.listbox.size() > 0:
            # Move selection down in listbox
            current_selection = self.listbox.curselection()
            if current_selection:
                next_index = min(current_selection[0] + 1, self.listbox.size() - 1)
            else:
                next_index = 0
            self.listbox.selection_clear(0, tk.END)
            if self.listbox:
                self.listbox.selection_set(next_index)
            self.listbox.activate(next_index)
            self.listbox.see(next_index)
        return "break"
    
    def _on_search_up_key(self, event):
        """Handle up arrow key in search entry."""
        if self.listbox and self.listbox.size() > 0:
            # Move selection up in listbox
            current_selection = self.listbox.curselection()
            if current_selection:
                prev_index = max(current_selection[0] - 1, 0)
            else:
                prev_index = self.listbox.size() - 1
            self.listbox.selection_clear(0, tk.END)
            if self.listbox:
                self.listbox.selection_set(prev_index)
            self.listbox.activate(prev_index)
            self.listbox.see(prev_index)
        return "break"
    
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling in the listbox."""
        if self.listbox:
            # Windows/Mac use event.delta
            self.listbox.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _on_mousewheel_linux_up(self, event):
        """Handle mouse wheel scrolling up on Linux."""
        if self.listbox:
            self.listbox.yview_scroll(-1, "units")
    
    def _on_mousewheel_linux_down(self, event):
        """Handle mouse wheel scrolling down on Linux."""
        if self.listbox:
            self.listbox.yview_scroll(1, "units")
    
    def get(self):
        """Get the selected value."""
        return self.selected_value.get()
    
    def set(self, value):
        """Set the selected value."""
        self.selected_value.set(value)
    
    def __setitem__(self, key, value):
        """Support dictionary-style setting of attributes."""
        if key == 'values':
            self.values = value
            if self.listbox:
                self._populate_listbox(self.values)
        else:
            # For other attributes, we would need to handle them appropriately
            pass
    
    def set_values(self, values):
        """Set the values for the combobox."""
        self.values = values or []
        if self.listbox:
            self._populate_listbox(self.values)

def create_searchable_combobox(parent, **kwargs):
    """
    Create a searchable combobox.
    
    Args:
        parent: Parent widget
        **kwargs: Additional arguments (values, width, etc.)
        
    Returns:
        SearchableCombobox: The created combobox
    """
    return SearchableCombobox(parent, **kwargs)