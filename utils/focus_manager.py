"""
Focus management utility for ensuring text fields remain responsive after combobox interactions.
"""

import tkinter as tk
from tkinter import ttk

def ensure_all_text_widgets_enabled(root):
    """
    Traverse the entire widget hierarchy and ensure all text entry widgets are enabled and focusable.
    
    Args:
        root: The root widget to start traversal from
    """
    try:
        def traverse_widgets(widget):
            """Recursively traverse widgets and enable text entries."""
            # Enable the current widget if it's a text entry
            if isinstance(widget, (ttk.Entry, tk.Entry, tk.Text)):
                try:
                    widget.configure(state='normal')
                    # Also ensure the widget can receive focus
                    widget.configure(takefocus=True)
                    # Ensure the widget is not disabled
                    if hasattr(widget, 'cget'):
                        if widget.cget('state') == 'disabled':
                            widget.configure(state='normal')
                except:
                    pass
            
            # Recursively check children
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    traverse_widgets(child)
        
        # Start traversal from root
        traverse_widgets(root)
    except Exception:
        pass  # Silently fail to avoid disrupting user experience

def restore_focus_to_app(root):
    """
    Restore focus to the main application window.
    
    Args:
        root: The root widget
    """
    try:
        # Try to set focus to the root window
        root.focus_set()
    except:
        pass

def force_focus_restoration(root):
    """Force focus restoration to the main application."""
    try:
        # Try multiple approaches to restore focus
        root.focus_set()
        # Also try to ensure the root window is active
        root.lift()
        root.attributes('-topmost', True)
        root.after(10, lambda: root.attributes('-topmost', False))
    except:
        pass

def setup_global_focus_management(root):
    """
    Set up global focus management for the entire application.
    
    Args:
        root: The root widget
    """
    try:
        # Bind to combobox-specific events to ensure text fields remain enabled
        root.bind("<<ComboboxSelected>>", lambda e: ensure_all_text_widgets_enabled(root), add="+")
        # Also bind to focus out events from comboboxes
        root.bind("<FocusOut>", lambda e: ensure_all_text_widgets_enabled(root), add="+")
        # Bind to key events to ensure text fields remain responsive
        root.bind("<Key>", lambda e: ensure_all_text_widgets_enabled(root), add="+")
        # Bind to button clicks to ensure text fields remain responsive
        root.bind("<Button-1>", lambda e: ensure_all_text_widgets_enabled(root), add="+")
    except:
        pass