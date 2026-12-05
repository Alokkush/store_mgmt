"""
Custom Combobox with enhanced dropdown menu row height.
"""

import tkinter as tk
from tkinter import ttk

# Import focus management utility
from utils.focus_manager import ensure_all_text_widgets_enabled


class EnhancedCombobox(ttk.Combobox):
    """
    A ttk.Combobox with enhanced dropdown menu row height.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the enhanced combobox.
        
        Args:
            parent: Parent widget
            **kwargs: Additional arguments to pass to the combobox
        """
        # Add postcommand to enhance dropdown before it's shown
        kwargs['postcommand'] = self._enhance_dropdown_before_show
        
        # Create the combobox
        super().__init__(parent, **kwargs)
        
        # Try to enhance the dropdown menu row height
        try:
            # Access the internal listbox of the combobox dropdown
            # This is a workaround since direct access is not always possible
            self.bind("<Button-1>", self._on_click)
            self.bind("<<ComboboxSelected>>", self._on_select)
            
            # Also try to configure the dropdown when it's mapped
            self.bind("<Map>", self._configure_dropdown)
            
            # Bind to focus events to ensure styles are applied
            self.bind("<FocusIn>", self._on_focus_in)
            self.bind("<Enter>", self._on_enter)
        except:
            pass  # Some systems may not support this
    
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
    
    def _on_click(self, event):
        """Handle combobox click event."""
        self._enhance_dropdown()
    
    def _on_select(self, event):
        """Handle combobox selection event."""
        self._restore_dropdown()
        # Return focus to parent after selection
        self.after(10, self._return_focus_to_form)
        # Ensure the combobox is properly enabled
        self.after(15, lambda: self.configure(state='normal'))
        # Ensure all text fields in the application remain enabled
        self.after(20, self._ensure_all_text_fields_in_app)
    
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
        # Ensure the combobox itself is properly enabled
        self.after(10, lambda: self.configure(state='normal'))
    
    def _configure_dropdown(self, event):
        """Configure the dropdown menu styles."""
        self._enhance_dropdown()
    
    def _on_focus_in(self, event):
        """Handle focus in event."""
        self._enhance_dropdown()
        # Ensure the combobox is properly enabled
        self.configure(state='normal')
        # Ensure focus is properly managed
        self.after(5, lambda: self.focus_set())
        # Ensure text fields remain enabled
        self.after(10, self._ensure_text_fields_enabled)
        # Ensure all text fields in the application remain enabled
        self.after(15, self._ensure_all_text_fields_in_app)
    
    def _on_enter(self, event):
        """Handle mouse enter event."""
        self._enhance_dropdown()
    
    def _enhance_dropdown(self):
        """
        Enhance the dropdown menu of the combobox.
        """
        try:
            # Try to access the dropdown listbox and configure its styles
            # This is a workaround since direct access is not always possible
            style = ttk.Style()
            
            # Configure the dropdown listbox with increased row height
            style.configure("TCombobox.Listbox", 
                          padding=(12, 12), 
                          font=("Arial", 16),
                          background="#FFFFFF",
                          foreground="#212529",
                          selectbackground="#0d6efd",
                          selectforeground="#FFFFFF")
            style.configure("Combobox.Listbox", 
                          padding=(12, 12), 
                          font=("Arial", 16),
                          background="#FFFFFF",
                          foreground="#212529",
                          selectbackground="#0d6efd",
                          selectforeground="#FFFFFF")
            style.configure("Listbox", 
                          padding=(12, 12), 
                          font=("Arial", 16),
                          background="#FFFFFF",
                          foreground="#212529",
                          selectbackground="#0d6efd",
                          selectforeground="#FFFFFF")
            
            # Try to configure the popdown frame styles
            style.configure("ComboboxPopdownFrame.Listbox", 
                          padding=(12, 12), 
                          font=("Arial", 16))
            style.configure("ComboboxPopdownFrame", 
                          relief="solid", 
                          borderwidth=1,
                          background="#FFFFFF")
            
            # Force refresh the styles
            style.theme_use(style.theme_use())
            
            # Also configure the option database directly for this widget's parent
            if hasattr(self, 'master') and self.master:
                self.master.option_add("*TCombobox*Listbox*Font", "Arial 16")
                self.master.option_add("*TCombobox*Listbox*Background", "#FFFFFF")
                self.master.option_add("*TCombobox*Listbox*Foreground", "#212529")
                self.master.option_add("*TCombobox*Listbox*SelectBackground", "#0d6efd")
                self.master.option_add("*TCombobox*Listbox*SelectForeground", "#FFFFFF")
                
                # Try to bind mouse wheel events to the dropdown listbox
                self._bind_mousewheel_to_dropdown()
        except:
            pass

    def _bind_mousewheel_to_dropdown(self):
        """Bind mouse wheel events to the combobox dropdown."""
        try:
            # Bind to the combobox itself
            self.bind("<MouseWheel>", self._on_mousewheel)
            self.bind("<Button-4>", self._on_mousewheel_linux_up)
            self.bind("<Button-5>", self._on_mousewheel_linux_down)
        except:
            pass
    
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling."""
        # For regular ttk.Combobox, mouse wheel is handled automatically
        # But we can add custom handling if needed
        pass
    
    def _on_mousewheel_linux_up(self, event):
        """Handle mouse wheel scrolling up on Linux."""
        pass
    
    def _on_mousewheel_linux_down(self, event):
        """Handle mouse wheel scrolling down on Linux."""
        pass
    
    def _enhance_dropdown_before_show(self):
        """
        Enhance the dropdown menu right before it's shown.
        This is called by the postcommand.
        """
        self._enhance_dropdown()
        
        # Apply direct fix for dropdown height
        # Note: dropdown_fix module has been removed, so this is commented out
        # try:
        #     from dropdown_fix import fix_combobox_dropdown_height
        #     fix_combobox_dropdown_height(self)
        # except:
        #     pass
    
    def _restore_dropdown(self):
        """
        Restore the dropdown menu of the combobox.
        """
        try:
            # Restore any changes made to the dropdown
            pass
            # Ensure text fields remain enabled
            self.after(5, self._ensure_text_fields_enabled)
            # Ensure all text fields in the application remain enabled
            self.after(10, self._ensure_all_text_fields_in_app)
        except:
            pass
    
    def set_values(self, values):
        """
        Set the values for the combobox.
        
        Args:
            values: List of values to set
        """
        self['values'] = values or []
    
    def __setitem__(self, key, value):
        """
        Support dictionary-style setting of attributes.
        
        Args:
            key: Attribute key
            value: Attribute value
        """
        if key == 'values':
            self.set_values(value)
        else:
            # For other attributes, use the parent implementation
            super().__setitem__(key, value)


def create_custom_combobox(parent, **kwargs):
    """
    Create a custom combobox with enhanced dropdown menu row height.
    
    Args:
        parent: Parent widget
        **kwargs: Additional arguments to pass to the combobox
        
    Returns:
        EnhancedCombobox: The created combobox
    """
    # Ensure the combobox uses a larger font for the entry field
    if 'font' not in kwargs:
        kwargs['font'] = ("Arial", 16)
    
    return EnhancedCombobox(parent, **kwargs)