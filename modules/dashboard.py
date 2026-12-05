import tkinter as tk
from tkinter import ttk
# Import matplotlib with error handling
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    plt = None  # type: ignore
    FigureCanvasTkAgg = None  # type: ignore

from database import get_db_connection, get_all_categories, get_all_items, get_all_vendors, get_all_production_lines

class DashboardFrame(ttk.Frame):
    def __init__(self, parent, styles=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        
        # Initialize stat_labels dictionary
        self.stat_labels = {}
        
        # Create widgets
        self.create_widgets()
        self.load_statistics()
    
    def create_widgets(self):
        # Use centralized styles if available, otherwise configure locally
        if self.styles:
            # Apply header style
            title_label = ttk.Label(self, text="Dashboard", style="H2.TLabel")
        else:
            # Configure custom styles locally (backward compatibility)
            self.configure_style()
            title_label = ttk.Label(self, text="Dashboard", style="Header.TLabel")
        title_label.pack(pady=(10, 5), padx=10, anchor="w")  # Reduced padding
        
        # Create a main frame to hold sections (without outer scrollable canvas)
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Add refresh button
        if self.styles:
            refresh_btn = ttk.Button(self, text="Refresh", style="Primary.TButton", command=self.refresh_data)
        else:
            refresh_btn = ttk.Button(self, text="Refresh", style="Accent.TButton", command=self.refresh_data)
        refresh_btn.pack(pady=5, padx=10, anchor="e")
        
        # Statistics section - top
        if self.styles:
            stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding=10, style="Card.TFrame")
        else:
            stats_frame = ttk.LabelFrame(main_frame, text="Statistics", style="Card.TLabelframe", padding=10)
        stats_frame.pack(fill=tk.X, padx=(0, 0), pady=(0, 10))
        
        # Create statistics cards in a grid layout
        self.stats_grid = ttk.Frame(stats_frame)  # Store reference for later use
        self.stats_grid.pack(fill=tk.X, pady=2)
        
        # First row of statistics
        self.create_stat_card(self.stats_grid, "Categories", 0, 0, row=0)
        self.create_stat_card(self.stats_grid, "Items", 0, 1, row=0)
        self.create_stat_card(self.stats_grid, "Vendors", 0, 2, row=0)
        self.create_stat_card(self.stats_grid, "Production Lines", 0, 3, row=0)
        
        # Second row of statistics
        self.create_stat_card(self.stats_grid, "Total In", 0, 0, row=1)
        self.create_stat_card(self.stats_grid, "Total Out", 0, 1, row=1)
        self.create_stat_card(self.stats_grid, "Current Stock", 0, 2, row=1)
        
        # Low stock alert section
        if self.styles:
            alert_frame = ttk.LabelFrame(stats_frame, text="Low Stock Alert", padding=10, style="Card.TFrame")
        else:
            alert_frame = ttk.LabelFrame(stats_frame, text="Low Stock Alert", style="Card.TLabelframe", padding=10)
        alert_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Low stock alert label
        self.low_stock_alert = ttk.Label(alert_frame, text="No low stock items", foreground="green")
        self.low_stock_alert.pack()
        
        # Chart and Recent Activity section - side by side
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Pie chart section - left side (only if matplotlib is available)
        if MATPLOTLIB_AVAILABLE:
            if self.styles:
                chart_frame = ttk.LabelFrame(content_frame, text="Inventory Distribution", padding=10, style="Card.TFrame")
            else:
                chart_frame = ttk.LabelFrame(content_frame, text="Inventory Distribution", style="Card.TLabelframe", padding=10)
            chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
            
            # Create pie chart placeholder
            self.create_pie_chart(chart_frame)
        else:
            # Show a message when matplotlib is not available
            if self.styles:
                no_chart_frame = ttk.LabelFrame(content_frame, text="Inventory Distribution", padding=10, style="Card.TFrame")
            else:
                no_chart_frame = ttk.LabelFrame(content_frame, text="Inventory Distribution", style="Card.TLabelframe", padding=10)
            no_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
            
            no_chart_label = ttk.Label(no_chart_frame, text="Chart not available\n(matplotlib not installed)", 
                                     font=("Arial", 12), foreground="#6c757d")
            no_chart_label.pack(expand=True)
        
        # Low Stock Items section - right side
        if self.styles:
            activity_frame = ttk.LabelFrame(content_frame, text="Low Stock Items", padding=10, style="Card.TFrame")
        else:
            activity_frame = ttk.LabelFrame(content_frame, text="Low Stock Items", style="Card.TLabelframe", padding=10)
        activity_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Treeview for low stock items with full-screen layout
        tree_frame = ttk.Frame(activity_frame, relief="solid", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview with full-screen layout and visible borders for low stock items
        self.activity_tree = ttk.Treeview(tree_frame, 
                                         columns=('Item', 'Category', 'Current Stock', 'Min Stock', 'Unit'),
                                         show='headings',
                                         yscrollcommand=v_scrollbar.set,
                                         xscrollcommand=h_scrollbar.set)
        
        # Define headings
        self.activity_tree.heading('Item', text='Item')
        self.activity_tree.heading('Category', text='Category')
        self.activity_tree.heading('Current Stock', text='Current Stock')
        self.activity_tree.heading('Min Stock', text='Min Stock')
        self.activity_tree.heading('Unit', text='Unit')
        
        # Define column widths to utilize full space
        self.activity_tree.column('Item', width=200, minwidth=150)
        self.activity_tree.column('Category', width=150, minwidth=120)
        self.activity_tree.column('Current Stock', width=120, minwidth=100, anchor='center')
        self.activity_tree.column('Min Stock', width=100, minwidth=80, anchor='center')
        self.activity_tree.column('Unit', width=80, minwidth=60, anchor='center')
        
        # Pack treeview to fill available space
        self.activity_tree.pack(fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        v_scrollbar.config(command=self.activity_tree.yview)
        h_scrollbar.config(command=self.activity_tree.xview)
        
        # Load low stock items
        self.load_low_stock_items()
    
    def configure_style(self):
        # Configure custom styles (for backward compatibility)
        style = ttk.Style()
        
        # Header style
        style.configure(
            "Header.TLabel",
            font=("Arial", 16, "bold"),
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
        
        # Stat card styles
        style.configure(
            "StatCard.TFrame",
            background="#ffffff",
            relief="solid",
            borderwidth=1
        )
        
        # Stat label styles
        style.configure(
            "StatValue.TLabel",
            font=("Arial", 20, "bold"),
            foreground="#0d6efd"
        )
        
        style.configure(
            "StatLabel.TLabel",
            font=("Arial", 10),
            foreground="#6c757d"
        )
    
    def create_stat_card(self, parent, label, value, column, colspan=1, row=0):
        # Create stat card with improved styling
        if self.styles:
            card = ttk.Frame(parent, style="Card.TFrame")
        else:
            card = ttk.Frame(parent, style="StatCard.TFrame")
        card.grid(row=row, column=column, padx=5, sticky="ew", columnspan=colspan)
        parent.columnconfigure(column, weight=1)
        
        # Stat value with improved styling
        if self.styles:
            stat_value = ttk.Label(card, text=str(value), font=("Arial", 20, "bold"), foreground="#0d6efd")
        else:
            stat_value = ttk.Label(card, text=str(value), style="StatValue.TLabel")
        stat_value.pack(pady=(20, 5))
        
        # Stat label with improved styling
        if self.styles:
            stat_label = ttk.Label(card, text=label, font=("Arial", 10), foreground="#6c757d")
        else:
            stat_label = ttk.Label(card, text=label, style="StatLabel.TLabel")
        stat_label.pack(pady=(0, 20))
        
        # Store reference to stat value label for updating
        self.stat_labels[label] = stat_value
    
    def create_pie_chart(self, parent):
        """Create a pie chart for inventory distribution"""
        # Only create chart if matplotlib is available
        if not MATPLOTLIB_AVAILABLE or plt is None or FigureCanvasTkAgg is None:
            return
            
        # Create a matplotlib figure
        fig, ax = plt.subplots(figsize=(6, 4))
        fig.patch.set_facecolor('white')
        
        # Default data - will be updated when loading statistics
        categories = ['Category A', 'Category B', 'Category C']
        sizes = [30, 50, 20]
        colors = ['#ff9999', '#66b3ff', '#99ff99']
        
        # Create pie chart
        ax.pie(sizes, labels=categories, colors=colors, autopct='%1.1f%%', startangle=90)
        ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
        
        # Create canvas to embed the chart in tkinter
        canvas = FigureCanvasTkAgg(fig, master=parent)  # type: ignore
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Store reference for updating
        self.chart_fig = fig
        self.chart_ax = ax
        self.chart_canvas = canvas
    
    def load_statistics(self):
        conn = get_db_connection()
        try:
            # Load categories count
            categories_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            self.stat_labels["Categories"].config(text=str(categories_count))
            
            # Load items count
            items_count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
            self.stat_labels["Items"].config(text=str(items_count))
            
            # Load vendors count
            vendors_count = conn.execute("SELECT COUNT(*) FROM vendors").fetchone()[0]
            self.stat_labels["Vendors"].config(text=str(vendors_count))
            
            # Load production lines count
            lines_count = conn.execute("SELECT COUNT(*) FROM production_lines").fetchone()[0]
            self.stat_labels["Production Lines"].config(text=str(lines_count))
            
            # Load total in transactions
            total_in = conn.execute("SELECT SUM(quantity) FROM transactions WHERE transaction_type='IN'").fetchone()[0] or 0
            self.stat_labels["Total In"].config(text=str(total_in))
            
            # Load total out transactions
            total_out = conn.execute("SELECT SUM(quantity) FROM transactions WHERE transaction_type='OUT'").fetchone()[0] or 0
            self.stat_labels["Total Out"].config(text=str(total_out))
            
            # Calculate current stock
            current_stock = total_in - total_out
            self.stat_labels["Current Stock"].config(text=str(current_stock))
            
            # Load low stock items count
            low_stock_count = conn.execute("""
                SELECT COUNT(*) 
                FROM items i
                LEFT JOIN (
                    SELECT item_id, 
                           SUM(CASE WHEN transaction_type = 'IN' THEN quantity ELSE 0 END) as total_in,
                           SUM(CASE WHEN transaction_type = 'OUT' THEN quantity ELSE 0 END) as total_out
                    FROM transactions 
                    GROUP BY item_id
                ) t ON i.id = t.item_id
                WHERE (COALESCE(t.total_in, 0) - COALESCE(t.total_out, 0)) < i.min_stock
            """).fetchone()[0]
            
            # Update low stock alert
            if low_stock_count > 0:
                self.low_stock_alert.config(text=f"⚠️ {low_stock_count} items below minimum stock threshold", foreground="red")
            else:
                self.low_stock_alert.config(text="✅ All items are adequately stocked", foreground="green")
            
            # Load out of stock items count
            out_of_stock_count = conn.execute("""
                SELECT COUNT(*) 
                FROM items i
                LEFT JOIN (
                    SELECT item_id, 
                           SUM(CASE WHEN transaction_type = 'IN' THEN quantity ELSE 0 END) as total_in,
                           SUM(CASE WHEN transaction_type = 'OUT' THEN quantity ELSE 0 END) as total_out
                    FROM transactions 
                    GROUP BY item_id
                ) t ON i.id = t.item_id
                WHERE (COALESCE(t.total_in, 0) - COALESCE(t.total_out, 0)) <= 0
            """).fetchone()[0]
            
            # Add out of stock count as a new stat label if it doesn't exist
            if "Out of Stock" not in self.stat_labels:
                # Add the new stat card to the grid using the stored reference
                self.create_stat_card(self.stats_grid, "Out of Stock", out_of_stock_count, 3, row=1)
            else:
                self.stat_labels["Out of Stock"].config(text=str(out_of_stock_count))
            
            # Update pie chart with category distribution (only if matplotlib is available)
            if MATPLOTLIB_AVAILABLE:
                self.update_pie_chart(conn)
            
        finally:
            conn.close()
    
    def update_pie_chart(self, conn):
        """Update the pie chart with current inventory distribution by category"""
        # Only update chart if matplotlib is available
        if not MATPLOTLIB_AVAILABLE or plt is None or FigureCanvasTkAgg is None:
            return
            
        try:
            # Get inventory distribution by category
            category_data = conn.execute("""
                SELECT c.category_name, 
                       SUM(COALESCE(t.total_in, 0) - COALESCE(t.total_out, 0)) as current_stock
                FROM categories c
                JOIN items i ON c.id = i.category_id
                LEFT JOIN (
                    SELECT item_id, 
                           SUM(CASE WHEN transaction_type = 'IN' THEN quantity ELSE 0 END) as total_in,
                           SUM(CASE WHEN transaction_type = 'OUT' THEN quantity ELSE 0 END) as total_out
                    FROM transactions 
                    GROUP BY item_id
                ) t ON i.id = t.item_id
                GROUP BY c.id, c.category_name
                HAVING current_stock > 0
                ORDER BY current_stock DESC
            """).fetchall()
            
            if category_data:
                categories = [row[0] for row in category_data]
                sizes = [float(row[1]) for row in category_data]  # Ensure sizes are floats
                
                # Clear the previous chart
                self.chart_ax.clear()
                
                # Create new pie chart
                if len(categories) > 0:
                    # Predefined color palette
                    color_palette = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', 
                                   '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']
                    # Repeat colors if we have more categories than colors
                    colors = [color_palette[i % len(color_palette)] for i in range(len(categories))]
                    self.chart_ax.pie(sizes, labels=categories, colors=colors, autopct='%1.1f%%', startangle=90)
                else:
                    # Default chart if no data
                    self.chart_ax.pie([1], labels=['No Data'], colors=['#CCCCCC'])
                
                self.chart_ax.axis('equal')
                self.chart_ax.set_title('Inventory Distribution by Category')
                self.chart_canvas.draw()
            else:
                # Clear the previous chart and show no data message
                self.chart_ax.clear()
                self.chart_ax.pie([1], labels=['No Data'], colors=['#CCCCCC'])
                self.chart_ax.axis('equal')
                self.chart_ax.set_title('Inventory Distribution by Category')
                self.chart_canvas.draw()
        except Exception as e:
            print(f"Error updating pie chart: {e}")
    
    def load_low_stock_items(self):
        # Clear existing items
        for item in self.activity_tree.get_children():
            self.activity_tree.delete(item)
        
        conn = get_db_connection()
        try:
            # Load low stock items
            low_stock_items = conn.execute("""
                SELECT i.item_name, c.category_name, 
                       (COALESCE(t.total_in, 0) - COALESCE(t.total_out, 0)) as current_stock,
                       i.min_stock, i.unit
                FROM items i
                JOIN categories c ON i.category_id = c.id
                LEFT JOIN (
                    SELECT item_id, 
                           SUM(CASE WHEN transaction_type = 'IN' THEN quantity ELSE 0 END) as total_in,
                           SUM(CASE WHEN transaction_type = 'OUT' THEN quantity ELSE 0 END) as total_out
                    FROM transactions 
                    GROUP BY item_id
                ) t ON i.id = t.item_id
                WHERE (COALESCE(t.total_in, 0) - COALESCE(t.total_out, 0)) < i.min_stock
                ORDER BY (COALESCE(t.total_in, 0) - COALESCE(t.total_out, 0)) ASC
            """).fetchall()
            
            # Add low stock items to treeview
            for item in low_stock_items:
                # Convert values for display
                display_values = [str(val) if val is not None else "0" for val in item]
                self.activity_tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def refresh_data(self):
        self.load_statistics()
        self.load_low_stock_items()