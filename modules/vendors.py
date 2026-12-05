import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection

class VendorManagementFrame(ttk.Frame):
    def __init__(self, parent, styles=None, main_app=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        # Store reference to the main application
        self.main_app = main_app
        
        # Create UI instead of widgets
        self.create_ui()
        self.load_vendors()
    
    def bind_mousewheel(self, canvas):
        """Bind mousewheel events for scrolling"""
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _bind_to_mousewheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def _unbind_from_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")
        
        canvas.bind("<Enter>", _bind_to_mousewheel)
        canvas.bind("<Leave>", _unbind_from_mousewheel)
    
    def create_ui(self):
        # Create a main frame without scrollable canvas for the entire module
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Header with reduced padding
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=10, pady=5)  # Reduced padding
        
        if self.styles:
            header_label = ttk.Label(header_frame, text="Vendor Management", style="H2.TLabel")
        else:
            header_label = ttk.Label(header_frame, text="Vendor Management", font=("Arial", 14, "bold"))
        header_label.pack(side=tk.LEFT)
        
        # Add New button with reduced padding
        if self.styles:
            add_btn = ttk.Button(header_frame, text="Add New Vendor", style="Primary.TButton", command=self.open_add_dialog)
            refresh_btn = ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_data)
        else:
            add_btn = ttk.Button(header_frame, text="Add New Vendor", style="Accent.TButton", command=self.open_add_dialog)
            refresh_btn = ttk.Button(header_frame, text="Refresh", style="Accent.TButton", command=self.refresh_data)
        add_btn.pack(side=tk.RIGHT, padx=5, pady=5)  # Reduced padding
        refresh_btn.pack(side=tk.RIGHT, padx=5, pady=5)  # Reduced padding
        
        # Search with reduced padding
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, padx=10, pady=5)  # Reduced padding
        
        ttk.Label(search_frame, text="Search:", font=("Arial", 13)).pack(side=tk.LEFT)  # Larger font
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, font=("Arial", 13), width=35)  # Larger font and width
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0), ipady=5)  # Increased internal padding
        
        # Treeview for vendors with full-screen layout
        tree_frame = ttk.Frame(main_frame, relief="solid", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)  # Full expansion
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview with full-screen layout and visible borders
        self.tree = ttk.Treeview(tree_frame, 
                                columns=('ID', 'Name', 'Contact Person', 'Phone', 'Email', 'Address'),
                                show='headings',
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set,
                                selectmode='browse')  # Enable gridlines simulation
        
        # Define headings
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Contact Person', text='Contact Person')
        self.tree.heading('Phone', text='Phone')
        self.tree.heading('Email', text='Email')
        self.tree.heading('Address', text='Address')
        
        # Define column widths to utilize full space with center alignment for specific columns
        self.tree.column('ID', width=50, minwidth=50)
        self.tree.column('Name', width=150, minwidth=100)
        self.tree.column('Contact Person', width=150, minwidth=120, anchor='center')
        self.tree.column('Phone', width=120, minwidth=100, anchor='center')
        self.tree.column('Email', width=200, minwidth=150)
        self.tree.column('Address', width=300, minwidth=200)
        
        # Pack treeview to fill available space
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        v_scrollbar.config(command=self.tree.yview)
        h_scrollbar.config(command=self.tree.xview)
        
        # Bind double-click event for editing
        self.tree.bind('<Double-1>', self.on_item_double_click)
    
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
    
    def open_add_dialog(self):
        """Open dialog to add a new vendor"""
        self.add_dialog = tk.Toplevel(self)
        self.add_dialog.title("Add New Vendor")
        # Set dialog to maximized window
        self.add_dialog.state('zoomed')  # Maximize the window
        # self.add_dialog.transient(self)
        self.add_dialog.grab_set()
        
        # Create a canvas and scrollbar for the dialog
        canvas = tk.Canvas(self.add_dialog)
        scrollbar = ttk.Scrollbar(self.add_dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form fields in the scrollable frame
        ttk.Label(scrollable_frame, text="Vendor Name:", font=("Arial", 16, "bold")).pack(pady=(35, 15), padx=35, anchor="w")
        self.add_name_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.add_name_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        
        ttk.Label(scrollable_frame, text="Contact Person:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.add_contact_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.add_contact_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        
        ttk.Label(scrollable_frame, text="Phone:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.add_phone_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.add_phone_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        
        ttk.Label(scrollable_frame, text="Email:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.add_email_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.add_email_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        
        ttk.Label(scrollable_frame, text="Address:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.add_address_entry = tk.Text(scrollable_frame, height=6, font=("Arial", 14))  # Reduced height but larger font
        self.add_address_entry.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 25))
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=35, pady=(0, 35))
        
        if self.styles:
            ttk.Button(button_frame, text="Save", style="Primary.TButton", command=self.add_vendor).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Secondary.TButton", command=self.add_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
        else:
            ttk.Button(button_frame, text="Save", style="Accent.TButton", command=self.add_vendor).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Accent.TButton", command=self.add_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
    
    def add_vendor(self):
        """Add a new vendor to the database"""
        name = self.add_name_entry.get().strip()
        contact_person = self.add_contact_entry.get().strip() or None
        phone = self.add_phone_entry.get().strip() or None
        email = self.add_email_entry.get().strip() or None
        address = self.add_address_entry.get(1.0, tk.END).strip() or None
        
        if not name:
            messagebox.showerror("Error", "Vendor name is required!")
            return
        
        conn = get_db_connection()
        try:
            conn.execute("""
                INSERT INTO vendors (vendor_name, contact_person, phone, email, address) 
                VALUES (?, ?, ?, ?, ?)
            """, (name, contact_person, phone, email, address))
            conn.commit()
            messagebox.showinfo("Success", "Vendor added successfully!")
            self.add_dialog.destroy()
            self.load_vendors()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add vendor: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after add operation
            if hasattr(self, 'add_dialog'):
                self.add_dialog.focus_set()
    
    def on_item_double_click(self, event):
        """Handle double-click on a vendor to edit it"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            self.open_edit_dialog(values[0], values[1], values[2], values[3], values[4], values[5])  # id, name, contact, phone, email, address
    
    def open_edit_dialog(self, vendor_id, name, contact_person, phone, email, address):
        """Open dialog to edit an existing vendor"""
        self.edit_dialog = tk.Toplevel(self)
        self.edit_dialog.title("Edit Vendor")
        # Set dialog to maximized window
        self.edit_dialog.state('zoomed')  # Maximize the window
        # self.edit_dialog.transient(self)
        self.edit_dialog.grab_set()
        
        # Store vendor ID
        self.edit_vendor_id = vendor_id
        
        # Create a canvas and scrollbar for the dialog
        canvas = tk.Canvas(self.edit_dialog)
        scrollbar = ttk.Scrollbar(self.edit_dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form fields in the scrollable frame
        ttk.Label(scrollable_frame, text="Vendor Name:", font=("Arial", 16, "bold")).pack(pady=(35, 15), padx=35, anchor="w")
        self.edit_name_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.edit_name_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        self.edit_name_entry.insert(0, name)
        
        ttk.Label(scrollable_frame, text="Contact Person:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.edit_contact_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.edit_contact_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        self.edit_contact_entry.insert(0, contact_person)
        
        ttk.Label(scrollable_frame, text="Phone:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.edit_phone_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.edit_phone_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        self.edit_phone_entry.insert(0, phone)
        
        ttk.Label(scrollable_frame, text="Email:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.edit_email_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.edit_email_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        self.edit_email_entry.insert(0, email)
        
        ttk.Label(scrollable_frame, text="Address:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.edit_address_entry = tk.Text(scrollable_frame, height=6, font=("Arial", 14))  # Reduced height but larger font
        self.edit_address_entry.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 25))
        self.edit_address_entry.insert(1.0, address)
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=35, pady=(0, 35))
        
        if self.styles:
            ttk.Button(button_frame, text="Update", style="Primary.TButton", command=self.update_vendor).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Delete", style="Danger.TButton", command=self.delete_vendor).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Secondary.TButton", command=self.edit_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
        else:
            ttk.Button(button_frame, text="Update", style="Accent.TButton", command=self.update_vendor).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Delete", style="Accent.TButton", command=self.delete_vendor).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Accent.TButton", command=self.edit_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
    
    def update_vendor(self):
        """Update an existing vendor in the database"""
        name = self.edit_name_entry.get().strip()
        contact_person = self.edit_contact_entry.get().strip() or None
        phone = self.edit_phone_entry.get().strip() or None
        email = self.edit_email_entry.get().strip() or None
        address = self.edit_address_entry.get(1.0, tk.END).strip() or None
        
        if not name:
            messagebox.showerror("Error", "Vendor name is required!")
            return
        
        conn = get_db_connection()
        try:
            conn.execute("""
                UPDATE vendors 
                SET vendor_name=?, contact_person=?, phone=?, email=?, address=? 
                WHERE id=?
            """, (name, contact_person, phone, email, address, self.edit_vendor_id))
            conn.commit()
            messagebox.showinfo("Success", "Vendor updated successfully!")
            self.edit_dialog.destroy()
            self.load_vendors()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update vendor: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after update operation
            if hasattr(self, 'edit_dialog'):
                self.edit_dialog.focus_set()
    
    def delete_vendor(self):
        """Delete a vendor from the database"""
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this vendor? This action cannot be undone.")
        if result:
            conn = get_db_connection()
            try:
                # Enable foreign key constraints
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Check if vendor is used in any transactions
                count = conn.execute("SELECT COUNT(*) FROM transactions WHERE party_id=? AND transaction_type='IN'", (self.edit_vendor_id,)).fetchone()[0]
                if count > 0:
                    # Ask for confirmation to delete all related transactions
                    confirm = messagebox.askyesno("Confirm Cascading Delete", f"This vendor is used in {count} transactions. Deleting this vendor will also delete all these transactions. Continue?")
                    if not confirm:
                        return
                    
                    # Delete all related transactions
                    conn.execute("DELETE FROM transactions WHERE party_id=? AND transaction_type='IN'", (self.edit_vendor_id,))
                
                conn.execute("DELETE FROM vendors WHERE id=?", (self.edit_vendor_id,))
                
                # Clean up unused production lines
                self.cleanup_unused_production_lines(conn)
                
                conn.commit()
                messagebox.showinfo("Success", "Vendor deleted successfully!")
                self.edit_dialog.destroy()
                self.load_vendors()
                
                # Refresh related modules
                self.refresh_related_modules()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete vendor: {str(e)}")
            finally:
                conn.close()
    
    def refresh_related_modules(self):
        """Refresh related modules after vendor deletion"""
        # Try to refresh check-in and reports modules if they exist
        try:
            if self.main_app and hasattr(self.main_app, 'frames'):
                # Refresh check-in module
                checkin_frame = self.main_app.frames.get('checkin')
                if checkin_frame and hasattr(checkin_frame, 'refresh_data'):
                    checkin_frame.refresh_data()
                
                # Refresh reports module
                reports_frame = self.main_app.frames.get('reports')
                if reports_frame and hasattr(reports_frame, 'refresh_data'):
                    reports_frame.refresh_data()
        except Exception as e:
            print(f"Warning: Could not refresh related modules: {e}")
    
    def cleanup_unused_production_lines(self, conn):
        """Clean up production lines that are no longer referenced by any transactions"""
        try:
            # Find and delete production lines that are not referenced in any transactions
            unused_lines = conn.execute("""
                SELECT pl.id 
                FROM production_lines pl 
                LEFT JOIN transactions t ON pl.id = t.party_id AND t.transaction_type = 'OUT'
                WHERE t.party_id IS NULL
            """).fetchall()
            
            if unused_lines:
                line_ids = [line[0] for line in unused_lines]
                placeholders = ','.join('?' * len(line_ids))
                conn.execute(f"DELETE FROM production_lines WHERE id IN ({placeholders})", line_ids)
        except Exception as e:
            # Log the error but don't stop the main operation
            print(f"Warning: Failed to clean up unused production lines: {str(e)}")
    
    def load_vendors(self):
        """Load vendors from database into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            vendors = conn.execute("SELECT id, vendor_name, contact_person, phone, email, address FROM vendors ORDER BY vendor_name").fetchall()
            for vendor in vendors:
                # Convert None values to empty strings for display
                display_values = [vendor[0], vendor[1], vendor[2] or "", vendor[3] or "", vendor[4] or "", vendor[5] or ""]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def on_search_change(self, *args):
        """Filter vendors based on search term"""
        search_term = self.search_var.get().lower()
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            if search_term:
                vendors = conn.execute("""
                    SELECT id, vendor_name, contact_person, phone, email, address
                    FROM vendors 
                    WHERE vendor_name LIKE ? OR contact_person LIKE ? OR phone LIKE ? OR email LIKE ?
                    ORDER BY vendor_name
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%")).fetchall()
            else:
                vendors = conn.execute("SELECT id, vendor_name, contact_person, phone, email, address FROM vendors ORDER BY vendor_name").fetchall()
            
            for vendor in vendors:
                # Convert None values to empty strings for display
                display_values = [vendor[0], vendor[1], vendor[2] or "", vendor[3] or "", vendor[4] or "", vendor[5] or ""]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def refresh_data(self):
        self.load_vendors()