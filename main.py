import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import os
import sys

# Add debugging information
print("Starting Store Maintenance...")
print(f"Python version: {sys.version}")
print(f"Running from: {os.getcwd()}")
print(f"Frozen: {getattr(sys, 'frozen', False)}")

# Import database functions
from database import init_db, get_db_path, get_app_settings

# Import all modules
from modules.dashboard import DashboardFrame
from modules.categories import CategoryManagementFrame
from modules.items import ItemManagementFrame
from modules.vendors import VendorManagementFrame
from modules.production_lines import ProductionLineManagementFrame
from modules.checkin import CheckInFrame
from modules.checkout import CheckOutFrame
from modules.inventory import InventoryFrame
from modules.reports import ReportsFrame
from modules.settings import SettingsFrame
from utils.styles import AppStyles  # Import the centralized styling system

# Import PIN protection module
from modules.pin_protection import show_pin_dialog

# Add license manager import
from utils.license_manager import check_license, secret_license_access

# Import focus management utility
from utils.focus_manager import setup_global_focus_management, ensure_all_text_widgets_enabled

# Ensure database is initialized
try:
    print(f"Database path: {get_db_path()}")
    print("Initializing database...")
    init_db()
    print("Database initialization completed!")
except Exception as e:
    print(f"Error initializing database: {e}")
    import traceback
    traceback.print_exc()

class StoreMaintenanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Store Maintenance")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)  # Adjusted minimum size
        
        # Set up global license manager binding
        self.setup_global_license_binding()
        
        # Initialize the centralized styling system
        self.styles = AppStyles()
        
        # Enhance all comboboxes in the application
        try:
            from utils.combobox_helper import enhance_all_comboboxes
            enhance_all_comboboxes(root)
            
            # Directly configure the option database for dropdown listboxes
            # This is a more reliable approach for some systems
            root.option_add("*TCombobox*Listbox*Font", "Arial 16")
            root.option_add("*TCombobox*Listbox*Background", "#FFFFFF")
            root.option_add("*TCombobox*Listbox*Foreground", "#212529")
            root.option_add("*TCombobox*Listbox*SelectBackground", "#0d6efd")
            root.option_add("*TCombobox*Listbox*SelectForeground", "#FFFFFF")
            
            # Configure the height of the dropdown (number of visible rows)
            root.option_add("*TCombobox*Listbox.height", 10)
        except:
            pass  # Continue even if combobox enhancement fails
        
        # Set window icon if available
        try:
            # self.root.iconbitmap('icon.ico')  # Uncomment if you have an icon
            pass
        except:
            pass
        
        # Load application settings
        self.load_app_settings()
        
        # Create main container with improved styling
        self.main_container = ttk.Frame(root)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)  # Reduced padding
        
        # Create menu with improved styling
        self.create_menu()
        
        # Create frames for each module (initially hidden)
        self.frames = {}
        self.create_frames()
        
        # Show dashboard by default
        self.show_frame("dashboard")
        
        # Set up global focus management
        setup_global_focus_management(root)
    
    def load_app_settings(self):
        """Load application settings on startup"""
        try:
            settings = get_app_settings()
            if settings:
                # Apply theme
                self.styles.switch_theme(settings['theme'])
                
                # Apply font size
                self.styles.update_font_size(settings['font_size'])
        except Exception as e:
            print(f"Error loading app settings: {e}")
    
    def create_menu(self):
        # Create menu frame with improved styling
        menu_frame = ttk.Frame(self.main_container)
        menu_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))  # Reduced padding
        
        # Title label
        title_frame = ttk.Frame(menu_frame)
        title_frame.pack(fill=tk.X, padx=10, pady=(5, 10))  # Increased padding
        
        title_label = ttk.Label(
            title_frame, 
            text="Store Maintenance", 
            font=("Arial", 20, "bold")  # Larger and bolder font
        )
        title_label.pack(side=tk.LEFT)
        
        # Contact information
        contact_label = ttk.Label(
            title_frame,
            text="Contact - +91 86000 64212",  # Updated text format
            font=("Arial", 13),  # Larger font
            foreground="#6c757d"
        )
        contact_label.pack(side=tk.RIGHT, padx=(0, 15))
        
        # Developer information with bold font
        dev_label = ttk.Label(
            title_frame,
            text="Developed By - Alok Kushwaha",  # Updated text format
            font=("Arial", 14, "bold"),  # Larger and bold font
            foreground="#0d6efd"  # Use primary color for better visibility
        )
        dev_label.pack(side=tk.RIGHT, padx=(0, 15))
        
        # Navigation buttons with horizontal scrolling
        nav_container = ttk.Frame(menu_frame)
        nav_container.pack(fill=tk.X, padx=5, pady=2)  # Reduced vertical padding
        
        # Create a canvas and scrollbar for horizontal scrolling
        self.nav_canvas = tk.Canvas(nav_container, height=50, highlightthickness=0)
        self.nav_scrollbar = ttk.Scrollbar(nav_container, orient="horizontal", command=self.nav_canvas.xview)
        self.nav_canvas.configure(xscrollcommand=self.nav_scrollbar.set)
        
        # Create a frame inside the canvas to hold the buttons
        self.nav_button_frame = ttk.Frame(self.nav_canvas)
        
        # Create a window in the canvas for the button frame
        self.nav_canvas_window = self.nav_canvas.create_window((0, 0), window=self.nav_button_frame, anchor="nw")
        
        # Pack canvas and scrollbar
        self.nav_canvas.pack(side=tk.TOP, fill=tk.X, expand=True)
        self.nav_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Navigation buttons
        buttons = [
            ("Dashboard", "dashboard"),
            ("Categories", "categories"),
            ("Items", "items"),
            ("Vendors", "vendors"),
            ("Lines", "production_lines"),
            ("Check-In", "checkin"),
            ("Check-Out", "checkout"),
            ("Inventory", "inventory"),
            ("Reports", "reports"),
            ("Settings", "settings")
        ]
        
        # Create buttons in the scrollable frame
        self.nav_buttons = []
        for i, (text, frame_name) in enumerate(buttons):
            btn = ttk.Button(
                self.nav_button_frame, 
                text=text, 
                command=lambda name=frame_name: self.show_frame(name),
                style="Primary.TButton",
                width=12,  # Set fixed width for consistent button size
                padding=(10, 8)  # Increase button padding for better clickability
            )
            btn.pack(side=tk.LEFT, padx=3, pady=3)  # Increased padding between buttons
            self.nav_buttons.append(btn)
        
        # Bind events for scrolling
        self.nav_canvas.bind("<Configure>", self._on_canvas_configure)
        self.nav_button_frame.bind("<Configure>", self._on_frame_configure)
        
        # Bind mousewheel events for horizontal scrolling
        self.nav_canvas.bind("<MouseWheel>", self._on_mousewheel)
        
        # Bind touchpad scrolling
        self.nav_canvas.bind("<Enter>", self._bind_to_mousewheel)
        self.nav_canvas.bind("<Leave>", self._unbind_from_mousewheel)
        
        # Force an initial update of the scroll region
        self.nav_canvas.after(100, self._update_scroll_region)
    
    def _on_canvas_configure(self, event):
        """Handle canvas resize"""
        # Update the canvas window size
        canvas_width = event.width
        self.nav_canvas.itemconfig(self.nav_canvas_window, width=canvas_width)
        self._update_scroll_region()
    
    def _on_frame_configure(self, event):
        """Handle frame resize"""
        self._update_scroll_region()
    
    def _update_scroll_region(self):
        """Update the scroll region to encompass the inner frame"""
        self.nav_canvas.update_idletasks()
        self.nav_canvas.configure(scrollregion=self.nav_canvas.bbox("all"))
    
    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling"""
        # For Windows
        self.nav_canvas.xview_scroll(int(-1*(event.delta/120)), "units")
    
    def _bind_to_mousewheel(self, event):
        """Bind mousewheel events when cursor enters the canvas"""
        self.nav_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def _unbind_from_mousewheel(self, event):
        """Unbind mousewheel events when cursor leaves the canvas"""
        self.nav_canvas.unbind_all("<MouseWheel>")
    
    def create_frames(self):
        # Container for module frames with reduced padding
        self.content_container = ttk.Frame(self.main_container)
        self.content_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)  # Reduced padding
        
        # Create each module frame, passing the centralized styles and main app reference
        self.frames["dashboard"] = DashboardFrame(self.content_container, self.styles)
        self.frames["categories"] = CategoryManagementFrame(self.content_container, self.styles, self)
        self.frames["items"] = ItemManagementFrame(self.content_container, self.styles, self)
        self.frames["vendors"] = VendorManagementFrame(self.content_container, self.styles, self)
        self.frames["production_lines"] = ProductionLineManagementFrame(self.content_container, self.styles, self)
        self.frames["checkin"] = CheckInFrame(self.content_container, self.styles, self)
        self.frames["checkout"] = CheckOutFrame(self.content_container, self.styles, self)
        self.frames["inventory"] = InventoryFrame(self.content_container, self.styles)
        self.frames["reports"] = ReportsFrame(self.content_container, self.styles)
        self.frames["settings"] = SettingsFrame(self.content_container, self.styles, self)  # Pass main app reference
        
        # Place all frames in the same location
        for frame in self.frames.values():
            frame.place(x=0, y=0, relwidth=1, relheight=1)
    
    def show_frame(self, frame_name):
        # Check license before showing any frame
        if not check_license(self.root):
            return
            
        # Hide all frames
        for frame in self.frames.values():
            frame.place_forget()
        
        # Show the selected frame
        self.frames[frame_name].place(x=0, y=0, relwidth=1, relheight=1)
        
        # Refresh the data in the selected frame if it has a refresh_data method
        if hasattr(self.frames[frame_name], 'refresh_data'):
            self.frames[frame_name].refresh_data()
    
    def setup_global_license_binding(self):
        """Set up global license manager key binding"""
        try:
            # Only bind to the root window to avoid conflicts
            self.root.bind("<Control-Shift-L>", self._show_license_manager)
            self.root.bind("<Control-Shift-l>", self._show_license_manager)  # Lowercase L
            print("Global license manager binding set up")
        except Exception as e:
            print(f"Failed to set up global license manager binding: {e}")
    
    def _show_license_manager(self, event=None):
        """Show license manager from anywhere in the application"""
        print(f"MainApp: Global license manager key combination detected! Event: {event}")
        try:
            # Import and show the license manager dialog
            from modules.settings import SettingsFrame
            # Use the static method to open the license manager
            print("MainApp: Calling SettingsFrame._open_license_manager_dialog_static")
            SettingsFrame._open_license_manager_dialog_static(self.root)
            print("MainApp: Returned from SettingsFrame._open_license_manager_dialog_static")
        except Exception as e:
            print(f"MainApp: Error showing license manager: {e}")
            import traceback
            traceback.print_exc()

def main():
    print("Creating main window...")
    try:
        root = tk.Tk()
        print("Main window created successfully")
        
        # Set window icon if available
        try:
            # root.iconbitmap('icon.ico')  # Uncomment if you have an icon
            pass
        except:
            pass
        
        # Show PIN dialog
        print("Showing PIN dialog...")
        if not show_pin_dialog(root):
            print("PIN dialog failed or was cancelled")
            return
        
        app = StoreMaintenanceApp(root)
        print("Application initialized successfully")
        
        # Start the main event loop
        print("Starting main event loop...")
        root.mainloop()
        print("Main event loop ended")
    except Exception as e:
        print(f"Error in main function: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()