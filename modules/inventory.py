import tkinter as tk
from tkinter import ttk
from database import get_db_connection, get_all_categories
from utils.color_config import STOCK_COLORS

class InventoryFrame(ttk.Frame):
    def __init__(self, parent, styles=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        
        self.categories = []
        self._search_timer = None
        
        # Load data first
        self.load_data()
        
        # Create widgets
        self.create_widgets()
        
        # Load inventory data
        self.load_inventory()
    
    def load_data(self):
        """Load categories from database"""
        self.categories = get_all_categories()
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Set font for combobox dropdown items
        self.option_add('*TCombobox*Listbox*Font', ('Arial', 13))
        
        # Header
        if self.styles:
            title_label = ttk.Label(main_frame, text="Current Inventory", style="H2.TLabel")
        else:
            title_label = ttk.Label(main_frame, text="Current Inventory", font=("Arial", 14, "bold"))
        title_label.pack(pady=(10, 5), padx=10, anchor="w")
        
        # Controls frame
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Search frame
        search_frame = ttk.Frame(controls_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        if self.styles:
            ttk.Label(search_frame, text="Search:", style="TLabel").pack(side=tk.LEFT)
        else:
            ttk.Label(search_frame, text="Search:", font=("Arial", 13)).pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)
        
        if self.styles:
            self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, style="TEntry", width=30)
        else:
            self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, font=("Arial", 13), width=30)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(15, 0), ipady=10)
        
        # Category filter
        filter_frame = ttk.Frame(controls_frame)
        filter_frame.pack(fill=tk.X, pady=8)
        
        if self.styles:
            ttk.Label(filter_frame, text="Category:", style="TLabel").pack(side=tk.LEFT)
        else:
            ttk.Label(filter_frame, text="Category:", font=("Arial", 13)).pack(side=tk.LEFT)
        
        self.category_var = tk.StringVar(value="All")
        
        # Prepare category names
        category_names = ["All"] + [cat[1] for cat in self.categories]
        
        # Create category dropdown with fallbacks
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.category_combo = create_robust_dropdown(filter_frame, values=category_names, width=22,
                                                       on_select=self.on_category_select)
            self.category_combo.set("All")
        except Exception:
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.category_combo = create_searchable_combobox(filter_frame, values=category_names, width=22)
                self.category_combo.set("All")
                self.category_combo.bind("<<ComboboxSelected>>", self.on_category_change)
            except:
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.category_combo = create_custom_combobox(filter_frame, textvariable=self.category_var, 
                                                                  values=category_names, state="readonly", style="TCombobox", width=22)
                    else:
                        self.category_combo = create_custom_combobox(filter_frame, textvariable=self.category_var, 
                                                                  values=category_names, state="readonly", font=("Arial", 13), width=22)
                except:
                    if self.styles:
                        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, 
                                                          values=category_names, state="readonly", style="TCombobox", width=22)
                    else:
                        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, 
                                                          values=category_names, state="readonly", font=("Arial", 13), width=22)
        
        self.category_combo.pack(side=tk.LEFT, padx=(15, 0), ipady=10)
        self.category_combo.set("All")
        
        if not hasattr(self.category_combo, 'on_select'):
            self.category_combo.bind("<<ComboboxSelected>>", self.on_category_change)
        
        # Refresh button
        if self.styles:
            refresh_btn = ttk.Button(filter_frame, text="Refresh", style="Primary.TButton", command=self.load_inventory)
        else:
            refresh_btn = ttk.Button(filter_frame, text="Refresh", style="Accent.TButton", command=self.load_inventory)
        refresh_btn.pack(side=tk.RIGHT, padx=5)
        
        # Treeview frame
        tree_frame = ttk.Frame(main_frame, relief="solid", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview
        if self.styles:
            self.tree = ttk.Treeview(tree_frame, 
                                    columns=('ID', 'Item', 'Category', 'Unit', 'Min Stock', 'Max Stock', 'In Quantity', 'Out Quantity', 'Current Stock'),
                                    show='headings',
                                    yscrollcommand=v_scrollbar.set,
                                    xscrollcommand=h_scrollbar.set,
                                    selectmode='browse',
                                    style="Treeview")
        else:
            self.tree = ttk.Treeview(tree_frame, 
                                    columns=('ID', 'Item', 'Category', 'Unit', 'Min Stock', 'Max Stock', 'In Quantity', 'Out Quantity', 'Current Stock'),
                                    show='headings',
                                    yscrollcommand=v_scrollbar.set,
                                    xscrollcommand=h_scrollbar.set,
                                    selectmode='browse')
        
        # Define headings
        self.tree.heading('ID', text='ID')
        self.tree.heading('Item', text='Item')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Unit', text='Unit')
        self.tree.heading('Min Stock', text='Min Stock')
        self.tree.heading('Max Stock', text='Max Stock')
        self.tree.heading('In Quantity', text='In')
        self.tree.heading('Out Quantity', text='Out')
        self.tree.heading('Current Stock', text='Current Stock')
        
        # Define column widths
        self.tree.column('ID', width=50, minwidth=50)
        self.tree.column('Item', width=150, minwidth=120)
        self.tree.column('Category', width=120, minwidth=100)
        self.tree.column('Unit', width=60, minwidth=50, anchor='center')
        self.tree.column('Min Stock', width=80, minwidth=60, anchor='center')
        self.tree.column('Max Stock', width=80, minwidth=60, anchor='center')
        self.tree.column('In Quantity', width=80, minwidth=60, anchor='center')
        self.tree.column('Out Quantity', width=80, minwidth=60, anchor='center')
        self.tree.column('Current Stock', width=100, minwidth=80, anchor='center')
        
        # Pack treeview
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        v_scrollbar.config(command=self.tree.yview)
        h_scrollbar.config(command=self.tree.xview)
        
        # Configure styles
        if not self.styles:
            self.configure_style()
        
        # Apply treeview tags
        self.apply_treeview_tags()
    
    def configure_style(self):
        """Configure custom styles for backward compatibility"""
        style = ttk.Style()
        
        # Header style
        style.configure("Header.TLabel", font=("Arial", 14, "bold"), foreground="#212529")
        
        # Configure tags for stock level warnings
        style.configure("LowStock", background=STOCK_COLORS['low_stock']['background'], 
                       foreground=STOCK_COLORS['low_stock']['foreground'])
        style.configure("MidStock", background=STOCK_COLORS['mid_stock']['background'], 
                       foreground=STOCK_COLORS['mid_stock']['foreground'])
        style.configure("HighStock", background=STOCK_COLORS['high_stock']['background'], 
                       foreground=STOCK_COLORS['high_stock']['foreground'])
    
    def apply_treeview_tags(self):
        """Apply Treeview tags for stock level warnings"""
        if self.styles:
            # Use centralized styles
            self.styles.configure_styles()
            self.tree.tag_configure("LowStock", 
                                  background=STOCK_COLORS['low_stock']['background'], 
                                  foreground=STOCK_COLORS['low_stock']['foreground'])
            self.tree.tag_configure("MidStock", 
                                  background=STOCK_COLORS['mid_stock']['background'], 
                                  foreground=STOCK_COLORS['mid_stock']['foreground'])
            self.tree.tag_configure("HighStock", 
                                  background=STOCK_COLORS['high_stock']['background'], 
                                  foreground=STOCK_COLORS['high_stock']['foreground'])
        else:
            # Use local styles
            self.tree.tag_configure("LowStock", 
                                  background=STOCK_COLORS['low_stock']['background'], 
                                  foreground=STOCK_COLORS['low_stock']['foreground'])
            self.tree.tag_configure("MidStock", 
                                  background=STOCK_COLORS['mid_stock']['background'], 
                                  foreground=STOCK_COLORS['mid_stock']['foreground'])
            self.tree.tag_configure("HighStock", 
                                  background=STOCK_COLORS['high_stock']['background'], 
                                  foreground=STOCK_COLORS['high_stock']['foreground'])
    
    def load_inventory(self):
        """Load inventory from database into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            # Get inventory data with proper grouping
            inventory_data = conn.execute("""
                SELECT 
                    i.id,
                    i.item_name,
                    c.category_name,
                    i.unit,
                    i.min_stock,
                    i.max_stock,
                    COALESCE(SUM(CASE WHEN t.transaction_type = 'IN' THEN t.quantity ELSE 0 END), 0) as in_quantity,
                    COALESCE(SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END), 0) as out_quantity
                FROM items i
                JOIN categories c ON i.category_id = c.id
                LEFT JOIN transactions t ON i.id = t.item_id
                GROUP BY i.id, i.item_name, c.category_name, i.unit, i.min_stock, i.max_stock
                ORDER BY i.item_name
            """).fetchall()
            
            # Add data to treeview
            for item in inventory_data:
                current_stock = item[6] - item[7]  # in_quantity - out_quantity
                min_stock = item[4] if item[4] is not None else 0
                max_stock = item[5] if item[5] is not None else 0
                
                # Create display values
                values = item[:4] + (str(min_stock), str(max_stock)) + item[6:8] + (current_stock,)
                
                # Insert item into treeview
                tree_item = self.tree.insert('', tk.END, values=values)
                
                # Apply color coding based on stock levels
                current_stock_val = float(current_stock) if current_stock is not None else 0
                min_stock_val = float(min_stock) if min_stock is not None else 0
                max_stock_val = float(max_stock) if max_stock is not None else 0
                
                if current_stock_val < min_stock_val:
                    # Critically low or out-of-stock - red background
                    self.tree.item(tree_item, tags=('LowStock',))
                elif current_stock_val >= min_stock_val and current_stock_val <= max_stock_val:
                    # Between minimum and maximum thresholds - yellow background for low stock
                    self.tree.item(tree_item, tags=('MidStock',))
                elif max_stock_val > 0 and current_stock_val > max_stock_val:
                    # Above maximum threshold - green background for well-stocked items
                    self.tree.item(tree_item, tags=('HighStock',))
            
            # Refresh the Treeview
            self.tree.update_idletasks()
        finally:
            conn.close()
    
    def on_search_change(self, *args):
        """Filter inventory based on search term with debouncing"""
        # Cancel the previous scheduled search if there was one
        if hasattr(self, '_search_timer') and self._search_timer is not None:
            self.after_cancel(self._search_timer)
        
        # Schedule the search to happen after a short delay
        self._search_timer = self.after(100, self.filter_inventory)
    
    def on_category_select(self, value):
        """Handle category selection from dropdown"""
        try:
            self.category_var.set(value)
        except:
            pass
        self.filter_inventory()
    
    def on_category_change(self, event=None):
        """Filter inventory based on category selection"""
        if hasattr(self, 'category_combo') and hasattr(self.category_combo, 'get'):
            try:
                selected_value = self.category_combo.get()
                self.category_var.set(selected_value)
            except:
                pass
        self.filter_inventory()
    
    def filter_inventory(self):
        """Filter inventory based on search term and category"""
        search_term = self.search_var.get().strip().lower()
        selected_category = self.category_var.get()
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            # Build query
            if search_term or (selected_category and selected_category != "All"):
                # Use filtered query
                query = """
                    SELECT 
                        i.id,
                        i.item_name,
                        c.category_name,
                        i.unit,
                        i.min_stock,
                        i.max_stock,
                        COALESCE(SUM(CASE WHEN t.transaction_type = 'IN' THEN t.quantity ELSE 0 END), 0) as in_quantity,
                        COALESCE(SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END), 0) as out_quantity
                    FROM items i
                    JOIN categories c ON i.category_id = c.id
                    LEFT JOIN transactions t ON i.id = t.item_id
                """
                
                conditions = []
                params = []
                
                # Add search filter
                if search_term:
                    conditions.append("(i.item_name LIKE ? OR c.category_name LIKE ? OR i.unit LIKE ? OR CAST(i.min_stock AS TEXT) LIKE ? OR CAST(i.max_stock AS TEXT) LIKE ?)")
                    params.extend([f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"])
                
                # Add category filter
                if selected_category and selected_category != "All":
                    conditions.append("c.category_name = ?")
                    params.append(selected_category)
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
                
                query += " GROUP BY i.id, i.item_name, c.category_name, i.unit, i.min_stock, i.max_stock ORDER BY i.item_name"
                inventory_data = conn.execute(query, params).fetchall()
            else:
                # Use full inventory query
                inventory_data = conn.execute("""
                    SELECT 
                        i.id,
                        i.item_name,
                        c.category_name,
                        i.unit,
                        i.min_stock,
                        i.max_stock,
                        COALESCE(SUM(CASE WHEN t.transaction_type = 'IN' THEN t.quantity ELSE 0 END), 0) as in_quantity,
                        COALESCE(SUM(CASE WHEN t.transaction_type = 'OUT' THEN t.quantity ELSE 0 END), 0) as out_quantity
                    FROM items i
                    JOIN categories c ON i.category_id = c.id
                    LEFT JOIN transactions t ON i.id = t.item_id
                    GROUP BY i.id, i.item_name, c.category_name, i.unit, i.min_stock, i.max_stock
                    ORDER BY i.item_name
                """).fetchall()
            
            # Add data to treeview
            for item in inventory_data:
                current_stock = item[6] - item[7]  # in_quantity - out_quantity
                min_stock = item[4] if item[4] is not None else 0
                max_stock = item[5] if item[5] is not None else 0
                
                # Create display values
                values = item[:4] + (str(min_stock), str(max_stock)) + item[6:8] + (current_stock,)
                
                # Insert item into treeview
                tree_item = self.tree.insert('', tk.END, values=values)
                
                # Apply color coding based on stock levels
                current_stock_val = float(current_stock) if current_stock is not None else 0
                min_stock_val = float(min_stock) if min_stock is not None else 0
                max_stock_val = float(max_stock) if max_stock is not None else 0
                
                if current_stock_val < min_stock_val:
                    # Critically low or out-of-stock - red background
                    self.tree.item(tree_item, tags=('LowStock',))
                elif current_stock_val >= min_stock_val and current_stock_val <= max_stock_val:
                    # Between minimum and maximum thresholds - yellow background for low stock
                    self.tree.item(tree_item, tags=('MidStock',))
                elif max_stock_val > 0 and current_stock_val > max_stock_val:
                    # Above maximum threshold - green background for well-stocked items
                    self.tree.item(tree_item, tags=('HighStock',))
            
            # Refresh the Treeview
            self.tree.update_idletasks()
        except Exception as e:
            print(f"Search error: {e}")
        finally:
            conn.close()
    
    def refresh_data(self):
        self.load_data()
        self.load_inventory()

    def disable_features(self):
        """Disable features when license expires."""
        try:
            # Disable interactive elements
            if hasattr(self, 'search_entry'):
                self.search_entry.config(state='disabled')
            # For comboboxes, we need to check the specific type
            if hasattr(self, 'category_combo'):
                # Simply try to disable without checking specific methods
                try:
                    self.category_combo['state'] = 'disabled'
                except:
                    pass
            
            # Disable treeview selection and interaction
            if hasattr(self, 'tree'):
                self.tree.config(selectmode='none')
        except Exception:
            pass
