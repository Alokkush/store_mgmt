import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection

class ProductionLineManagementFrame(ttk.Frame):
    def __init__(self, parent, styles=None, main_app=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        # Store reference to the main application
        self.main_app = main_app
        
        # Create UI instead of widgets
        self.create_ui()
        self.load_production_lines()
    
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
            header_label = ttk.Label(header_frame, text="Production Line Management", style="H2.TLabel")
        else:
            header_label = ttk.Label(header_frame, text="Production Line Management", font=("Arial", 14, "bold"))
        header_label.pack(side=tk.LEFT)
        
        # Add New button with reduced padding
        if self.styles:
            add_btn = ttk.Button(header_frame, text="Add New Line", style="Primary.TButton", command=self.open_add_dialog)
            refresh_btn = ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_data)
        else:
            add_btn = ttk.Button(header_frame, text="Add New Line", style="Accent.TButton", command=self.open_add_dialog)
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
        
        # Treeview for production lines with full-screen layout
        tree_frame = ttk.Frame(main_frame, relief="solid", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)  # Full expansion
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview with full-screen layout and visible borders
        self.tree = ttk.Treeview(tree_frame, 
                                columns=('ID', 'Name', 'Description'),
                                show='headings',
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set,
                                selectmode='browse')  # Enable gridlines simulation
        
        # Define headings
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Description', text='Description')
        
        # Define column widths to utilize full space
        self.tree.column('ID', width=50, minwidth=50)
        self.tree.column('Name', width=200, minwidth=150)
        self.tree.column('Description', width=400, minwidth=300)
        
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
        """Open dialog to add a new production line"""
        self.add_dialog = tk.Toplevel(self)
        self.add_dialog.title("Add New Production Line")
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
        ttk.Label(scrollable_frame, text="Line Name:", font=("Arial", 16, "bold")).pack(pady=(35, 15), padx=35, anchor="w")
        self.add_name_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.add_name_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        
        ttk.Label(scrollable_frame, text="Description:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.add_description_entry = tk.Text(scrollable_frame, height=6, font=("Arial", 14))  # Reduced height but larger font
        self.add_description_entry.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 25))
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=35, pady=(0, 35))
        
        if self.styles:
            ttk.Button(button_frame, text="Save", style="Primary.TButton", command=self.add_production_line).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Secondary.TButton", command=self.add_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
        else:
            ttk.Button(button_frame, text="Save", style="Accent.TButton", command=self.add_production_line).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Accent.TButton", command=self.add_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
    
    def add_production_line(self):
        """Add a new production line to the database"""
        name = self.add_name_entry.get().strip()
        description = self.add_description_entry.get(1.0, tk.END).strip() or None
        
        if not name:
            messagebox.showerror("Error", "Line name is required!")
            return
        
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO production_lines (line_name, description) VALUES (?, ?)", 
                        (name, description))
            conn.commit()
            messagebox.showinfo("Success", "Production line added successfully!")
            self.add_dialog.destroy()
            self.load_production_lines()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add production line: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after add operation
            if hasattr(self, 'add_dialog'):
                self.add_dialog.focus_set()
    
    def on_item_double_click(self, event):
        """Handle double-click on a production line to edit it"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            self.open_edit_dialog(values[0], values[1], values[2])  # id, name, description
    
    def open_edit_dialog(self, line_id, name, description):
        """Open dialog to edit an existing production line"""
        self.edit_dialog = tk.Toplevel(self)
        self.edit_dialog.title("Edit Production Line")
        # Set dialog to maximized window
        self.edit_dialog.state('zoomed')  # Maximize the window
        # self.edit_dialog.transient(self)
        self.edit_dialog.grab_set()
        
        # Store line ID
        self.edit_line_id = line_id
        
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
        ttk.Label(scrollable_frame, text="Line Name:", font=("Arial", 16, "bold")).pack(pady=(35, 15), padx=35, anchor="w")
        self.edit_name_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.edit_name_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        self.edit_name_entry.insert(0, name)
        
        ttk.Label(scrollable_frame, text="Description:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w", pady=(0, 10))
        self.edit_description_entry = tk.Text(scrollable_frame, height=6, font=("Arial", 14))  # Reduced height but larger font
        self.edit_description_entry.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 25))
        self.edit_description_entry.insert(1.0, description)
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=35, pady=(0, 35))
        
        if self.styles:
            ttk.Button(button_frame, text="Update", style="Primary.TButton", command=self.update_production_line).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Delete", style="Danger.TButton", command=self.delete_production_line).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Secondary.TButton", command=self.edit_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
        else:
            ttk.Button(button_frame, text="Update", style="Accent.TButton", command=self.update_production_line).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Delete", style="Accent.TButton", command=self.delete_production_line).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Accent.TButton", command=self.edit_dialog.destroy).pack(side=tk.LEFT, padx=15, pady=15)
    
    def update_production_line(self):
        """Update an existing production line in the database"""
        name = self.edit_name_entry.get().strip()
        description = self.edit_description_entry.get(1.0, tk.END).strip() or None
        
        if not name:
            messagebox.showerror("Error", "Line name is required!")
            return
        
        conn = get_db_connection()
        try:
            conn.execute("UPDATE production_lines SET line_name=?, description=? WHERE id=?", 
                        (name, description, self.edit_line_id))
            conn.commit()
            messagebox.showinfo("Success", "Production line updated successfully!")
            self.edit_dialog.destroy()
            self.load_production_lines()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update production line: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after update operation
            if hasattr(self, 'edit_dialog'):
                self.edit_dialog.focus_set()
    
    def delete_production_line(self):
        """Delete a production line from the database"""
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this production line? This action cannot be undone.")
        if result:
            conn = get_db_connection()
            try:
                # Enable foreign key constraints
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Check if line is used in any transactions
                count = conn.execute("SELECT COUNT(*) FROM transactions WHERE party_id=? AND transaction_type='OUT'", (self.edit_line_id,)).fetchone()[0]
                if count > 0:
                    # Ask for confirmation to delete all related transactions
                    confirm = messagebox.askyesno("Confirm Cascading Delete", f"This production line is used in {count} transactions. Deleting this line will also delete all these transactions. Continue?")
                    if not confirm:
                        return
                    
                    # Delete all related transactions
                    conn.execute("DELETE FROM transactions WHERE party_id=? AND transaction_type='OUT'", (self.edit_line_id,))
                
                conn.execute("DELETE FROM production_lines WHERE id=?", (self.edit_line_id,))
                
                # Clean up unused vendors
                self.cleanup_unused_vendors(conn)
                
                conn.commit()
                messagebox.showinfo("Success", "Production line deleted successfully!")
                self.edit_dialog.destroy()
                self.load_production_lines()
                
                # Refresh related modules
                self.refresh_related_modules()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete production line: {str(e)}")
            finally:
                conn.close()
    
    def refresh_related_modules(self):
        """Refresh related modules after production line deletion"""
        # Try to refresh check-out and reports modules if they exist
        try:
            if self.main_app and hasattr(self.main_app, 'frames'):
                # Refresh check-out module
                checkout_frame = self.main_app.frames.get('checkout')
                if checkout_frame and hasattr(checkout_frame, 'refresh_data'):
                    checkout_frame.refresh_data()
                
                # Refresh reports module
                reports_frame = self.main_app.frames.get('reports')
                if reports_frame and hasattr(reports_frame, 'refresh_data'):
                    reports_frame.refresh_data()
        except Exception as e:
            print(f"Warning: Could not refresh related modules: {e}")
    
    def cleanup_unused_vendors(self, conn):
        """Clean up vendors that are no longer referenced by any transactions"""
        try:
            # Find and delete vendors that are not referenced in any transactions
            unused_vendors = conn.execute("""
                SELECT v.id 
                FROM vendors v 
                LEFT JOIN transactions t ON v.id = t.party_id AND t.transaction_type = 'IN'
                WHERE t.party_id IS NULL
            """).fetchall()
            
            if unused_vendors:
                vendor_ids = [vendor[0] for vendor in unused_vendors]
                placeholders = ','.join('?' * len(vendor_ids))
                conn.execute(f"DELETE FROM vendors WHERE id IN ({placeholders})", vendor_ids)
        except Exception as e:
            # Log the error but don't stop the main operation
            print(f"Warning: Failed to clean up unused vendors: {str(e)}")
    
    def load_production_lines(self):
        """Load production lines from database into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            lines = conn.execute("SELECT id, line_name, description FROM production_lines ORDER BY line_name").fetchall()
            for line in lines:
                # Convert None values to empty strings for display
                display_values = list(line[:2]) + [str(val) if val is not None else "" for val in line[2:]]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def on_search_change(self, *args):
        """Filter production lines based on search term"""
        search_term = self.search_var.get().lower()
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            if search_term:
                lines = conn.execute("""
                    SELECT id, line_name, description 
                    FROM production_lines 
                    WHERE line_name LIKE ? OR description LIKE ?
                    ORDER BY line_name
                """, (f"%{search_term}%", f"%{search_term}%")).fetchall()
            else:
                lines = conn.execute("SELECT id, line_name, description FROM production_lines ORDER BY line_name").fetchall()
            
            for line in lines:
                # Convert None values to empty strings for display
                display_values = list(line[:2]) + [str(val) if val is not None else "" for val in line[2:]]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def refresh_data(self):
        self.load_production_lines()