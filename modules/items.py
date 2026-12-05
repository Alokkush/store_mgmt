import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection, get_all_categories

class ItemManagementFrame(ttk.Frame):
    def __init__(self, parent, styles=None, main_app=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        # Store reference to the main application
        self.main_app = main_app
        
        self.categories = []
        self.load_data()
        
        # Initialize canvas references for mouse wheel cleanup
        self.add_canvas = None
        self.edit_canvas = None
        
        # Create widgets
        self.create_ui()
        self.load_items()
    
    def load_data(self):
        """Load categories from database"""
        self.categories = get_all_categories()
    
    def create_ui(self):
        # Create a main frame without scrollable canvas for the entire module
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Header with reduced padding
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=10, pady=5)  # Reduced padding
        
        if self.styles:
            header_label = ttk.Label(header_frame, text="Item Management", style="H2.TLabel")
        else:
            header_label = ttk.Label(header_frame, text="Item Management", font=("Arial", 14, "bold"))
        header_label.pack(side=tk.LEFT)
        
        # Add New button with reduced padding
        if self.styles:
            add_btn = ttk.Button(header_frame, text="Add New Item", style="Primary.TButton", command=self.open_add_dialog)
            refresh_btn = ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_data)
        else:
            add_btn = ttk.Button(header_frame, text="Add New Item", style="Accent.TButton", command=self.open_add_dialog)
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
        
        # Treeview for items with full-screen layout
        tree_frame = ttk.Frame(main_frame, relief="solid", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)  # Full expansion
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview with full-screen layout and visible borders
        self.tree = ttk.Treeview(tree_frame, 
                                columns=('ID', 'Name', 'Category', 'Unit', 'Min Stock', 'Max Stock', 'Description'),
                                show='headings',
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set,
                                selectmode='browse')  # Enable gridlines simulation
        
        # Define headings
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Unit', text='Unit')
        self.tree.heading('Min Stock', text='Min Stock')
        self.tree.heading('Max Stock', text='Max Stock')
        self.tree.heading('Description', text='Description')
        
        # Define column widths to utilize full space with center alignment for specific columns
        self.tree.column('ID', width=50, minwidth=50)
        self.tree.column('Name', width=150, minwidth=120)
        self.tree.column('Category', width=120, minwidth=100)
        self.tree.column('Unit', width=60, minwidth=50, anchor='center')
        self.tree.column('Min Stock', width=80, minwidth=60, anchor='center')
        self.tree.column('Max Stock', width=80, minwidth=60, anchor='center')
        self.tree.column('Description', width=250, minwidth=200)
        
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
        """Open dialog to add a new item"""
        self.add_dialog = tk.Toplevel(self)
        self.add_dialog.title("Add New Item")
        # Set dialog to maximized window
        self.add_dialog.state('zoomed')  # Maximize the window
        # self.add_dialog.transient(self.master)  # Make dialog transient to parent window
        # Remove grab_set to avoid focus issues
        # self.add_dialog.grab_set()
        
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
        
        # Add mouse wheel scrolling support
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form fields in the scrollable frame
        ttk.Label(scrollable_frame, text="Item Name:", font=("Arial", 16, "bold")).pack(pady=(35, 15), padx=35, anchor="w")
        self.add_name_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.add_name_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        
        ttk.Label(scrollable_frame, text="Category:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w")
        self.add_category_var = tk.StringVar(value="")  # Default to empty
        category_frame = ttk.Frame(scrollable_frame)
        category_frame.pack(fill=tk.X, padx=35, pady=(0, 25))
        
        # Create radio buttons for categories in a grid layout with larger size
        category_names = [cat[1] for cat in self.categories]  # Extract category names
        for i, category_name in enumerate(category_names):
            row = i // 3
            col = i % 3
            rb = ttk.Radiobutton(category_frame, text=category_name, variable=self.add_category_var, value=category_name, 
                               style="TRadiobutton")  # Use default style which has larger font
            rb.grid(row=row, column=col, sticky=tk.W, padx=(0, 40), pady=(0, 30))
        
        # Set initial value if categories exist
        if category_names:
            self.add_category_var.set(category_names[0])
        
        # Unit selection with radio buttons
        ttk.Label(scrollable_frame, text="Unit:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w")
        self.add_unit_var = tk.StringVar(value="")  # Default to empty
        unit_frame = ttk.Frame(scrollable_frame)
        unit_frame.pack(fill=tk.X, padx=35, pady=(0, 25))
        
        # Define unit options
        unit_options = [
            ("kg (kilograms)", "kg"),
            ("nos (number of pieces)", "nos"),
            ("litre (liters)", "litre"),
            ("feet (feet)", "feet"),
            ("meters (meters)", "meters")
        ]
        
        # Create radio buttons in a grid layout with larger size
        for i, (text, value) in enumerate(unit_options):
            row = i // 3
            col = i % 3
            rb = ttk.Radiobutton(unit_frame, text=text, variable=self.add_unit_var, value=value)  # Use default style which has larger font
            rb.grid(row=row, column=col, sticky=tk.W, padx=(0, 40), pady=(0, 30))
        
        # Min/Max stock fields
        stock_frame = ttk.Frame(scrollable_frame)
        stock_frame.pack(fill=tk.X, padx=35, pady=(0, 25))
        
        ttk.Label(stock_frame, text="Min Stock:", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 25))
        self.add_min_stock_entry = ttk.Entry(stock_frame, font=("Arial", 14), width=18)
        self.add_min_stock_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 35), ipady=8)
        
        ttk.Label(stock_frame, text="Max Stock:", font=("Arial", 14, "bold")).grid(row=0, column=2, sticky=tk.W, padx=(0, 25))
        self.add_max_stock_entry = ttk.Entry(stock_frame, font=("Arial", 14), width=18)
        self.add_max_stock_entry.grid(row=0, column=3, sticky=tk.W, ipady=8)
        
        ttk.Label(scrollable_frame, text="Description:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w")
        self.add_description_entry = tk.Text(scrollable_frame, height=6, font=("Arial", 14))
        self.add_description_entry.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 25))
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=35, pady=(0, 35))
        
        if self.styles:
            ttk.Button(button_frame, text="Save", style="Primary.TButton", command=self.add_item).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Secondary.TButton", command=self.cleanup_add_dialog).pack(side=tk.LEFT, padx=15, pady=15)
        else:
            ttk.Button(button_frame, text="Save", style="Accent.TButton", command=self.add_item).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Accent.TButton", command=self.cleanup_add_dialog).pack(side=tk.LEFT, padx=15, pady=15)

    def open_edit_dialog(self, item_id, name, category_id, unit, min_stock, max_stock, description):
        """Open dialog to edit an existing item"""
        self.edit_dialog = tk.Toplevel(self)
        self.edit_dialog.title("Edit Item")
        # Set dialog to maximized window
        self.edit_dialog.state('zoomed')  # Maximize the window
        # self.edit_dialog.transient(self)
        # Remove grab_set to avoid focus issues
        # self.edit_dialog.grab_set()
        
        # Store item ID
        self.edit_item_id = item_id
        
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
        
        # Add mouse wheel scrolling support
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form fields in the scrollable frame
        ttk.Label(scrollable_frame, text="Item Name:", font=("Arial", 16, "bold")).pack(pady=(35, 15), padx=35, anchor="w")
        self.edit_name_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)
        self.edit_name_entry.pack(fill=tk.X, padx=35, pady=(0, 25), ipady=10)
        self.edit_name_entry.insert(0, name)
        
        ttk.Label(scrollable_frame, text="Category:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w")
        self.edit_category_var = tk.StringVar(value="")  # Default to empty
        category_frame = ttk.Frame(scrollable_frame)
        category_frame.pack(fill=tk.X, padx=35, pady=(0, 25))
        
        # Create radio buttons for categories in a grid layout with larger size
        category_names = [cat[1] for cat in self.categories]  # Extract category names
        for i, category_name in enumerate(category_names):
            row = i // 3
            col = i % 3
            rb = ttk.Radiobutton(category_frame, text=category_name, variable=self.edit_category_var, value=category_name, 
                               style="TRadiobutton")  # Use default style which has larger font
            rb.grid(row=row, column=col, sticky=tk.W, padx=(0, 40), pady=(0, 30))
        
        # Set current category
        for cat in self.categories:
            if cat[0] == category_id:
                self.edit_category_var.set(cat[1])
                break
        
        # Unit selection with radio buttons
        ttk.Label(scrollable_frame, text="Unit:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w")
        self.edit_unit_var = tk.StringVar(value=unit if unit else "")
        unit_frame = ttk.Frame(scrollable_frame)
        unit_frame.pack(fill=tk.X, padx=35, pady=(0, 25))
        
        # Define unit options
        unit_options = [
            ("kg (kilograms)", "kg"),
            ("nos (number of pieces)", "nos"),
            ("litre (liters)", "litre"),
            ("feet (feet)", "feet"),
            ("meters (meters)", "meters")
        ]
        
        # Create radio buttons in a grid layout with larger size
        for i, (text, value) in enumerate(unit_options):
            row = i // 3
            col = i % 3
            rb = ttk.Radiobutton(unit_frame, text=text, variable=self.edit_unit_var, value=value)  # Use default style which has larger font
            rb.grid(row=row, column=col, sticky=tk.W, padx=(0, 40), pady=(0, 30))
        
        # Min/Max stock fields
        stock_frame = ttk.Frame(scrollable_frame)
        stock_frame.pack(fill=tk.X, padx=35, pady=(0, 25))
        
        ttk.Label(stock_frame, text="Min Stock:", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 25))
        self.edit_min_stock_entry = ttk.Entry(stock_frame, font=("Arial", 14), width=18)
        self.edit_min_stock_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 35), ipady=8)
        self.edit_min_stock_entry.insert(0, str(min_stock))
        
        ttk.Label(stock_frame, text="Max Stock:", font=("Arial", 14, "bold")).grid(row=0, column=2, sticky=tk.W, padx=(0, 25))
        self.edit_max_stock_entry = ttk.Entry(stock_frame, font=("Arial", 14), width=18)
        self.edit_max_stock_entry.grid(row=0, column=3, sticky=tk.W, ipady=8)
        self.edit_max_stock_entry.insert(0, str(max_stock))
        
        ttk.Label(scrollable_frame, text="Description:", font=("Arial", 16, "bold")).pack(padx=35, anchor="w")
        self.edit_description_entry = tk.Text(scrollable_frame, height=6, font=("Arial", 14))
        self.edit_description_entry.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 25))
        self.edit_description_entry.insert(1.0, description)
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=35, pady=(0, 35))
        
        if self.styles:
            ttk.Button(button_frame, text="Update", style="Primary.TButton", command=self.update_item).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Delete", style="Danger.TButton", command=self.delete_item).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Secondary.TButton", command=self.cleanup_edit_dialog).pack(side=tk.LEFT, padx=15, pady=15)
        else:
            ttk.Button(button_frame, text="Update", style="Accent.TButton", command=self.update_item).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Delete", style="Accent.TButton", command=self.delete_item).pack(side=tk.LEFT, padx=15, pady=15)
            ttk.Button(button_frame, text="Cancel", style="Accent.TButton", command=self.cleanup_edit_dialog).pack(side=tk.LEFT, padx=15, pady=15)
    
    def add_item(self):
        """Add a new item to the database"""
        name = self.add_name_entry.get().strip()
        category_name = self.add_category_var.get().strip()
        unit = self.add_unit_var.get().strip() or None
        min_stock = self.add_min_stock_entry.get().strip() or "0"
        max_stock = self.add_max_stock_entry.get().strip() or "0"
        description = self.add_description_entry.get(1.0, tk.END).strip() or None
        
        if not name:
            messagebox.showerror("Error", "Item name is required!")
            return
        
        if not category_name:
            messagebox.showerror("Error", "Category is required!")
            return
        
        # Validate min/max stock values
        try:
            min_stock = float(min_stock) if min_stock else 0.0
            max_stock = float(max_stock) if max_stock else 0.0
        except ValueError:
            messagebox.showerror("Error", "Min/Max stock values must be valid numbers!")
            return
        
        # Find category ID
        category_id = None
        for cat in self.categories:
            if cat[1] == category_name:  # Match by name
                category_id = cat[0]
                break
        
        if category_id is None:
            messagebox.showerror("Error", "Invalid category selected!")
            return
        
        conn = get_db_connection()
        try:
            conn.execute("""
                INSERT INTO items (item_name, category_id, unit, min_stock, max_stock, description) 
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, category_id, unit, min_stock, max_stock, description))
            conn.commit()
            messagebox.showinfo("Success", "Item added successfully!")
            self.cleanup_add_dialog()
            self.load_items()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add item: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after add operation
            if hasattr(self, 'add_dialog'):
                self.add_dialog.focus_set()
            
        def cleanup_add_dialog(self):
            """Clean up the add dialog and unbind mouse wheel events"""
            try:
                # Unbind mouse wheel events to prevent memory leaks
                if hasattr(self, 'add_dialog'):
                    canvas = self.add_dialog.winfo_children()[0]  # Get the canvas
                    if isinstance(canvas, tk.Canvas):
                        canvas.unbind_all("<MouseWheel>")
                self.add_dialog.destroy()
            except:
                # Fallback if there are any issues with cleanup
                try:
                    self.add_dialog.destroy()
                except:
                    pass
    
    def on_item_double_click(self, event):
        """Handle double-click on an item to edit it"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            # Find category ID by name
            category_id = None
            for cat in self.categories:
                if cat[1] == values[2]:  # Match by name
                    category_id = cat[0]
                    break
            self.open_edit_dialog(values[0], values[1], category_id, values[3], values[4], values[5], values[6])  # id, name, category_id, unit, min_stock, max_stock, description
    
    def update_item(self):
        """Update an existing item in the database"""
        name = self.edit_name_entry.get().strip()
        category_name = self.edit_category_var.get().strip()
        unit = self.edit_unit_var.get().strip() or None
        min_stock = self.edit_min_stock_entry.get().strip() or "0"
        max_stock = self.edit_max_stock_entry.get().strip() or "0"
        description = self.edit_description_entry.get(1.0, tk.END).strip() or None
        
        if not name:
            messagebox.showerror("Error", "Item name is required!")
            return
        
        if not category_name:
            messagebox.showerror("Error", "Category is required!")
            return
        
        # Validate min/max stock values
        try:
            min_stock = float(min_stock) if min_stock else 0.0
            max_stock = float(max_stock) if max_stock else 0.0
        except ValueError:
            messagebox.showerror("Error", "Min/Max stock values must be valid numbers!")
            return
        
        # Find category ID
        category_id = None
        for cat in self.categories:
            if cat[1] == category_name:  # Match by name
                category_id = cat[0]
                break
        
        if category_id is None:
            messagebox.showerror("Error", "Invalid category selected!")
            return
        
        conn = get_db_connection()
        try:
            conn.execute("""
                UPDATE items 
                SET item_name=?, category_id=?, unit=?, min_stock=?, max_stock=?, description=? 
                WHERE id=?
            """, (name, category_id, unit, min_stock, max_stock, description, self.edit_item_id))
            conn.commit()
            messagebox.showinfo("Success", "Item updated successfully!")
            self.cleanup_edit_dialog()
            self.load_items()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update item: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after update operation
            if hasattr(self, 'edit_dialog'):
                self.edit_dialog.focus_set()
            
        def cleanup_edit_dialog(self):
            """Clean up the edit dialog and unbind mouse wheel events"""
            try:
                # Unbind mouse wheel events to prevent memory leaks
                if hasattr(self, 'edit_dialog'):
                    canvas = self.edit_dialog.winfo_children()[0]  # Get the canvas
                    if isinstance(canvas, tk.Canvas):
                        canvas.unbind_all("<MouseWheel>")
                self.edit_dialog.destroy()
            except:
                # Fallback if there are any issues with cleanup
                try:
                    self.edit_dialog.destroy()
                except:
                    pass
    
    def delete_item(self):
        """Delete an item from the database"""
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this item? This will also delete all transactions for this item. This action cannot be undone.")
        if result:
            conn = get_db_connection()
            try:
                # Enable foreign key constraints
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Check if item is used in any transactions
                count = conn.execute("SELECT COUNT(*) FROM transactions WHERE item_id=?", (self.edit_item_id,)).fetchone()[0]
                if count > 0:
                    # Ask for confirmation to delete all related transactions
                    confirm = messagebox.askyesno("Confirm Cascading Delete", f"This item is used in {count} transactions. Deleting this item will also delete all these transactions. Continue?")
                    if not confirm:
                        return
                
                # Delete the item (cascading delete will handle transactions)
                conn.execute("DELETE FROM items WHERE id=?", (self.edit_item_id,))
                
                # Clean up unused vendors and production lines
                self.cleanup_unused_parties(conn)
                
                conn.commit()
                messagebox.showinfo("Success", "Item deleted successfully!")
                self.cleanup_edit_dialog()
                self.load_items()
                
                # Refresh related modules
                self.refresh_related_modules()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete item: {str(e)}")
            finally:
                conn.close()
    
    def cleanup_add_dialog(self):
        """Clean up the add dialog and unbind mouse wheel events"""
        try:
            # Unbind mouse wheel events to prevent memory leaks
            if hasattr(self, 'add_canvas') and self.add_canvas is not None:
                self.add_canvas.unbind_all("<MouseWheel>")
            self.add_dialog.destroy()
        except:
            # Fallback if there are any issues with cleanup
            try:
                self.add_dialog.destroy()
            except:
                pass
    
    def cleanup_edit_dialog(self):
        """Clean up the edit dialog and unbind mouse wheel events"""
        try:
            # Unbind mouse wheel events to prevent memory leaks
            if hasattr(self, 'edit_canvas') and self.edit_canvas is not None:
                self.edit_canvas.unbind_all("<MouseWheel>")
            self.edit_dialog.destroy()
        except:
            # Fallback if there are any issues with cleanup
            try:
                self.edit_dialog.destroy()
            except:
                pass
    
    def refresh_related_modules(self):
        """Refresh related modules after item deletion"""
        # Try to refresh inventory and reports modules if they exist
        try:
            if self.main_app and hasattr(self.main_app, 'frames'):
                # Refresh inventory module
                inventory_frame = self.main_app.frames.get('inventory')
                if inventory_frame and hasattr(inventory_frame, 'refresh_data'):
                    inventory_frame.refresh_data()
                
                # Refresh reports module
                reports_frame = self.main_app.frames.get('reports')
                if reports_frame and hasattr(reports_frame, 'refresh_data'):
                    reports_frame.refresh_data()
        except Exception as e:
            print(f"Warning: Could not refresh related modules: {e}")
    
    def cleanup_unused_parties(self, conn):
        """Clean up vendors and production lines that are no longer referenced by any transactions"""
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
            print(f"Warning: Failed to clean up unused parties: {str(e)}")
    
    def load_items(self):
        """Load items from database into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            items = conn.execute("""
                SELECT i.id, i.item_name, c.category_name, i.unit, i.min_stock, i.max_stock, i.description
                FROM items i
                JOIN categories c ON i.category_id = c.id
                ORDER BY i.item_name
            """).fetchall()
            for item in items:
                # Convert None values to empty strings for display
                display_values = list(item[:4]) + [str(val) if val is not None else "0" for val in item[4:6]] + [str(val) if val is not None else "" for val in item[6:]]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def on_search_change(self, *args):
        """Filter items based on search term"""
        search_term = self.search_var.get().lower()
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            if search_term:
                items = conn.execute("""
                    SELECT i.id, i.item_name, c.category_name, i.unit, i.min_stock, i.max_stock, i.description
                    FROM items i
                    JOIN categories c ON i.category_id = c.id
                    WHERE i.item_name LIKE ? OR c.category_name LIKE ? OR i.description LIKE ?
                    ORDER BY i.item_name
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%")).fetchall()
            else:
                items = conn.execute("""
                    SELECT i.id, i.item_name, c.category_name, i.unit, i.min_stock, i.max_stock, i.description
                    FROM items i
                    JOIN categories c ON i.category_id = c.id
                    ORDER BY i.item_name
                """).fetchall()
            
            for item in items:
                # Convert None values to empty strings for display
                display_values = list(item[:4]) + [str(val) if val is not None else "0" for val in item[4:6]] + [str(val) if val is not None else "" for val in item[6:]]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def refresh_data(self):
        self.load_data()
        self.load_items()