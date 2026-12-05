"""
Color configuration for the Store Maintenance.
This module defines color schemes used throughout the application for consistent styling.
"""

# Stock level color coding
STOCK_COLORS = {
    'low_stock': {
        'background': '#ffcccc',  # Light red
        'foreground': '#cc0000',  # Dark red
        'name': 'LowStock'
    },
    'mid_stock': {
        'background': '#ffffcc',  # Light yellow
        'foreground': '#cc9900',  # Dark yellow
        'name': 'MidStock'
    },
    'high_stock': {
        'background': '#ccffcc',  # Light green
        'foreground': '#006600',  # Dark green
        'name': 'HighStock'
    }
}

# General color palette
COLOR_PALETTE = {
    'primary': '#0d6efd',
    'secondary': '#6c757d',
    'success': '#28a745',
    'danger': '#dc3545',
    'warning': '#ffc107',
    'info': '#17a2b8',
    'light': '#f8f9fa',
    'dark': '#343a40',
    'white': '#ffffff',
    'black': '#000000'
}