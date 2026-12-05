import tkinter as tk
from tkinter import ttk
from typing import Dict, Tuple
from utils.color_config import STOCK_COLORS  # Import the color configuration

class AppStyles:
    """
    Centralized styling system for the application.
    Provides consistent colors, fonts, spacing, and ttk widget styles.
    """
    
    def __init__(self, theme: str = "light"):
        """
        Initialize the styling system.
        
        Args:
            theme: Color theme to use ("light" or "dark")
        """
        self.theme = theme
        
        # Define color schemes for both themes
        self._define_colors()
        
        # Define typography
        self._define_fonts()
        
        # Define spacing and sizing
        self._define_spacing()
        
        # Configure ttk styles
        self.style = ttk.Style()
        self.style.theme_use('clam')  # Use clam theme as base for better customization
        self.configure_styles()
    
    def _define_colors(self):
        """Define color palettes for light and dark themes."""
        if self.theme == "light":
            # Light theme colors
            self.primary_color = "#0d6efd"  # More vibrant blue
            self.primary_dark = "#0b5ed7"
            self.primary_light = "#6ea8fe"
            self.primary_hover = "#0b5ed7"
            
            self.secondary_color = "#F0F0F0"
            self.background_color = "#FFFFFF"
            self.surface_color = "#F8F9FA"
            self.surface_hover = "#E9ECEF"
            
            self.text_primary = "#212529"
            self.text_secondary = "#6C757D"
            self.text_disabled = "#ADB5BD"
            self.text_on_primary = "#FFFFFF"
            
            self.border_color = "#DEE2E6"
            self.border_focus = "#0d6efd"
            
            self.success_color = "#28A745"
            self.success_light = "#D4EDDA"
            self.warning_color = "#FFC107"
            self.warning_light = "#FFF3CD"
            self.error_color = "#DC3545"
            self.error_light = "#F8D7DA"
            self.info_color = "#17A2B8"
            self.info_light = "#D1ECF1"
            
            self.shadow_color = "#00000015"
        else:
            # Dark theme colors (for future implementation)
            self.primary_color = "#0d6efd"  # More vibrant blue
            self.primary_dark = "#0b5ed7"
            self.primary_light = "#6ea8fe"
            self.primary_hover = "#0b5ed7"
            
            self.secondary_color = "#2D3748"
            self.background_color = "#1A202C"
            self.surface_color = "#2D3748"
            self.surface_hover = "#374151"
            
            self.text_primary = "#F7FAFC"
            self.text_secondary = "#A0AEC0"
            self.text_disabled = "#4A5568"
            self.text_on_primary = "#1A202C"
            
            self.border_color = "#4A5568"
            self.border_focus = "#87CEEB"
            
            self.success_color = "#48BB78"
            self.success_light = "#2D5E3F"
            self.warning_color = "#ECC94B"
            self.warning_light = "#5F4E1F"
            self.error_color = "#F56565"
            self.error_light = "#632828"
            self.info_color = "#4299E1"
            self.info_light = "#2C5282"
            
            self.shadow_color = "#00000040"
    
    def _define_fonts(self):
        """Define typography scale."""
        # Font families
        self.font_family_primary = "Segoe UI" if tk.TkVersion >= 8.5 else "Arial"
        self.font_family_mono = "Consolas" if tk.TkVersion >= 8.5 else "Courier New"
        
        # Font sizes and weights (increased sizes)
        self.font_h1 = (self.font_family_primary, 22, "bold")
        self.font_h2 = (self.font_family_primary, 18, "bold")
        self.font_h3 = (self.font_family_primary, 16, "bold")
        self.font_h4 = (self.font_family_primary, 14, "bold")
        self.font_body = (self.font_family_primary, 12)
        self.font_body_bold = (self.font_family_primary, 12, "bold")
        self.font_small = (self.font_family_primary, 11)
        self.font_tiny = (self.font_family_primary, 10)
        self.font_mono = (self.font_family_mono, 12)
        self.font_mono_small = (self.font_family_mono, 11)
    
    def _define_spacing(self):
        """Define spacing and sizing constants."""
        # Padding
        self.padding_tiny = 2
        self.padding_small = 5
        self.padding_medium = 10
        self.padding_large = 15
        self.padding_xlarge = 20
        
        # Margins
        self.margin_tiny = 2
        self.margin_small = 5
        self.margin_medium = 10
        self.margin_large = 15
        self.margin_xlarge = 20
        
        # Border radius (for custom widgets)
        self.radius_small = 4
        self.radius_medium = 6
        self.radius_large = 8
        
        # Widget sizing
        self.button_height = 32
        self.input_height = 28
        self.icon_size_small = 16
        self.icon_size_medium = 24
        self.icon_size_large = 32
    
    def configure_styles(self):
        """Configure all ttk widget styles."""
        self._configure_buttons()
        self._configure_frames()
        self._configure_labels()
        self._configure_entries()
        self._configure_treeview()
        self._configure_combobox()
        self._configure_notebook()
        self._configure_progressbar()
        self._configure_scrollbar()
        self._configure_radiobutton()
    
    def _configure_buttons(self):
        """Configure button styles."""
        # Primary button
        self.style.configure(
            "Primary.TButton",
            foreground=self.text_on_primary,
            background=self.primary_color,
            font=self.font_body,
            padding=(self.padding_medium, self.padding_small),
            borderwidth=0
        )
        self.style.map(
            "Primary.TButton",
            background=[("active", self.primary_hover), ("disabled", self.border_color)],
            foreground=[("disabled", self.text_disabled)]
        )
        
        # Secondary button
        self.style.configure(
            "Secondary.TButton",
            foreground=self.text_primary,
            background=self.secondary_color,
            font=self.font_body,
            padding=(self.padding_medium, self.padding_small),
            borderwidth=1
        )
        self.style.map(
            "Secondary.TButton",
            background=[("active", self.surface_hover), ("disabled", self.surface_color)],
            foreground=[("disabled", self.text_disabled)]
        )
        
        # Success button
        self.style.configure(
            "Success.TButton",
            foreground=self.text_on_primary,
            background=self.success_color,
            font=self.font_body,
            padding=(self.padding_medium, self.padding_small),
            borderwidth=0
        )
        
        # Danger button
        self.style.configure(
            "Danger.TButton",
            foreground=self.text_on_primary,
            background=self.error_color,
            font=self.font_body,
            padding=(self.padding_medium, self.padding_small),
            borderwidth=0
        )
        self.style.map(
            "Danger.TButton",
            background=[("active", "#c82333"), ("disabled", self.border_color)],
            foreground=[("disabled", self.text_disabled)]
        )
        
        # Small button variant
        self.style.configure(
            "Small.TButton",
            font=self.font_small,
            padding=(self.padding_small, self.padding_tiny)
        )
        
        # Legacy "Accent" button (for backward compatibility)
        # Fixed text visibility issue by using black text on colored background
        self.style.configure(
            "Accent.TButton",
            foreground=self.text_primary,  # Changed from self.text_on_primary to self.text_primary for better visibility
            background=self.primary_color,
            font=self.font_body,
            padding=(self.padding_medium, self.padding_small)
        )
    
    def _configure_frames(self):
        """Configure frame styles."""
        # Card frame
        self.style.configure(
            "Card.TFrame",
            background=self.surface_color,
            relief="flat",
            borderwidth=1
        )
        
        # Bordered frame
        self.style.configure(
            "Bordered.TFrame",
            background=self.background_color,
            relief="solid",
            borderwidth=1
        )
        
        # Toolbar frame
        self.style.configure(
            "Toolbar.TFrame",
            background=self.surface_color,
            relief="flat"
        )
        
        # Default frame
        self.style.configure(
            "TFrame",
            background=self.background_color
        )
    
    def _configure_labels(self):
        """Configure label styles."""
        # Header labels
        self.style.configure(
            "H1.TLabel",
            font=self.font_h1,
            foreground=self.text_primary,
            background=self.background_color
        )
        
        self.style.configure(
            "H2.TLabel",
            font=self.font_h2,
            foreground=self.text_primary,
            background=self.background_color
        )
        
        self.style.configure(
            "H3.TLabel",
            font=self.font_h3,
            foreground=self.text_primary,
            background=self.background_color
        )
        
        # Legacy header style (backward compatibility)
        self.style.configure(
            "Header.TLabel",
            font=self.font_h2,
            foreground=self.text_primary,
            background=self.background_color
        )
        
        # Body labels
        self.style.configure(
            "TLabel",
            font=self.font_body,
            foreground=self.text_primary,
            background=self.background_color
        )
        
        self.style.configure(
            "Subheader.TLabel",
            font=self.font_h3,
            foreground=self.text_secondary,
            background=self.background_color
        )
        
        self.style.configure(
            "Secondary.TLabel",
            font=self.font_body,
            foreground=self.text_secondary,
            background=self.background_color
        )
        
        self.style.configure(
            "Small.TLabel",
            font=self.font_small,
            foreground=self.text_secondary,
            background=self.background_color
        )
        
        # Status labels
        self.style.configure(
            "Success.TLabel",
            font=self.font_body,
            foreground=self.success_color,
            background=self.background_color
        )
        
        self.style.configure(
            "Error.TLabel",
            font=self.font_body,
            foreground=self.error_color,
            background=self.background_color
        )
        
        self.style.configure(
            "Warning.TLabel",
            font=self.font_body,
            foreground=self.warning_color,
            background=self.background_color
        )
    
    def _configure_entries(self):
        """Configure entry widget styles."""
        self.style.configure(
            "TEntry",
            fieldbackground=self.background_color,
            foreground=self.text_primary,
            borderwidth=1,
            relief="solid"
        )
        
        self.style.map(
            "TEntry",
            fieldbackground=[("disabled", self.surface_color)],
            foreground=[("disabled", self.text_disabled)],
            bordercolor=[("focus", self.border_focus)]
        )
    
    def _configure_treeview(self):
        """Configure treeview widget styles."""
        # Configure main Treeview style with visible borders
        self.style.configure(
            "Treeview",
            background=self.background_color,
            fieldbackground=self.background_color,
            foreground=self.text_primary,
            font=self.font_body,
            rowheight=30,  # Increased row height for better visibility
            relief="solid",
            borderwidth=2,
            bordercolor="#000000"  # Black border for main Treeview
        )
        
        # Configure Treeview headings with visible borders
        self.style.configure(
            "Treeview.Heading",
            font=self.font_body_bold,
            background=self.primary_light,
            foreground=self.text_primary,
            relief="solid",
            borderwidth=2,
            bordercolor="#000000"  # Black border for headings
        )
        
        # Configure individual rows to simulate cell borders
        # This is a workaround since Tkinter doesn't support cell-level borders directly
        self.style.configure(
            "Treeview.Item",
            background=self.background_color,
            foreground=self.text_primary,
            relief="flat"  # Keep items flat to avoid double borders
        )
        
        # Configure alternating row colors to make grid structure more visible
        self.style.configure("Treeview.Alternate", background="#f0f0f0")
        
        # Configure tags for stock level warnings with higher priority using imported colors
        self.style.configure("Treeview.LowStock", 
                           background=STOCK_COLORS['low_stock']['background'], 
                           foreground=STOCK_COLORS['low_stock']['foreground'])  # Red for critically low stock
        self.style.configure("Treeview.MidStock", 
                           background=STOCK_COLORS['mid_stock']['background'], 
                           foreground=STOCK_COLORS['mid_stock']['foreground'])   # Yellow for low stock
        self.style.configure("Treeview.HighStock", 
                           background=STOCK_COLORS['high_stock']['background'], 
                           foreground=STOCK_COLORS['high_stock']['foreground'])   # Green for well-stocked items
        
        # Ensure the tags work even when selected
        self.style.map(
            "Treeview.LowStock",
            background=[("selected", STOCK_COLORS['low_stock']['foreground'])],
            foreground=[("selected", "#ffffff")]
        )
        self.style.map(
            "Treeview.MidStock",
            background=[("selected", STOCK_COLORS['mid_stock']['foreground'])],
            foreground=[("selected", "#ffffff")]
        )
        self.style.map(
            "Treeview.HighStock",
            background=[("selected", STOCK_COLORS['high_stock']['foreground'])],
            foreground=[("selected", "#ffffff")]
        )
        
        # Also configure the tags without the "Treeview." prefix
        self.style.configure("LowStock", 
                           background=STOCK_COLORS['low_stock']['background'], 
                           foreground=STOCK_COLORS['low_stock']['foreground'])  # Red for critically low stock
        self.style.configure("MidStock", 
                           background=STOCK_COLORS['mid_stock']['background'], 
                           foreground=STOCK_COLORS['mid_stock']['foreground'])   # Yellow for low stock
        self.style.configure("HighStock", 
                           background=STOCK_COLORS['high_stock']['background'], 
                           foreground=STOCK_COLORS['high_stock']['foreground'])   # Green for well-stocked items
        
        # Style mappings
        self.style.map(
            "Treeview",
            background=[("selected", self.primary_light)],
            foreground=[("selected", self.text_primary)]
        )
        
        self.style.map(
            "Treeview.Heading",
            background=[("active", self.primary_color)]
        )
        
        # Force refresh the styles
        self.style.theme_use('clam')
        
        # Apply styles immediately
        self.style.configure("Treeview")
        
        # Force refresh all styles
        self.style.theme_use('clam')
        
        # Ensure the tag styles are applied
        self.style.configure("LowStock")
        self.style.configure("MidStock")
        self.style.configure("HighStock")
        
        # Apply the styles immediately
        self.style.configure("Treeview.LowStock")
        self.style.configure("Treeview.MidStock")
        self.style.configure("Treeview.HighStock")
        
        # Force refresh the Treeview styles
        self.style.configure("Treeview")
        
        # Additional refresh to ensure styles are applied
        self.style.configure("Treeview")
    
    def _configure_combobox(self):
        """Configure combobox widget styles."""
        # Use a larger font size (16) for better readability in comboboxes
        combobox_font = ("Arial", 16)  # Explicitly use Arial 16 for consistency
        
        self.style.configure(
            "TCombobox",
            fieldbackground=self.background_color,
            background=self.background_color,
            foreground=self.text_primary,
            borderwidth=1,
            relief="solid",
            font=combobox_font  # Use larger font for better readability
        )
        
        # Configure the dropdown list font with increased line spacing
        # According to project specifications, use ipady=12 and 16pt font size
        self.style.configure(
            "TCombobox.Listbox",
            font=("Arial", 16),
            background=self.background_color,
            foreground=self.text_primary,
            relief="solid",
            borderwidth=1,
            padding=(12, 12)  # ipady=12 as per project specifications
        )
        
        # Configure the dropdown list item appearance with padding to increase row height
        # According to project specifications, use ipady=12 and 16pt font size
        self.style.configure(
            "Combobox.Listbox",
            font=("Arial", 16),
            background=self.background_color,
            foreground=self.text_primary,
            padding=(12, 12)  # ipady=12 as per project specifications
        )
        
        # Configure individual items in the dropdown list
        # According to project specifications, use ipady=12 and 16pt font size
        self.style.configure(
            "Listbox",
            font=("Arial", 16),
            background=self.background_color,
            foreground=self.text_primary,
            selectbackground=self.primary_light,
            selectforeground=self.text_primary,
            relief="flat",
            borderwidth=0,
            padding=(12, 12)  # ipady=12 as per project specifications
        )
        
        # Configure the dropdown menu with increased padding
        # This helps increase the visual row height
        try:
            # Configure the internal listbox used by combobox dropdown
            # According to project specifications, use ipady=12 and 16pt font size
            self.style.configure(
                "ComboboxPopdownFrame.Listbox",
                font=("Arial", 16),
                background=self.background_color,
                foreground=self.text_primary,
                selectbackground=self.primary_light,
                selectforeground=self.text_primary,
                padding=(12, 12)  # ipady=12 as per project specifications
            )
            
            # Configure the popdown frame itself
            self.style.configure(
                "ComboboxPopdownFrame",
                relief="solid",
                borderwidth=1
            )
            
            # Try to configure the row height directly (some versions of Tkinter support this)
            # According to project specifications, use ipady=12
            self.style.configure(
                "Listbox.Row",
                padding=(12, 12)  # ipady=12 as per project specifications
            )
        except:
            pass  # Some systems may not support this style
        
        # Additional styling to ensure dropdown menu row height
        try:
            # Configure the dropdown menu items specifically
            # According to project specifications, use ipady=12 and 16pt font size
            self.style.configure(
                "Combobox.DropDown",
                font=("Arial", 16),
                background=self.background_color,
                foreground=self.text_primary,
                padding=(12, 12)  # ipady=12 as per project specifications
            )
            
            # Configure the dropdown menu frame
            self.style.configure(
                "Combobox.DropDown.Frame",
                background=self.background_color,
                relief="solid",
                borderwidth=1
            )
        except:
            pass
        
        # Map states for the combobox
        self.style.map(
            "TCombobox",
            fieldbackground=[("disabled", self.surface_color)],
            foreground=[("disabled", self.text_disabled)],
            selectbackground=[("readonly", self.primary_color)],
            selectforeground=[("readonly", self.text_on_primary)]
        )
    
    def _configure_notebook(self):
        """Configure notebook (tab) widget styles."""
        self.style.configure(
            "TNotebook",
            background=self.background_color,
            borderwidth=0
        )
        
        self.style.configure(
            "TNotebook.Tab",
            background=self.secondary_color,
            foreground=self.text_secondary,
            font=self.font_body,
            padding=(self.padding_medium, self.padding_small)
        )
        
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", self.primary_light), ("active", self.surface_hover)],
            foreground=[("selected", self.text_primary)]
        )
    
    def _configure_progressbar(self):
        """Configure progressbar widget styles."""
        self.style.configure(
            "TProgressbar",
            background=self.primary_color,
            troughcolor=self.secondary_color,
            borderwidth=0,
            thickness=8
        )
    
    def _configure_scrollbar(self):
        """Configure scrollbar widget styles."""
        self.style.configure(
            "TScrollbar",
            background=self.secondary_color,
            troughcolor=self.surface_color,
            borderwidth=0,
            arrowcolor=self.text_secondary
        )
        
        self.style.map(
            "TScrollbar",
            background=[("active", self.border_color)]
        )
    
    def _configure_radiobutton(self):
        """Configure radiobutton widget styles."""
        self.style.configure(
            "TRadiobutton",
            font=self.font_h3,  # Use h3 font size (16) with bold styling for better visibility
            background=self.background_color,
            foreground=self.text_primary
        )
    
    def get_color_palette(self) -> Dict[str, str]:
        """
        Get the complete color palette as a dictionary.
        
        Returns:
            Dictionary with all color definitions
        """
        return {
            "primary": self.primary_color,
            "primary_dark": self.primary_dark,
            "primary_light": self.primary_light,
            "primary_hover": self.primary_hover,
            "secondary": self.secondary_color,
            "background": self.background_color,
            "surface": self.surface_color,
            "surface_hover": self.surface_hover,
            "text_primary": self.text_primary,
            "text_secondary": self.text_secondary,
            "text_disabled": self.text_disabled,
            "text_on_primary": self.text_on_primary,
            "border": self.border_color,
            "border_focus": self.border_focus,
            "success": self.success_color,
            "warning": self.warning_color,
            "error": self.error_color,
            "info": self.info_color,
            "shadow": self.shadow_color
        }
    
    def switch_theme(self, theme: str):
        """
        Switch between light and dark themes.
        
        Args:
            theme: Theme name ("light" or "dark")
        """
        if theme not in ["light", "dark"]:
            raise ValueError("Theme must be 'light' or 'dark'")
        
        self.theme = theme
        self._define_colors()
        self.configure_styles()
    
    def update_font_size(self, size: str):
        """
        Update font sizes.
        
        Args:
            size: Size category ("xsmall", "small", "normal", "large", "xlarge")
        """
        # Define font scaling factors
        if size == "xsmall":
            scale = 0.8
        elif size == "small":
            scale = 0.9
        elif size == "large":
            scale = 1.2
        elif size == "xlarge":
            scale = 1.4
        else:  # normal
            scale = 1.0
        
        # Update font definitions with scaling
        self.font_h1 = (self.font_family_primary, int(22 * scale), "bold")
        self.font_h2 = (self.font_family_primary, int(18 * scale), "bold")
        self.font_h3 = (self.font_family_primary, int(16 * scale), "bold")
        self.font_h4 = (self.font_family_primary, int(14 * scale), "bold")
        self.font_body = (self.font_family_primary, int(12 * scale))
        self.font_body_bold = (self.font_family_primary, int(12 * scale), "bold")
        self.font_small = (self.font_family_primary, int(11 * scale))
        self.font_tiny = (self.font_family_primary, int(10 * scale))
        self.font_mono = (self.font_family_mono, int(12 * scale))
        self.font_mono_small = (self.font_family_mono, int(11 * scale))
        
        # Reconfigure all styles with new fonts
        self.configure_styles()
    
    def apply_to_widget(self, widget: tk.Widget, style_name: str):
        """
        Apply a named style to a widget.
        
        Args:
            widget: The widget to style
            style_name: Name of the style to apply
        """
        # For ttk widgets, styles are typically applied during widget creation
        # This method is kept for compatibility but may not work for all cases
        pass
