"""
Helper module to create comboboxes with better dropdown menu row height.
"""

import tkinter as tk
from tkinter import ttk

# Import focus management utility
from utils.focus_manager import ensure_all_text_widgets_enabled


def create_enhanced_combobox(parent, **kwargs):
    """
    Create a combobox with enhanced dropdown menu row height.
    
    Args:
        parent: Parent widget
        **kwargs: Additional arguments to pass to the combobox
        
    Returns:
        ttk.Combobox: The created combobox
    """
    # Ensure the combobox uses a larger font for the entry field
    if 'font' not in kwargs:
        kwargs['font'] = ("Arial", 16)
    
    # Create the combobox first so we can reference it in the postcommand
    combo = ttk.Combobox(parent, **kwargs)
    
    # Add postcommand to enhance dropdown before it's shown
    combo['postcommand'] = lambda: _enhance_dropdown_before_show(combo)
    
    # Try to enhance the dropdown menu row height
    try:
        # Access the internal listbox of the combobox dropdown
        # This is a workaround since direct access is not always possible
        combo.bind("<Button-1>", lambda e: _enhance_dropdown(combo))
        combo.bind("<<ComboboxSelected>>", lambda e: _restore_dropdown(combo))
        
        # Also try to configure the dropdown when it's mapped
        combo.bind("<Map>", lambda e: _configure_dropdown_styles(combo))
        
        # Bind to focus events to ensure styles are applied
        combo.bind("<FocusIn>", lambda e: _on_focus_in(combo))
        combo.bind("<Enter>", lambda e: _enhance_dropdown(combo))
    except:
        pass  # Some systems may not support this
    
    return combo


def _on_focus_in(combobox):
    """Handle focus in event for enhanced combobox."""
    try:
        _enhance_dropdown(combobox)
        # Ensure the combobox is properly enabled
        combobox.configure(state='normal')
        # Ensure focus is properly managed
        combobox.after(5, lambda: combobox.focus_set())
    except:
        pass


def _enhance_dropdown(combobox):
    """
    Enhance the dropdown menu of a combobox.
    
    Args:
        combobox: The combobox to enhance
    """
    try:
        # Try to access the dropdown listbox and configure its styles
        # This is a workaround since direct access is not always possible
        style = ttk.Style()
        
        # Configure the dropdown listbox with increased row height
        style.configure("TCombobox.Listbox", padding=(12, 12), font=("Arial", 16))
        style.configure("Combobox.Listbox", padding=(12, 12), font=("Arial", 16))
        style.configure("Listbox", padding=(12, 12), font=("Arial", 16))
        
        # Try to configure the popdown frame styles
        style.configure("ComboboxPopdownFrame.Listbox", padding=(12, 12), font=("Arial", 16))
        style.configure("ComboboxPopdownFrame", relief="solid", borderwidth=1)
        
        # Force refresh the styles
        style.theme_use(style.theme_use())
        
        # Try to directly access the dropdown listbox
        # This is a more direct approach
        combobox.tk.call("ttk::combobox::PopdownWindow", combobox)
        
        # Also configure the option database directly for this widget's parent
        if hasattr(combobox, 'master') and combobox.master:
            combobox.master.option_add("*TCombobox*Listbox*Font", "Arial 16")
            combobox.master.option_add("*TCombobox*Listbox*Background", "#FFFFFF")
            combobox.master.option_add("*TCombobox*Listbox*Foreground", "#212529")
            combobox.master.option_add("*TCombobox*Listbox*SelectBackground", "#0d6efd")
            combobox.master.option_add("*TCombobox*Listbox*SelectForeground", "#FFFFFF")
    except:
        pass


def _restore_dropdown(combobox):
    """
    Restore the dropdown menu of a combobox.
    
    Args:
        combobox: The combobox to restore
    """
    try:
        # Restore any changes made to the dropdown
        pass
    except:
        pass
    # Ensure text fields remain enabled after dropdown interaction
    try:
        _ensure_text_fields_enabled(combobox)
    except:
        pass


def _configure_dropdown_styles(combobox):
    """
    Configure the dropdown menu styles for a combobox.
    
    Args:
        combobox: The combobox to configure
    """
    try:
        # Try to access the dropdown listbox and configure its styles
        # This is a workaround since direct access is not always possible
        style = ttk.Style()
        
        # Configure the dropdown listbox with increased row height
        style.configure("TCombobox.Listbox", padding=(12, 12), font=("Arial", 16))
        style.configure("Combobox.Listbox", padding=(12, 12), font=("Arial", 16))
        style.configure("Listbox", padding=(12, 12), font=("Arial", 16))
        
        # Try to configure the popdown frame styles
        style.configure("ComboboxPopdownFrame.Listbox", padding=(12, 12), font=("Arial", 16))
        style.configure("ComboboxPopdownFrame", relief="solid", borderwidth=1)
        
        # Try to directly configure the dropdown
        combobox.tk.call("ttk::combobox::ConfigureListbox", combobox)
        
        # Also configure the option database directly for this widget's parent
        if hasattr(combobox, 'master') and combobox.master:
            combobox.master.option_add("*TCombobox*Listbox*Font", "Arial 16")
            combobox.master.option_add("*TCombobox*Listbox*Background", "#FFFFFF")
            combobox.master.option_add("*TCombobox*Listbox*Foreground", "#212529")
            combobox.master.option_add("*TCombobox*Listbox*SelectBackground", "#0d6efd")
            combobox.master.option_add("*TCombobox*Listbox*SelectForeground", "#FFFFFF")
    except:
        pass


