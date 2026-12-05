"""
PIN Protection Module for Store Maintenance
Provides a 6-digit PIN entry dialog for application security
"""

import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import os
import sqlite3
import sys

def get_db_path():
    """Get the correct path for the database file whether running as script or executable"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        db_path = os.path.join(os.path.dirname(sys.executable), 'store.db')
    else:
        # Running as script
        db_path = 'store.db'
    
    # Ensure the database directory exists
    db_dir = os.path.dirname(db_path)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
    
    return db_path

class PINManager:
    """Manages PIN storage and verification"""
    
    @staticmethod
    def get_pin_hash():
        """Get the stored PIN hash from database or return default"""
        try:
            # Try to get PIN hash from database
            db_path = get_db_path()
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Check if pin_settings table exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pin_settings (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    pin_hash TEXT NOT NULL,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Get stored PIN hash
            cursor.execute("SELECT pin_hash FROM pin_settings WHERE id = 1")
            result = cursor.fetchone()
            
            if result:
                pin_hash = result[0]
            else:
                # Insert default PIN if none exists
                default_pin_hash = "8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92"  # 123456
                cursor.execute("""
                    INSERT INTO pin_settings (id, pin_hash) 
                    VALUES (1, ?)
                """, (default_pin_hash,))
                conn.commit()
                pin_hash = default_pin_hash
            
            conn.close()
            return pin_hash
        except Exception as e:
            print(f"Error getting PIN hash: {e}")
            # Return default PIN hash if there's an error
            return "8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92"  # 123456
    
    @staticmethod
    def update_pin_hash(new_pin_hash):
        """Update the stored PIN hash in the database"""
        try:
            db_path = get_db_path()
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Create table if it doesn't exist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pin_settings (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    pin_hash TEXT NOT NULL,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Check if record exists
            cursor.execute("SELECT COUNT(*) FROM pin_settings WHERE id = 1")
            exists = cursor.fetchone()[0] > 0
            
            if exists:
                # Update PIN hash
                cursor.execute("""
                    UPDATE pin_settings 
                    SET pin_hash = ? 
                    WHERE id = 1
                """, (new_pin_hash,))
            else:
                # Insert new record
                cursor.execute("""
                    INSERT INTO pin_settings (id, pin_hash) 
                    VALUES (1, ?)
                """, (new_pin_hash,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error updating PIN hash: {e}")
            return False

class PINEntryDialog:
    def __init__(self, parent):
        self.parent = parent
        self.pin_var = tk.StringVar()
        self.attempts = 0
        self.max_attempts = 3
        
        # Create the PIN entry dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Store Maintenance - PIN Protection")
        self.dialog.geometry("400x250")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (250 // 2)
        self.dialog.geometry(f"400x250+{x}+{y}")
        
        # Make dialog modal
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.create_widgets()
        
        # Wait for the dialog to be closed
        self.dialog.wait_window()
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="Store Maintenance", 
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # PIN instruction
        instruction_label = ttk.Label(
            main_frame,
            text="Enter 6-digit PIN to access the application:",
            font=("Arial", 13)
        )
        instruction_label.pack(pady=(0, 10))
        
        # PIN entry frame
        pin_frame = ttk.Frame(main_frame)
        pin_frame.pack(pady=(0, 20))
        
        # PIN entry field
        self.pin_entry = ttk.Entry(
            pin_frame, 
            textvariable=self.pin_var, 
            show="*", 
            font=("Arial", 14),
            width=10,
            justify="center"
        )
        self.pin_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.pin_entry.bind("<Return>", self.on_ok)
        self.pin_entry.focus()
        
        # Show/hide button
        self.show_var = tk.BooleanVar()
        show_button = ttk.Checkbutton(
            pin_frame,
            text="Show",
            variable=self.show_var,
            command=self.toggle_pin_visibility
        )
        show_button.pack(side=tk.LEFT)
        
        # Status label
        self.status_label = ttk.Label(
            main_frame,
            text="",
            foreground="red",
            font=("Arial", 10)
        )
        self.status_label.pack(pady=(0, 10))
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # OK button
        ok_button = ttk.Button(
            button_frame,
            text="OK",
            command=self.on_ok,
            style="Accent.TButton"
        )
        ok_button.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Cancel button
        cancel_button = ttk.Button(
            button_frame,
            text="Cancel",
            command=self.on_cancel,
            style="Accent.TButton"
        )
        cancel_button.pack(side=tk.RIGHT)
        
        # Bind events
        self.pin_var.trace("w", self.on_pin_change)
    
    def toggle_pin_visibility(self):
        """Toggle PIN visibility"""
        if self.show_var.get():
            self.pin_entry.config(show="")
        else:
            self.pin_entry.config(show="*")
    
    def on_pin_change(self, *args):
        """Limit PIN to 6 digits"""
        pin = self.pin_var.get()
        if len(pin) > 6:
            self.pin_var.set(pin[:6])
    
    def on_ok(self, event=None):
        """Handle OK button click"""
        pin = self.pin_var.get()
        
        # Validate PIN format
        if not self.validate_pin_format(pin):
            self.status_label.config(text="PIN must be exactly 6 digits")
            return
        
        # Check PIN
        if self.verify_pin(pin):
            self.dialog.destroy()
        else:
            self.attempts += 1
            if self.attempts >= self.max_attempts:
                messagebox.showerror(
                    "Access Denied",
                    "Maximum attempts exceeded. Application will close."
                )
                self.parent.quit()
                self.parent.destroy()
            else:
                remaining = self.max_attempts - self.attempts
                self.status_label.config(
                    text=f"Incorrect PIN. {remaining} attempts remaining."
                )
                self.pin_var.set("")
                self.pin_entry.focus()
    
    def on_cancel(self):
        """Handle Cancel button click"""
        self.parent.quit()
        self.parent.destroy()
    
    def validate_pin_format(self, pin):
        """Validate that PIN is exactly 6 digits"""
        return len(pin) == 6 and pin.isdigit()
    
    def verify_pin(self, pin):
        """Verify the entered PIN"""
        # Hash the entered PIN
        pin_hash = hashlib.sha256(pin.encode()).hexdigest()
        
        # Get stored PIN hash
        stored_hash = PINManager.get_pin_hash()
        
        # Check against stored hash
        return pin_hash == stored_hash

def show_pin_dialog(root):
    """Show the PIN dialog and return True if PIN is correct"""
    try:
        dialog = PINEntryDialog(root)
        # If we get here, the dialog was closed properly
        return True
    except Exception as e:
        print(f"Error in PIN dialog: {e}")
        return False

def change_pin(current_pin, new_pin):
    """Change the application PIN"""
    # Verify current PIN
    current_hash = hashlib.sha256(current_pin.encode()).hexdigest()
    stored_hash = PINManager.get_pin_hash()
    
    if current_hash != stored_hash:
        return False, "Current PIN is incorrect."
    
    # Validate new PIN format
    if len(new_pin) != 6 or not new_pin.isdigit():
        return False, "New PIN must be exactly 6 digits."
    
    # Hash and store new PIN
    new_hash = hashlib.sha256(new_pin.encode()).hexdigest()
    if PINManager.update_pin_hash(new_hash):
        return True, "PIN changed successfully."
    else:
        return False, "Failed to update PIN. Please try again."
