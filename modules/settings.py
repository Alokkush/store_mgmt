import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import datetime
from database import get_db_connection, get_developer_info

class SettingsFrame(ttk.Frame):
    def __init__(self, parent, styles=None, main_app=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        # Store reference to the main application
        self.main_app = main_app
        
        # Create widgets
        self.create_widgets()
        self.load_settings()
        
        # Note: License manager binding is handled by main application to avoid conflicts
        # Removed duplicate binding that was causing double triggers
        # self.setup_license_binding()
    
    def setup_license_binding(self):
        """Set up the license manager key binding"""
        try:
            # Bind to the root window to ensure it works globally
            root = self.master.winfo_toplevel()
            root.bind("<Control-Shift-L>", self._show_license_manager)
            root.bind("<Control-Shift-l>", self._show_license_manager)  # Lowercase L
            
            # Make sure the binding works regardless of focus
            root.bind_all("<Control-Shift-L>", self._show_license_manager)
            root.bind_all("<Control-Shift-l>", self._show_license_manager)
            
            print("License manager binding set up in SettingsFrame.__init__")
        except Exception as e:
            print(f"Failed to set up license manager binding: {e}")

    def configure_style(self):
        # Configure custom styles (for backward compatibility)
        style = ttk.Style()
        
        # Header style
        style.configure(
            "Header.TLabel",
            font=("Arial", 16, "bold"),
            foreground="#212529"
        )
        
        # Section header style
        style.configure(
            "Section.TLabel",
            font=("Arial", 12, "bold"),
            foreground="#212529"
        )
        
        # Card style
        style.configure(
            "Card.TLabelframe",
            background="#f8f9fa",
            relief="solid",
            borderwidth=1
        )
        
        style.configure(
            "Card.TLabelframe.Label",
            background="#f8f9fa",
            foreground="#212529",
            font=("Arial", 11, "bold")
        )
        
        # Button styles
        style.configure(
            "Accent.TButton",
            foreground="#212529",
            background="#0d6efd",
            font=("Arial", 9)
        )
        
        style.map(
            "Accent.TButton",
            background=[('active', '#0b5ed7')]
        )
        
        # Radio button style
        style.configure(
            "TRadiobutton",
            font=("Arial", 16, "bold")  # Larger and bolder font for better visibility
        )
    
    def create_widgets(self):
        # Create a main frame without scrollable canvas for the entire module
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Use centralized styles if available, otherwise configure locally
        if self.styles:
            # Apply header style
            title_label = ttk.Label(main_frame, text="Settings", style="H2.TLabel")
        else:
            # Configure custom styles locally (backward compatibility)
            self.configure_style()
            title_label = ttk.Label(main_frame, text="Settings", style="Header.TLabel")
        title_label.pack(pady=(15, 10), padx=15, anchor="w")
        
        # Create main content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Create settings sections in a two-column layout
        self.create_appearance_developer_section(content_frame)
        self.create_database_security_section(content_frame)
        
        # Load initial data
        self.load_settings()
        self.load_database_stats()
        self.load_developer_info()
    
    def create_appearance_developer_section(self, parent):
        """Create the Appearance Settings and Developer Info sections side by side"""
        # Create a frame for appearance and developer info side by side
        top_container = ttk.Frame(parent)
        top_container.pack(fill=tk.X, padx=5, pady=10)
        
        # Appearance Settings section
        if self.styles:
            appearance_frame = ttk.LabelFrame(top_container, text="Appearance Settings", padding=15, style="Card.TFrame")
        else:
            appearance_frame = ttk.LabelFrame(top_container, text="Appearance Settings", style="Card.TLabelframe", padding=15)
        appearance_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Theme selection with larger font
        theme_label = ttk.Label(appearance_frame, text="Select Theme:", font=("Arial", 14, "bold"))
        theme_label.pack(anchor="w", pady=(0, 10))
        
        self.theme_var = tk.StringVar(value="light")
        theme_selection_frame = ttk.Frame(appearance_frame)
        theme_selection_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Radiobutton(theme_selection_frame, text="Light Mode", variable=self.theme_var, value="light", 
                       command=self.change_theme, style="TRadiobutton").pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(theme_selection_frame, text="Dark Mode", variable=self.theme_var, value="dark", 
                       command=self.change_theme, style="TRadiobutton").pack(side=tk.LEFT)
        
        # Font Size Settings section
        font_label = ttk.Label(appearance_frame, text="Select Font Size:", font=("Arial", 14, "bold"))
        font_label.pack(anchor="w", pady=(15, 10))
        
        self.font_size_var = tk.StringVar(value="normal")
        font_selection_frame = ttk.Frame(appearance_frame)
        font_selection_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Radiobutton(font_selection_frame, text="Extra Small", variable=self.font_size_var, value="xsmall", 
                       command=self.change_font_size, style="TRadiobutton").pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(font_selection_frame, text="Small", variable=self.font_size_var, value="small", 
                       command=self.change_font_size, style="TRadiobutton").pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(font_selection_frame, text="Normal", variable=self.font_size_var, value="normal", 
                       command=self.change_font_size, style="TRadiobutton").pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(font_selection_frame, text="Large", variable=self.font_size_var, value="large", 
                       command=self.change_font_size, style="TRadiobutton").pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(font_selection_frame, text="Extra Large", variable=self.font_size_var, value="xlarge", 
                       command=self.change_font_size, style="TRadiobutton").pack(side=tk.LEFT)
        
        # Developer Information section on the right side
        if self.styles:
            dev_frame = ttk.LabelFrame(top_container, text="Developer Information", padding=15, style="Card.TFrame")
        else:
            dev_frame = ttk.LabelFrame(top_container, text="Developer Information", style="Card.TLabelframe", padding=15)
        dev_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Developer info with larger, bold font and professional styling
        self.dev_info_text = tk.Text(dev_frame, height=12, font=("Arial", 13), state=tk.DISABLED, bg="#f8f9fa")
        self.dev_info_text.pack(fill=tk.BOTH, expand=True, pady=5)
    
    def create_database_security_section(self, parent):
        """Create the Database Information and Security Settings sections side by side"""
        # Create a frame for database and security settings side by side
        bottom_container = ttk.Frame(parent)
        bottom_container.pack(fill=tk.X, padx=5, pady=10)
        
        # Database Information section
        if self.styles:
            db_frame = ttk.LabelFrame(bottom_container, text="Database Information", padding=15, style="Card.TFrame")
        else:
            db_frame = ttk.LabelFrame(bottom_container, text="Database Information", style="Card.TLabelframe", padding=15)
        db_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Database stats with larger font
        self.db_stats_text = tk.Text(db_frame, height=10, font=("Arial", 13), state=tk.DISABLED)
        self.db_stats_text.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Refresh button
        if self.styles:
            refresh_btn = ttk.Button(db_frame, text="Refresh Statistics", command=self.refresh_system_info, style="Primary.TButton")
        else:
            refresh_btn = ttk.Button(db_frame, text="Refresh Statistics", command=self.refresh_system_info, style="Accent.TButton")
        refresh_btn.pack(pady=10)
        
        # Security Settings section on the right side
        if self.styles:
            security_frame = ttk.LabelFrame(bottom_container, text="Security Settings", padding=15, style="Card.TFrame")
        else:
            security_frame = ttk.LabelFrame(bottom_container, text="Security Settings", style="Card.TLabelframe", padding=15)
        security_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # PIN change instructions
        pin_instruction = ttk.Label(security_frame, text="Change your 6-digit PIN:", font=("Arial", 14, "bold"))
        pin_instruction.pack(anchor="w", pady=(0, 15))
        
        # PIN change frame
        pin_change_frame = ttk.Frame(security_frame)
        pin_change_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Current PIN
        ttk.Label(pin_change_frame, text="Current PIN:", font=("Arial", 13)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.current_pin_var = tk.StringVar()
        current_pin_entry = ttk.Entry(pin_change_frame, textvariable=self.current_pin_var, show="*", width=20, font=("Arial", 13))
        current_pin_entry.grid(row=0, column=1, padx=(10, 0), pady=5, sticky=tk.W)
        
        # New PIN
        ttk.Label(pin_change_frame, text="New PIN:", font=("Arial", 13)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.new_pin_var = tk.StringVar()
        new_pin_entry = ttk.Entry(pin_change_frame, textvariable=self.new_pin_var, show="*", width=20, font=("Arial", 13))
        new_pin_entry.grid(row=1, column=1, padx=(10, 0), pady=5, sticky=tk.W)
        
        # Confirm PIN
        ttk.Label(pin_change_frame, text="Confirm PIN:", font=("Arial", 13)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.confirm_pin_var = tk.StringVar()
        confirm_pin_entry = ttk.Entry(pin_change_frame, textvariable=self.confirm_pin_var, show="*", width=20, font=("Arial", 13))
        confirm_pin_entry.grid(row=2, column=1, padx=(10, 0), pady=5, sticky=tk.W)
        
        # Test button for license manager (temporary for debugging)
        # test_license_btn = ttk.Button(security_frame, text="Test License Manager", command=self._show_license_manager)
        # test_license_btn.pack(pady=5)
        
        # Change PIN button
        if self.styles:
            change_pin_btn = ttk.Button(security_frame, text="Change PIN", command=self.change_pin, style="Primary.TButton")
        else:
            change_pin_btn = ttk.Button(security_frame, text="Change PIN", command=self.change_pin, style="Accent.TButton")
        change_pin_btn.pack(pady=10)
        
        # Bind secret key combination for license management - but only once
        # Remove this binding to avoid conflicts with main application binding
        # self.master.bind("<Control-Shift-L>", self._show_license_manager)
    
    def bind_mousewheel(self, canvas):
        """Bind mousewheel events for scrolling"""
        def _on_mousewheel(event):
            # Support for different platforms
            if event.num == 5 or event.delta < 0:
                canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                canvas.yview_scroll(-1, "units")
        
        def _bind_to_mousewheel(event):
            # Bind to different events for cross-platform support
            canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/Mac
            canvas.bind_all("<Button-4>", _on_mousewheel)    # Linux
            canvas.bind_all("<Button-5>", _on_mousewheel)    # Linux
        
        def _unbind_from_mousewheel(event):
            # Unbind all events
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")
        
        canvas.bind("<Enter>", _bind_to_mousewheel)
        canvas.bind("<Leave>", _unbind_from_mousewheel)
    
    def _show_license_manager(self, event=None):
        """Hidden function to show license management dialog."""
        # This is the secret mechanism to access license management
        print(f"SettingsFrame: License manager key combination detected! Event: {event}")
        self._open_license_management_dialog()
    
    def _open_license_management_dialog(self):
        """Open the license management dialog."""
        print("SettingsFrame: Attempting to open license management dialog...")
        self._open_license_manager_dialog_static(self.master)
    
    @staticmethod
    def _open_license_manager_dialog_static(parent):
        """Static method to open the license management dialog."""
        print("SettingsFrame: Verifying secret PIN...")
        # First verify secret PIN before opening license manager
        if not SettingsFrame._verify_secret_pin(parent):
            print("SettingsFrame: Secret PIN verification failed or cancelled")
            return
            
        print("SettingsFrame: Secret PIN verified, opening license management dialog...")
        try:
            from utils.license_manager import secret_license_access
            import tkinter as tk
            from tkinter import ttk, messagebox
            from datetime import date
            
            # Create license management dialog
            dialog = tk.Toplevel(parent)
            dialog.title("License Management")
            dialog.geometry("550x500")  # Increased size to ensure all elements are visible
            dialog.minsize(500, 450)  # Set minimum size
            dialog.resizable(True, True)  # Allow resizing
            dialog.transient(parent.winfo_toplevel())
            dialog.grab_set()
            
            print("SettingsFrame: License management dialog created")
            
            # Get current license info
            license_info = secret_license_access('info')
            print(f"SettingsFrame: License info retrieved: {license_info}")
            
            # Check if license_info is valid
            if not license_info or not isinstance(license_info, dict):
                messagebox.showerror("Error", "Failed to retrieve license information!", parent=dialog)
                dialog.destroy()
                return
            
            # Create a canvas with scrollbar for better layout control
            canvas = tk.Canvas(dialog)
            scrollbar = ttk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Pack scrollbar and canvas
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Add padding to the scrollable frame
            main_frame = ttk.Frame(scrollable_frame, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)
            
            ttk.Label(main_frame, text="License Management", font=("Arial", 16, "bold")).pack(pady=(0, 20))
            
            # Display current license info
            info_frame = ttk.LabelFrame(main_frame, text="Current License", padding=15)
            info_frame.pack(fill=tk.X, pady=(0, 20))
            
            ttk.Label(info_frame, text=f"Start Date: {license_info.get('start_date', 'N/A') if isinstance(license_info, dict) else 'N/A'}", 
                     font=("Arial", 12)).pack(anchor=tk.W, pady=5)
            ttk.Label(info_frame, text=f"End Date: {license_info.get('end_date', 'N/A') if isinstance(license_info, dict) else 'N/A'}", 
                     font=("Arial", 12)).pack(anchor=tk.W, pady=5)
            ttk.Label(info_frame, text=f"Valid: {'Yes' if (isinstance(license_info, dict) and license_info.get('is_valid', False)) else 'No'}", 
                     font=("Arial", 12)).pack(anchor=tk.W, pady=5)
            ttk.Label(info_frame, text=f"Days Remaining: {license_info.get('days_remaining', 0) if isinstance(license_info, dict) else 0}", 
                     font=("Arial", 12)).pack(anchor=tk.W, pady=5)
            
            # Update license section
            update_frame = ttk.LabelFrame(main_frame, text="Update License Period", padding=15)
            update_frame.pack(fill=tk.X, pady=(0, 20))
            
            # Start date
            start_date_str = str(license_info.get('start_date', date.today())) if isinstance(license_info, dict) else str(date.today())
            ttk.Label(update_frame, text="Start Date (YYYY-MM-DD):", font=("Arial", 12)).pack(anchor=tk.W, pady=(0, 5))
            start_var = tk.StringVar(value=start_date_str)
            start_entry = ttk.Entry(update_frame, textvariable=start_var, font=("Arial", 12))
            start_entry.pack(fill=tk.X, pady=(0, 15))
            
            # End date
            end_date_str = str(license_info.get('end_date', date.today())) if isinstance(license_info, dict) else str(date.today())
            ttk.Label(update_frame, text="End Date (YYYY-MM-DD):", font=("Arial", 12)).pack(anchor=tk.W, pady=(0, 5))
            end_var = tk.StringVar(value=end_date_str)
            end_entry = ttk.Entry(update_frame, textvariable=end_var, font=("Arial", 12))
            end_entry.pack(fill=tk.X, pady=(0, 15))
            
            # Buttons
            button_frame = ttk.Frame(main_frame)
            button_frame.pack(fill=tk.X, pady=(20, 0))
            
            def update_license():
                try:
                    start_date = date.fromisoformat(start_var.get())
                    end_date = date.fromisoformat(end_var.get())
                    
                    # Validate that end date is after start date
                    if end_date <= start_date:
                        messagebox.showerror("Error", "End date must be after start date!", parent=dialog)
                        return
                    
                    if secret_license_access('update', start_date, end_date):
                        messagebox.showinfo("Success", "License period updated successfully!", parent=dialog)
                        dialog.destroy()
                        # Refresh the settings display if possible
                        try:
                            # This would need to be handled differently in a static context
                            pass
                        except:
                            pass
                    else:
                        messagebox.showerror("Error", "Failed to update license period!", parent=dialog)
                except Exception as e:
                    messagebox.showerror("Error", f"Invalid date format: {str(e)}", parent=dialog)
            
            ttk.Button(button_frame, text="Update License", command=update_license).pack(side=tk.LEFT, padx=(0, 10))
            ttk.Button(button_frame, text="Close", command=dialog.destroy).pack(side=tk.LEFT)
            
            # Add a button to change the secret PIN
            def change_secret_pin():
                try:
                    from utils.secret_pin import change_secret_pin
                    import tkinter as tk
                    from tkinter import ttk, messagebox
                    
                    # Create PIN change dialog with same size as license management dialog
                    pin_dialog = tk.Toplevel(dialog)
                    pin_dialog.title("Change Secret PIN")
                    pin_dialog.geometry("550x500")  # Same size as license management dialog
                    pin_dialog.minsize(500, 450)   # Same minimum size
                    pin_dialog.resizable(True, True)  # Allow resizing
                    pin_dialog.transient(dialog.winfo_toplevel())
                    pin_dialog.grab_set()
                    
                    # Center the dialog
                    pin_dialog.update_idletasks()
                    x = (pin_dialog.winfo_screenwidth() // 2) - (pin_dialog.winfo_width() // 2)
                    y = (pin_dialog.winfo_screenheight() // 2) - (pin_dialog.winfo_height() // 2)
                    pin_dialog.geometry(f"+{x}+{y}")
                    
                    # Create a canvas with scrollbar for better layout control (same as license management)
                    canvas = tk.Canvas(pin_dialog)
                    scrollbar = ttk.Scrollbar(pin_dialog, orient="vertical", command=canvas.yview)
                    scrollable_frame = ttk.Frame(canvas)
                    
                    scrollable_frame.bind(
                        "<Configure>",
                        lambda e: canvas.configure(
                            scrollregion=canvas.bbox("all")
                        )
                    )
                    
                    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
                    canvas.configure(yscrollcommand=scrollbar.set)
                    
                    # Pack scrollbar and canvas
                    canvas.pack(side="left", fill="both", expand=True)
                    scrollbar.pack(side="right", fill="y")
                    
                    # Add padding to the scrollable frame
                    main_frame = ttk.Frame(scrollable_frame, padding=30)
                    main_frame.pack(fill=tk.BOTH, expand=True)
                    
                    # Title with same styling as license management
                    ttk.Label(main_frame, text="Change Secret PIN", font=("Arial", 16, "bold")).pack(pady=(0, 30))
                    
                    # Current PIN
                    ttk.Label(main_frame, text="Current PIN:", font=("Arial", 12)).pack(anchor=tk.W, pady=(0, 10))
                    current_pin_var = tk.StringVar()
                    current_pin_entry = ttk.Entry(main_frame, textvariable=current_pin_var, show="*", font=("Arial", 12), width=30)
                    current_pin_entry.pack(pady=(0, 20), fill=tk.X)
                    
                    # New PIN
                    ttk.Label(main_frame, text="New PIN:", font=("Arial", 12)).pack(anchor=tk.W, pady=(0, 10))
                    new_pin_var = tk.StringVar()
                    new_pin_entry = ttk.Entry(main_frame, textvariable=new_pin_var, show="*", font=("Arial", 12), width=30)
                    new_pin_entry.pack(pady=(0, 20), fill=tk.X)
                    
                    # Confirm New PIN
                    ttk.Label(main_frame, text="Confirm New PIN:", font=("Arial", 12)).pack(anchor=tk.W, pady=(0, 10))
                    confirm_pin_var = tk.StringVar()
                    confirm_pin_entry = ttk.Entry(main_frame, textvariable=confirm_pin_var, show="*", font=("Arial", 12), width=30)
                    confirm_pin_entry.pack(pady=(0, 30), fill=tk.X)
                    
                    def do_change_pin():
                        current_pin = current_pin_var.get()
                        new_pin = new_pin_var.get()
                        confirm_pin = confirm_pin_var.get()
                        
                        if not current_pin or not new_pin or not confirm_pin:
                            messagebox.showerror("Error", "All fields are required!", parent=pin_dialog)
                            return
                            
                        if new_pin != confirm_pin:
                            messagebox.showerror("Error", "New PIN and confirmation do not match!", parent=pin_dialog)
                            return
                            
                        if len(new_pin) < 4:
                            messagebox.showerror("Error", "New PIN must be at least 4 characters!", parent=pin_dialog)
                            return
                            
                        if change_secret_pin(current_pin, new_pin):
                            messagebox.showinfo("Success", "Secret PIN changed successfully!", parent=pin_dialog)
                            pin_dialog.destroy()
                        else:
                            messagebox.showerror("Error", "Failed to change secret PIN. Check current PIN.", parent=pin_dialog)
                            current_pin_var.set("")
                            new_pin_var.set("")
                            confirm_pin_var.set("")
                            current_pin_entry.focus()
                    
                    def on_enter(event=None):
                        do_change_pin()
                    
                    # Bind Enter key to change PIN
                    new_pin_entry.bind("<Return>", on_enter)
                    confirm_pin_entry.bind("<Return>", on_enter)
                    
                    # Buttons with better spacing
                    button_frame = ttk.Frame(main_frame)
                    button_frame.pack(fill=tk.X, pady=(20, 0))
                    
                    ttk.Button(button_frame, text="Change PIN", command=do_change_pin).pack(side=tk.LEFT, padx=(0, 10))
                    ttk.Button(button_frame, text="Cancel", command=pin_dialog.destroy).pack(side=tk.LEFT)
                    
                    # Focus on current PIN entry
                    current_pin_entry.focus()
                    
                except Exception as e:
                    from tkinter import messagebox
                    messagebox.showerror("Error", f"Failed to change secret PIN: {str(e)}", parent=dialog)

            # Add the change PIN button
            ttk.Button(button_frame, text="Change PIN", command=change_secret_pin).pack(side=tk.RIGHT, padx=(10, 0))

            # Center the dialog
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
            y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
            dialog.geometry(f"+{x}+{y}")
            
            # Ensure the dialog is visible and focused
            dialog.deiconify()
            dialog.lift()
            dialog.focus_force()
            
            print("SettingsFrame: License management dialog fully initialized")
            
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"Failed to open license manager: {str(e)}", parent=parent)
            print(f"SettingsFrame: Error opening license manager: {e}")
            import traceback
            traceback.print_exc()

    @staticmethod
    def _verify_secret_pin(parent):
        """Verify secret PIN before allowing access to license manager."""
        try:
            import tkinter as tk
            from tkinter import ttk, messagebox
            
            # Create a simple modal dialog
            dialog = tk.Toplevel(parent)
            dialog.title("Secret PIN Required")
            dialog.geometry("300x150")
            dialog.resizable(False, False)
            dialog.transient(parent)
            dialog.grab_set()
            
            # Center the dialog
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
            y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
            dialog.geometry(f"+{x}+{y}")
            
            # Result variable
            result = [False]
            
            def verify_and_close():
                pin = pin_var.get()
                if not pin:
                    messagebox.showerror("Error", "Please enter the secret PIN!", parent=dialog)
                    return
                
                # Verify PIN using the secret PIN manager
                from utils.secret_pin import verify_secret_pin
                if verify_secret_pin(pin):
                    result[0] = True
                    dialog.destroy()
                else:
                    messagebox.showerror("Error", "Incorrect secret PIN!", parent=dialog)
                    pin_var.set("")
                    pin_entry.focus()
            
            def on_cancel():
                dialog.destroy()
            
            # Create widgets
            main_frame = ttk.Frame(dialog, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)
            
            ttk.Label(main_frame, text="Enter Secret PIN:", font=("Arial", 12)).pack(pady=(0, 10))
            
            pin_var = tk.StringVar()
            pin_entry = ttk.Entry(main_frame, textvariable=pin_var, show="*", font=("Arial", 12), width=20)
            pin_entry.pack(pady=(0, 20))
            pin_entry.focus()
            
            # Bind Enter key to verify PIN
            def on_enter(event):
                verify_and_close()
            pin_entry.bind("<Return>", on_enter)
            
            # Buttons
            button_frame = ttk.Frame(main_frame)
            button_frame.pack(fill=tk.X)
            
            ttk.Button(button_frame, text="OK", command=verify_and_close).pack(side=tk.LEFT, padx=(0, 10))
            ttk.Button(button_frame, text="Cancel", command=on_cancel).pack(side=tk.LEFT)
            
            # Wait for user to close dialog
            dialog.wait_window()
            
            return result[0]
                
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"Failed to verify secret PIN: {str(e)}", parent=parent)
            return False

    def refresh_system_info(self):
        """Refresh system information"""
        self.load_database_stats()
        self.load_developer_info()
        
        # Note: License manager binding is handled by main application to avoid conflicts

    def load_settings(self):
        """Load all settings"""
        # Load application settings from database
        try:
            from database import get_app_settings
            settings = get_app_settings()
            if settings:
                self.theme_var.set(settings['theme'])
                self.font_size_var.set(settings['font_size'])
                # Note: We don't call change_theme or change_font_size here to avoid infinite loops
                # The main application will handle applying these settings when appropriate
        except Exception as e:
            print(f"Error loading settings: {e}")
    
    def change_theme(self):
        """Change application theme"""
        theme = self.theme_var.get()
        print(f"Theme changed to: {theme}")
        
        # Save theme setting to database
        try:
            from database import update_app_settings
            update_app_settings(theme=theme)
        except Exception as e:
            print(f"Error saving theme setting: {e}")
        
        # Call the main application's theme change method if available
        if self.main_app and hasattr(self.main_app, 'styles') and hasattr(self.main_app.styles, 'switch_theme'):
            self.main_app.styles.switch_theme(theme)
            messagebox.showinfo("Theme Change", f"Theme changed to {theme.capitalize()} Mode")
        else:
            # Fallback to just showing a message
            messagebox.showinfo("Theme Change", f"Theme changed to {theme.capitalize()} Mode")
        
        # Ensure focus is properly managed after theme change
        self.focus_set()
    
    def change_font_size(self):
        """Change application font size"""
        size = self.font_size_var.get()
        print(f"Font size changed to: {size}")
        
        # Save font size setting to database
        try:
            from database import update_app_settings
            update_app_settings(font_size=size)
        except Exception as e:
            print(f"Error saving font size setting: {e}")
        
        # Call the main application's font size change method if available
        if self.main_app and hasattr(self.main_app, 'styles') and hasattr(self.main_app.styles, 'update_font_size'):
            self.main_app.styles.update_font_size(size)
            size_names = {
                "xsmall": "Extra Small", 
                "small": "Small", 
                "normal": "Normal", 
                "large": "Large",
                "xlarge": "Extra Large"
            }
            messagebox.showinfo("Font Size Change", f"Font size changed to {size_names[size]}")
        else:
            # Fallback to just showing a message
            size_names = {
                "xsmall": "Extra Small", 
                "small": "Small", 
                "normal": "Normal", 
                "large": "Large",
                "xlarge": "Extra Large"
            }
            messagebox.showinfo("Font Size Change", f"Font size changed to {size_names[size]}")
        
        # Ensure focus is properly managed after font size change
        self.focus_set()
    
    def load_database_stats(self):
        """Load database statistics"""
        try:
            conn = get_db_connection()
            
            # Get table counts
            categories_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            items_count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
            vendors_count = conn.execute("SELECT COUNT(*) FROM vendors").fetchone()[0]
            lines_count = conn.execute("SELECT COUNT(*) FROM production_lines").fetchone()[0]
            transactions_count = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
            
            # Get database file size
            db_path = "store.db"
            if os.path.exists(db_path):
                db_size = os.path.getsize(db_path)
                db_size_mb = db_size / (1024 * 1024)  # Convert to MB
            else:
                db_size_mb = 0
            
            # Format stats text
            stats_text = f"""Database Statistics:
            
Categories: {categories_count}
Items: {items_count}
Vendors: {vendors_count}
Production Lines: {lines_count}
Transactions: {transactions_count}

Database File Size: {db_size_mb:.2f} MB
Database Path: {os.path.abspath(db_path)}"""
            
            # Update text widget
            self.db_stats_text.config(state=tk.NORMAL)
            self.db_stats_text.delete(1.0, tk.END)
            self.db_stats_text.insert(1.0, stats_text)
            self.db_stats_text.config(state=tk.DISABLED)
            
            conn.close()
        except Exception as e:
            error_text = f"Error loading database statistics:\n{str(e)}"
            self.db_stats_text.config(state=tk.NORMAL)
            self.db_stats_text.delete(1.0, tk.END)
            self.db_stats_text.insert(1.0, error_text)
            self.db_stats_text.config(state=tk.DISABLED)
    
    def load_developer_info(self):
        """Load developer information"""
        try:
            from database import get_developer_info
            metadata = get_developer_info()
            
            if metadata:
                dev_text = f"""Developed By - {metadata['developer_name']}

Contact - {metadata['developer_contact']}

Application Version - {metadata['app_version']}

Database Created - {metadata['created_date']}"""
            else:
                dev_text = "Developer information not available."
            
            # Update text widget
            self.dev_info_text.config(state=tk.NORMAL)
            self.dev_info_text.delete(1.0, tk.END)
            self.dev_info_text.insert(1.0, dev_text)
            self.dev_info_text.config(state=tk.DISABLED)
        except Exception as e:
            error_text = f"Error loading developer information:\n{str(e)}"
            self.dev_info_text.config(state=tk.NORMAL)
            self.dev_info_text.delete(1.0, tk.END)
            self.dev_info_text.insert(1.0, error_text)
            self.dev_info_text.config(state=tk.DISABLED)
    
    def change_pin(self):
        """Change the application PIN"""
        current_pin = self.current_pin_var.get()
        new_pin = self.new_pin_var.get()
        confirm_pin = self.confirm_pin_var.get()
        
        # Validate inputs
        if not current_pin or not new_pin or not confirm_pin:
            messagebox.showerror("PIN Change Error", "All fields are required.")
            return
        
        # Validate PIN format
        if not self.validate_pin_format(new_pin):
            messagebox.showerror("PIN Change Error", "New PIN must be exactly 6 digits.")
            return
        
        if not self.validate_pin_format(confirm_pin):
            messagebox.showerror("PIN Change Error", "Confirm PIN must be exactly 6 digits.")
            return
        
        if new_pin != confirm_pin:
            messagebox.showerror("PIN Change Error", "New PIN and confirmation do not match.")
            return
        
        # Change PIN using the PIN protection module
        try:
            from modules.pin_protection import change_pin
            success, message = change_pin(current_pin, new_pin)
            
            if success:
                messagebox.showinfo("PIN Change Success", message)
                # Clear the entry fields
                self.current_pin_var.set("")
                self.new_pin_var.set("")
                self.confirm_pin_var.set("")
            else:
                messagebox.showerror("PIN Change Error", message)
        except Exception as e:
            messagebox.showerror("PIN Change Error", f"An error occurred: {str(e)}")
    
    def validate_pin_format(self, pin):
        """Validate that PIN is exactly 6 digits"""
        return len(pin) == 6 and pin.isdigit()
    
    def refresh_data(self):
        # Load database stats and developer info without triggering theme/size changes
        self.load_database_stats()
        self.load_developer_info()
        
        # Note: License manager binding is handled by main application to avoid conflicts