def enhance_all_comboboxes(root):
    """
    Enhance all comboboxes in the application to have better dropdown menu row height.
    This function should be called once at application startup.
    
    Args:
        root: The root Tkinter window
    """
    try:
        # Configure global styles for combobox dropdowns
        style = ttk.Style()
        
        # Configure the dropdown listbox with increased row height and font size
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
        
        # Configure the popdown frame styles
        style.configure("ComboboxPopdownFrame.Listbox", 
                       padding=(12, 12), 
                       font=("Arial", 16))
        style.configure("ComboboxPopdownFrame", 
                       relief="solid", 
                       borderwidth=1,
                       background="#FFFFFF")
        
        # Force refresh the styles
        style.theme_use(style.theme_use())
        
        # Also configure the option database directly (more reliable approach)
        root.option_add("*TCombobox*Listbox*Font", "Arial 16")
        root.option_add("*TCombobox*Listbox*Background", "#FFFFFF")
        root.option_add("*TCombobox*Listbox*Foreground", "#212529")
        root.option_add("*TCombobox*Listbox*SelectBackground", "#0d6efd")
        root.option_add("*TCombobox*Listbox*SelectForeground", "#FFFFFF")
        
        # Configure the height of the dropdown (number of visible rows)
        root.option_add("*TCombobox*Listbox.height", 10)
    except Exception as e:
        print(f"Error enhancing comboboxes: {e}")
        pass


def enhance_combobox_class():
    """
    Enhance the ttk.Combobox class to have better dropdown menu row height.
    This function should be called once at application startup.
    """
    # Note: Monkey patching tkinter widgets can be problematic and is not recommended
    # We'll use a different approach instead
    pass


def _on_combobox_click(combobox):
    """
    Handle combobox click event to enhance dropdown.
    
    Args:
        combobox: The clicked combobox
    """
    try:
        # This is where we would implement the dropdown enhancement
        # Since direct access to the dropdown listbox is limited,
        # we'll focus on styling approaches
        pass
    except:
        pass


def _enhance_dropdown_before_show(combo):
    """
    Enhance the dropdown menu right before it's shown.
    This is called by the postcommand.
    """
    try:
        # Enhance the specific combobox
        _enhance_dropdown(combo)
        
        # Apply direct fix for dropdown height (removed problematic import)
        # The dropdown_fix module is not available, so we'll skip this
        pass
    except:
        pass


def _enhance_all_dropdowns(parent):
    """
    Enhance all dropdowns in the parent widget.
    """
    try:
        # Configure global styles for combobox dropdowns
        style = ttk.Style()
        
        # Configure the dropdown listbox with increased row height and font size
        style.configure("TCombobox.Listbox", 
                       padding=(12, 12), 
                       font=("Arial", 16))
        style.configure("Combobox.Listbox", 
                       padding=(12, 12), 
                       font=("Arial", 16))
        style.configure("Listbox", 
                       padding=(12, 12), 
                       font=("Arial", 16))
        
        # Configure the popdown frame styles
        style.configure("ComboboxPopdownFrame.Listbox", 
                       padding=(12, 12), 
                       font=("Arial", 16))
        style.configure("ComboboxPopdownFrame", 
                       relief="solid", 
                       borderwidth=1)
        
        # Also configure the option database directly for this parent
        if parent:
            parent.option_add("*TCombobox*Listbox*Font", "Arial 16")
            parent.option_add("*TCombobox*Listbox*Background", "#FFFFFF")
            parent.option_add("*TCombobox*Listbox*Foreground", "#212529")
            parent.option_add("*TCombobox*Listbox*SelectBackground", "#0d6efd")
            parent.option_add("*TCombobox*Listbox*SelectForeground", "#FFFFFF")
    except:
        pass


def _ensure_text_fields_enabled(combobox):
    """Ensure that text fields in the parent form remain enabled after combobox interaction."""
    try:
        # Use the global focus manager to ensure all text widgets are enabled
        if hasattr(combobox, 'winfo_toplevel'):
            root = combobox.winfo_toplevel()
            ensure_all_text_widgets_enabled(root)
    except Exception:
        pass  # Silently fail to avoid disrupting user experience