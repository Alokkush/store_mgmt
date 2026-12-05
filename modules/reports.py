import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from database import get_db_connection, get_all_categories, get_all_items, get_all_vendors, get_all_production_lines

class ReportsFrame(ttk.Frame):
    def __init__(self, parent, styles=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        
        self.categories = []
        self.items = []
        self.vendors = []
        self.production_lines = []
        
        # Create widgets
        self.create_widgets()
        self.load_data()
    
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
    
    def on_report_category_select(self, value):
        """Handle category selection from dropdown"""
        # This method is called when a category is selected from the dropdown
        try:
            if value != "All":
                self.report_category_var.set(value)
            else:
                self.report_category_var.set("All")
        except:
            pass  # Fallback to using report_category_var
    
    def on_report_item_select(self, value):
        """Handle item selection from dropdown"""
        # This method is called when an item is selected from the dropdown
        try:
            if value != "All":
                self.report_item_var.set(value)
            else:
                self.report_item_var.set("All")
        except:
            pass  # Fallback to using report_item_var
    
    def on_report_vendor_select(self, value):
        """Handle vendor selection from dropdown"""
        # This method is called when a vendor is selected from the dropdown
        try:
            if value != "All":
                self.report_vendor_var.set(value)
            else:
                self.report_vendor_var.set("All")
        except:
            pass  # Fallback to using report_vendor_var
    
    def on_line_report_line_select(self, value):
        """Handle line selection from dropdown"""
        # This method is called when a line is selected from the dropdown
        try:
            if value != "All":
                self.line_report_line_var.set(value)
            else:
                self.line_report_line_var.set("All")
        except:
            pass  # Fallback to using line_report_line_var
    
    def on_line_report_item_select(self, value):
        """Handle item selection from dropdown"""
        # This method is called when an item is selected from the dropdown
        try:
            if value != "All":
                self.line_report_item_var.set(value)
            else:
                self.line_report_item_var.set("All")
        except:
            pass  # Fallback to using line_report_item_var
    
    def on_movement_select(self, value):
        """Handle movement selection from dropdown"""
        # This method is called when a movement is selected from the dropdown
        try:
            self.movement_var.set(value)
        except:
            pass  # Fallback to using movement_var
    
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
    
    def create_widgets(self):
        # Create a main frame without scrollable canvas for the entire module
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Use centralized styles if available, otherwise configure locally
        if self.styles:
            # Apply header style
            title_label = ttk.Label(main_frame, text="Reports", style="H2.TLabel")
            title_label.pack(pady=(20, 10), padx=20, anchor="w")
        else:
            # Configure custom styles locally (backward compatibility)
            self.configure_style()
            title_label = ttk.Label(main_frame, text="Reports", style="Header.TLabel")
            title_label.pack(pady=(20, 10), padx=20, anchor="w")
        
        # Notebook for different report types
        if self.styles:
            self.notebook = ttk.Notebook(main_frame, style="TNotebook")
        else:
            self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # General Store Report tab
        self.create_general_report_tab()
        
        # Line Issue Report tab
        self.create_line_issue_report_tab()
    
    def create_general_report_tab(self):
        general_frame = ttk.Frame(self.notebook)
        self.notebook.add(general_frame, text="General Store Report")
        
        # Filters frame
        if self.styles:
            filter_frame = ttk.LabelFrame(general_frame, text="Filters", padding=10, style="Card.TFrame")
        else:
            filter_frame = ttk.LabelFrame(general_frame, text="Filters", style="Card.TLabelframe", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Create a more compact grid layout for better space utilization
        # Row 1: Date range filters
        ttk.Label(filter_frame, text="From Date:", font=("Arial", 14)).grid(row=0, column=0, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.from_date_entry = ttk.Entry(filter_frame, width=15, font=("Arial", 14))  # Larger font and width
        self.from_date_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 20), pady=8, ipady=8)  # More padding and internal padding
        self.from_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        # Ensure the entry is properly enabled and bind focus events
        self.from_date_entry.configure(state='normal')
        self.from_date_entry.bind('<FocusIn>', lambda e: self.from_date_entry.configure(state='normal'))
        
        ttk.Label(filter_frame, text="To Date:", font=("Arial", 14)).grid(row=0, column=2, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.to_date_entry = ttk.Entry(filter_frame, width=15, font=("Arial", 14))  # Larger font and width
        self.to_date_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 20), pady=8, ipady=8)  # More padding and internal padding
        self.to_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        # Ensure the entry is properly enabled and bind focus events
        self.to_date_entry.configure(state='normal')
        self.to_date_entry.bind('<FocusIn>', lambda e: self.to_date_entry.configure(state='normal'))
        
        # Row 2: Category, Item, Vendor filters in a more compact layout
        ttk.Label(filter_frame, text="Category:", font=("Arial", 14)).grid(row=1, column=0, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.report_category_var = tk.StringVar()
        # Define category names
        category_names = ["All"] + [cat[1] for cat in self.categories]
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.report_category_combo = create_robust_dropdown(filter_frame, values=category_names, width=18,
                                                               on_select=self.on_report_category_select)
            self.report_category_combo.set("All")
        except Exception as e:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.report_category_combo = create_searchable_combobox(filter_frame, values=category_names, width=18)
                self.report_category_combo.set("All")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.report_category_combo = create_custom_combobox(filter_frame, textvariable=self.report_category_var, 
                                                                       state="readonly", width=18, style="TCombobox")  # Use centralized style
                    else:
                        self.report_category_combo = create_custom_combobox(filter_frame, textvariable=self.report_category_var, 
                                                                       state="readonly", width=18, font=("Arial", 16))  # Larger font and width
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.report_category_combo = ttk.Combobox(filter_frame, textvariable=self.report_category_var, 
                                                               state="readonly", width=18, style="TCombobox", font=("Arial", 16))  # Use centralized style with font
                    else:
                        self.report_category_combo = ttk.Combobox(filter_frame, textvariable=self.report_category_var, 
                                                               state="readonly", width=18, font=("Arial", 16))  # Larger font and width
        self.report_category_combo.grid(row=1, column=1, sticky=tk.W, padx=(0, 20), pady=8, ipady=10)  # More padding and internal padding
        
        ttk.Label(filter_frame, text="Item:", font=("Arial", 14)).grid(row=1, column=2, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.report_item_var = tk.StringVar()
        # Define item names
        item_names = ["All"] + [item[1] for item in self.items]
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.report_item_combo = create_robust_dropdown(filter_frame, values=item_names, width=22,
                                                           on_select=self.on_report_item_select)
            self.report_item_combo.set("All")
        except Exception as e:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.report_item_combo = create_searchable_combobox(filter_frame, values=item_names, width=22)
                self.report_item_combo.set("All")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.report_item_combo = create_custom_combobox(filter_frame, textvariable=self.report_item_var, 
                                                                     state="readonly", width=22, style="TCombobox")  # Use centralized style
                    else:
                        self.report_item_combo = create_custom_combobox(filter_frame, textvariable=self.report_item_var, 
                                                                     state="readonly", width=22, font=("Arial", 16))  # Larger font and width
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.report_item_combo = ttk.Combobox(filter_frame, textvariable=self.report_item_var, 
                                                           state="readonly", width=22, style="TCombobox", font=("Arial", 16))  # Use centralized style with font
                    else:
                        self.report_item_combo = ttk.Combobox(filter_frame, textvariable=self.report_item_var, 
                                                           state="readonly", width=22, font=("Arial", 16))  # Larger font and width
        self.report_item_combo.grid(row=1, column=3, sticky=tk.W, padx=(0, 20), pady=8, ipady=10)  # More padding and internal padding
        
        ttk.Label(filter_frame, text="Vendor:", font=("Arial", 14)).grid(row=1, column=4, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.report_vendor_var = tk.StringVar()
        # Define vendor names
        vendor_names = ["All"] + [vendor[1] for vendor in self.vendors]
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.report_vendor_combo = create_robust_dropdown(filter_frame, values=vendor_names, width=18,
                                                             on_select=self.on_report_vendor_select)
            self.report_vendor_combo.set("All")
        except Exception as e:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.report_vendor_combo = create_searchable_combobox(filter_frame, values=vendor_names, width=18)
                self.report_vendor_combo.set("All")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.report_vendor_combo = create_custom_combobox(filter_frame, textvariable=self.report_vendor_var, 
                                                                       state="readonly", width=18, style="TCombobox")  # Use centralized style
                    else:
                        self.report_vendor_combo = create_custom_combobox(filter_frame, textvariable=self.report_vendor_var, 
                                                                       state="readonly", width=18, font=("Arial", 16))  # Larger font and width
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.report_vendor_combo = ttk.Combobox(filter_frame, textvariable=self.report_vendor_var, 
                                                               state="readonly", width=18, style="TCombobox", font=("Arial", 16))  # Use centralized style with font
                    else:
                        self.report_vendor_combo = ttk.Combobox(filter_frame, textvariable=self.report_vendor_var, 
                                                               state="readonly", width=18, font=("Arial", 16))  # Larger font and width
        self.report_vendor_combo.grid(row=1, column=5, sticky=tk.W, padx=(0, 20), pady=8, ipady=10)  # More padding and internal padding
        
        # Row 3: Movement filter and buttons
        ttk.Label(filter_frame, text="Movement:", font=("Arial", 14)).grid(row=2, column=0, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.movement_var = tk.StringVar(value="BOTH")
        movements = ["BOTH", "IN", "OUT"]
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.movement_combo = create_robust_dropdown(filter_frame, values=movements, width=12,
                                                        on_select=self.on_movement_select)
            self.movement_combo.set("BOTH")
        except Exception as e:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.movement_combo = create_searchable_combobox(filter_frame, values=movements, width=12)
                self.movement_combo.set("BOTH")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.movement_combo = create_custom_combobox(filter_frame, textvariable=self.movement_var, 
                                                           values=movements, state="readonly", width=12, style="TCombobox")  # Use centralized style
                    else:
                        self.movement_combo = create_custom_combobox(filter_frame, textvariable=self.movement_var, 
                                                           values=movements, state="readonly", width=12, font=("Arial", 16))  # Larger font and width
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.movement_combo = ttk.Combobox(filter_frame, textvariable=self.movement_var, 
                                                    values=movements, state="readonly", width=12, style="TCombobox", font=("Arial", 16))  # Use centralized style with font
                    else:
                        self.movement_combo = ttk.Combobox(filter_frame, textvariable=self.movement_var, 
                                                    values=movements, state="readonly", width=12, font=("Arial", 16))  # Larger font and width
        self.movement_combo.grid(row=2, column=1, sticky=tk.W, padx=(0, 20), pady=8, ipady=10)  # More padding and internal padding
        
        # Buttons in a more compact arrangement
        if self.styles:
            generate_btn = ttk.Button(filter_frame, text="Generate", command=self.generate_general_report, style="Primary.TButton")
            excel_btn = ttk.Button(filter_frame, text="Excel", command=self.export_general_to_excel, style="Primary.TButton")
            pdf_btn = ttk.Button(filter_frame, text="PDF", command=self.export_general_to_pdf, style="Primary.TButton")
        else:
            generate_btn = ttk.Button(filter_frame, text="Generate", command=self.generate_general_report, style="Accent.TButton")
            excel_btn = ttk.Button(filter_frame, text="Excel", command=self.export_general_to_excel, style="Accent.TButton")
            pdf_btn = ttk.Button(filter_frame, text="PDF", command=self.export_general_to_pdf, style="Accent.TButton")
        
        generate_btn.grid(row=2, column=2, sticky=tk.W, padx=(0, 2), pady=2)  # Reduced horizontal padding
        excel_btn.grid(row=2, column=3, sticky=tk.W, padx=(0, 2), pady=2)    # Reduced horizontal padding
        pdf_btn.grid(row=2, column=4, sticky=tk.W, padx=(0, 2), pady=2)      # Reduced horizontal padding
        
        # Add refresh button
        if self.styles:
            refresh_btn = ttk.Button(filter_frame, text="Refresh", command=self.refresh_data, style="Primary.TButton")
        else:
            refresh_btn = ttk.Button(filter_frame, text="Refresh", command=self.refresh_data, style="Accent.TButton")
        refresh_btn.grid(row=2, column=5, sticky=tk.W, padx=(0, 2), pady=2)
        
        # Configure grid weights for responsive layout
        filter_frame.columnconfigure(6, weight=1)
        
        # Report results frame with full-screen layout
        results_frame = ttk.Frame(general_frame, relief="solid", borderwidth=1)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for report results with full-screen layout and visible borders
        v_scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(results_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.general_report_tree = ttk.Treeview(results_frame,
                                               columns=('Date', 'Item', 'Category', 'Movement', 'Quantity', 
                                                       'Unit', 'Vendor/Line', 'Bill/DC No', 'Remarks'),
                                               show='headings',
                                               yscrollcommand=v_scrollbar.set,
                                               xscrollcommand=h_scrollbar.set)
        
        # Define headings
        self.general_report_tree.heading('Date', text='Date')
        self.general_report_tree.heading('Item', text='Item')
        self.general_report_tree.heading('Category', text='Category')
        self.general_report_tree.heading('Movement', text='Movement')
        self.general_report_tree.heading('Quantity', text='Quantity')
        self.general_report_tree.heading('Unit', text='Unit')
        self.general_report_tree.heading('Vendor/Line', text='Vendor/Line')
        self.general_report_tree.heading('Bill/DC No', text='Bill/DC No')
        self.general_report_tree.heading('Remarks', text='Remarks')
        
        # Define column widths to utilize full space with center alignment for specific columns
        self.general_report_tree.column('Date', width=100, minwidth=80)
        self.general_report_tree.column('Item', width=150, minwidth=120)
        self.general_report_tree.column('Category', width=120, minwidth=100)
        self.general_report_tree.column('Movement', width=80, minwidth=60, anchor='center')
        self.general_report_tree.column('Quantity', width=80, minwidth=60, anchor='center')
        self.general_report_tree.column('Unit', width=60, minwidth=50, anchor='center')
        self.general_report_tree.column('Vendor/Line', width=150, minwidth=120)
        self.general_report_tree.column('Bill/DC No', width=100, minwidth=80, anchor='center')
        self.general_report_tree.column('Remarks', width=200, minwidth=150)
        
        # Pack treeview to fill available space
        self.general_report_tree.pack(fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        v_scrollbar.config(command=self.general_report_tree.yview)
        h_scrollbar.config(command=self.general_report_tree.xview)

    def create_line_issue_report_tab(self):
        line_frame = ttk.Frame(self.notebook)
        self.notebook.add(line_frame, text="Line Issue Report")
        
        # Filters frame
        if self.styles:
            filter_frame = ttk.LabelFrame(line_frame, text="Filters", padding=10, style="Card.TFrame")
        else:
            filter_frame = ttk.LabelFrame(line_frame, text="Filters", style="Card.TLabelframe", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Create a more compact grid layout for better space utilization
        # Row 1: Date range filters
        ttk.Label(filter_frame, text="From Date:", font=("Arial", 14)).grid(row=0, column=0, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.line_from_date_entry = ttk.Entry(filter_frame, width=15, font=("Arial", 14))  # Larger font and width
        self.line_from_date_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 20), pady=8, ipady=8)  # More padding and internal padding
        self.line_from_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        # Ensure the entry is properly enabled and bind focus events
        self.line_from_date_entry.configure(state='normal')
        self.line_from_date_entry.bind('<FocusIn>', lambda e: self.line_from_date_entry.configure(state='normal'))
        
        ttk.Label(filter_frame, text="To Date:", font=("Arial", 14)).grid(row=0, column=2, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.line_to_date_entry = ttk.Entry(filter_frame, width=15, font=("Arial", 14))  # Larger font and width
        self.line_to_date_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 20), pady=8, ipady=8)  # More padding and internal padding
        self.line_to_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        # Ensure the entry is properly enabled and bind focus events
        self.line_to_date_entry.configure(state='normal')
        self.line_to_date_entry.bind('<FocusIn>', lambda e: self.line_to_date_entry.configure(state='normal'))
        
        # Row 2: Line and Item filters
        ttk.Label(filter_frame, text="Production Line:", font=("Arial", 14)).grid(row=1, column=0, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.line_report_line_var = tk.StringVar()
        # Define line names
        line_names = ["All"] + [line[1] for line in self.production_lines]
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.line_report_line_combo = create_robust_dropdown(filter_frame, values=line_names, width=22,
                                                                on_select=self.on_line_report_line_select)
            self.line_report_line_combo.set("All")
        except:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.line_report_line_combo = create_searchable_combobox(filter_frame, values=line_names, width=22)
                self.line_report_line_combo.set("All")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.line_report_line_combo = create_custom_combobox(filter_frame, textvariable=self.line_report_line_var, 
                                                                           state="readonly", width=22, style="TCombobox")  # Use centralized style
                    else:
                        self.line_report_line_combo = create_custom_combobox(filter_frame, textvariable=self.line_report_line_var, 
                                                                           state="readonly", width=22, font=("Arial", 16))  # Larger font and width
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.line_report_line_combo = ttk.Combobox(filter_frame, textvariable=self.line_report_line_var, 
                                                                        state="readonly", width=22, style="TCombobox")  # Use centralized style
                    else:
                        self.line_report_line_combo = ttk.Combobox(filter_frame, textvariable=self.line_report_line_var, 
                                                                        state="readonly", width=22, font=("Arial", 16))  # Larger font and width
        self.line_report_line_combo.grid(row=1, column=1, sticky=tk.W, padx=(0, 20), pady=8, ipady=10)  # More padding and internal padding
        
        ttk.Label(filter_frame, text="Item:", font=("Arial", 14)).grid(row=1, column=2, sticky=tk.W, padx=(0, 15), pady=8)  # Larger font and padding
        self.line_report_item_var = tk.StringVar()
        # Define item names
        item_names = ["All"] + [item[1] for item in self.items]
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.line_report_item_combo = create_robust_dropdown(filter_frame, values=item_names, width=22,
                                                                on_select=self.on_line_report_item_select)
            self.line_report_item_combo.set("All")
        except:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.line_report_item_combo = create_searchable_combobox(filter_frame, values=item_names, width=22)
                self.line_report_item_combo.set("All")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.line_report_item_combo = create_custom_combobox(filter_frame, textvariable=self.line_report_item_var, 
                                                                           state="readonly", width=22, style="TCombobox")  # Use centralized style
                    else:
                        self.line_report_item_combo = create_custom_combobox(filter_frame, textvariable=self.line_report_item_var, 
                                                                           state="readonly", width=22, font=("Arial", 16))  # Larger font and width
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.line_report_item_combo = ttk.Combobox(filter_frame, textvariable=self.line_report_item_var, 
                                                                        state="readonly", width=22, style="TCombobox")  # Use centralized style
                    else:
                        self.line_report_item_combo = ttk.Combobox(filter_frame, textvariable=self.line_report_item_var, 
                                                                        state="readonly", width=22, font=("Arial", 16))  # Larger font and width
        self.line_report_item_combo.grid(row=1, column=3, sticky=tk.W, padx=(0, 20), pady=8, ipady=10)  # More padding and internal padding
        
        # Generate button
        if self.styles:
            line_generate_btn = ttk.Button(filter_frame, text="Generate Report", command=self.generate_line_report, style="Primary.TButton")
            line_excel_btn = ttk.Button(filter_frame, text="Excel", command=self.export_line_to_excel, style="Primary.TButton")
            line_pdf_btn = ttk.Button(filter_frame, text="PDF", command=self.export_line_to_pdf, style="Primary.TButton")
        else:
            line_generate_btn = ttk.Button(filter_frame, text="Generate Report", command=self.generate_line_report, style="Accent.TButton")
            line_excel_btn = ttk.Button(filter_frame, text="Excel", command=self.export_line_to_excel, style="Accent.TButton")
            line_pdf_btn = ttk.Button(filter_frame, text="PDF", command=self.export_line_to_pdf, style="Accent.TButton")
        line_generate_btn.grid(row=1, column=4, sticky=tk.W, padx=(0, 2), pady=2)  # Reduced horizontal padding
        line_excel_btn.grid(row=1, column=5, sticky=tk.W, padx=(0, 2), pady=2)     # Reduced horizontal padding
        line_pdf_btn.grid(row=1, column=6, sticky=tk.W, padx=(0, 2), pady=2)      # Reduced horizontal padding
        
        # Configure grid weights for responsive layout
        filter_frame.columnconfigure(5, weight=1)
        
        # Report results frame with full-screen layout
        results_frame = ttk.Frame(line_frame, relief="solid", borderwidth=1)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for report results with full-screen layout and visible borders
        v_scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(results_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.line_report_tree = ttk.Treeview(results_frame,
                                            columns=('Date', 'Item', 'Quantity', 'Unit', 'Line', 'Remarks'),
                                            show='headings',
                                            yscrollcommand=v_scrollbar.set,
                                            xscrollcommand=h_scrollbar.set)
        
        # Define headings
        self.line_report_tree.heading('Date', text='Date')
        self.line_report_tree.heading('Item', text='Item')
        self.line_report_tree.heading('Quantity', text='Quantity')
        self.line_report_tree.heading('Unit', text='Unit')
        self.line_report_tree.heading('Line', text='Line')
        self.line_report_tree.heading('Remarks', text='Remarks')
        
        # Define column widths to utilize full space with center alignment for specific columns
        self.line_report_tree.column('Date', width=100, minwidth=80)
        self.line_report_tree.column('Item', width=150, minwidth=120)
        self.line_report_tree.column('Quantity', width=80, minwidth=60, anchor='center')
        self.line_report_tree.column('Unit', width=60, minwidth=50, anchor='center')
        self.line_report_tree.column('Line', width=150, minwidth=120)
        self.line_report_tree.column('Remarks', width=200, minwidth=150)
        
        # Pack treeview to fill available space
        self.line_report_tree.pack(fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        v_scrollbar.config(command=self.line_report_tree.yview)
        h_scrollbar.config(command=self.line_report_tree.xview)
    
    def load_data(self):
        """Load data for filters"""
        self.categories = get_all_categories()
        self.items = get_all_items()
        self.vendors = get_all_vendors()
        self.production_lines = get_all_production_lines()
        
        # Update comboboxes
        if hasattr(self, 'report_category_combo'):
            category_names = ["All"] + [cat[1] for cat in self.categories]
            # Check if combobox has set_values method (custom combobox)
            if hasattr(self.report_category_combo, 'set_values'):
                self.report_category_combo.set_values(category_names)  # type: ignore
            else:
                # Regular ttk.Combobox uses values configuration
                self.report_category_combo['values'] = category_names
            self.report_category_combo.set("All")
            # Ensure the combobox is properly enabled
            # For custom comboboxes, we need to check what methods are available
            try:
                # Try to configure the state directly
                self.report_category_combo.configure(state='normal')  # type: ignore
            except:
                # If that fails, try to set the state through dictionary access
                try:
                    self.report_category_combo['state'] = 'normal'
                except:
                    pass  # Some custom comboboxes may not support state changes
        
        if hasattr(self, 'report_item_combo'):
            item_names = ["All"] + [item[1] for item in self.items]
            # Check if combobox has set_values method (custom combobox)
            if hasattr(self.report_item_combo, 'set_values'):
                self.report_item_combo.set_values(item_names)  # type: ignore
            else:
                # Regular ttk.Combobox uses values configuration
                self.report_item_combo['values'] = item_names
            self.report_item_combo.set("All")
            # Ensure the combobox is properly enabled
            try:
                # Try to configure the state directly
                self.report_item_combo.configure(state='normal')  # type: ignore
            except:
                # If that fails, try to set the state through dictionary access
                try:
                    self.report_item_combo['state'] = 'normal'
                except:
                    pass  # Some custom comboboxes may not support state changes
        
        if hasattr(self, 'report_vendor_combo'):
            vendor_names = ["All"] + [vendor[1] for vendor in self.vendors]
            # Check if combobox has set_values method (custom combobox)
            if hasattr(self.report_vendor_combo, 'set_values'):
                self.report_vendor_combo.set_values(vendor_names)  # type: ignore
            else:
                # Regular ttk.Combobox uses values configuration
                self.report_vendor_combo['values'] = vendor_names
            self.report_vendor_combo.set("All")
            # Ensure the combobox is properly enabled
            try:
                # Try to configure the state directly
                self.report_vendor_combo.configure(state='normal')  # type: ignore
            except:
                # If that fails, try to set the state through dictionary access
                try:
                    self.report_vendor_combo['state'] = 'normal'
                except:
                    pass  # Some custom comboboxes may not support state changes
        
        if hasattr(self, 'line_report_line_combo'):
            line_names = ["All"] + [line[1] for line in self.production_lines]
            # Check if combobox has set_values method (custom combobox)
            if hasattr(self.line_report_line_combo, 'set_values'):
                self.line_report_line_combo.set_values(line_names)  # type: ignore
            else:
                # Regular ttk.Combobox uses values configuration
                self.line_report_line_combo['values'] = line_names
            self.line_report_line_combo.set("All")
            # Ensure the combobox is properly enabled
            try:
                # Try to configure the state directly
                self.line_report_line_combo.configure(state='normal')  # type: ignore
            except:
                # If that fails, try to set the state through dictionary access
                try:
                    self.line_report_line_combo['state'] = 'normal'
                except:
                    pass  # Some custom comboboxes may not support state changes
        
        if hasattr(self, 'line_report_item_combo'):
            item_names = ["All"] + [item[1] for item in self.items]
            # Check if combobox has set_values method (custom combobox)
            if hasattr(self.line_report_item_combo, 'set_values'):
                self.line_report_item_combo.set_values(item_names)  # type: ignore
            else:
                # Regular ttk.Combobox uses values configuration
                self.line_report_item_combo['values'] = item_names
            self.line_report_item_combo.set("All")
            # Ensure the combobox is properly enabled
            try:
                # Try to configure the state directly
                self.line_report_item_combo.configure(state='normal')  # type: ignore
            except:
                # If that fails, try to set the state through dictionary access
                try:
                    self.line_report_item_combo['state'] = 'normal'
                except:
                    pass  # Some custom comboboxes may not support state changes
    
    def generate_general_report(self):
        """Generate general store report"""
        # Clear existing items
        for item in self.general_report_tree.get_children():
            self.general_report_tree.delete(item)
        
        from_date = self.from_date_entry.get()
        to_date = self.to_date_entry.get()
        # Get values from the new combobox interface
        if hasattr(self, 'report_category_combo') and hasattr(self.report_category_combo, 'get'):
            category_name = self.report_category_combo.get()
        else:
            category_name = self.report_category_var.get()
        if hasattr(self, 'report_item_combo') and hasattr(self.report_item_combo, 'get'):
            item_name = self.report_item_combo.get()
        else:
            item_name = self.report_item_var.get()
        if hasattr(self, 'report_vendor_combo') and hasattr(self.report_vendor_combo, 'get'):
            vendor_name = self.report_vendor_combo.get()
        else:
            vendor_name = self.report_vendor_var.get()
        if hasattr(self, 'movement_combo') and hasattr(self.movement_combo, 'get'):
            movement = self.movement_combo.get()
        else:
            movement = self.movement_var.get()
        
        conn = get_db_connection()
        try:
            # Build query based on filters
            query = """
                SELECT 
                    t.transaction_date,
                    i.item_name,
                    c.category_name,
                    t.transaction_type,
                    t.quantity,
                    i.unit,
                    COALESCE(v.vendor_name, pl.line_name) as party_name,
                    t.bill_dc_no,
                    t.remarks
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                JOIN categories c ON i.category_id = c.id
                LEFT JOIN vendors v ON t.party_id = v.id AND t.transaction_type = 'IN'
                LEFT JOIN production_lines pl ON t.party_id = pl.id AND t.transaction_type = 'OUT'
                WHERE t.transaction_date BETWEEN ? AND ?
            """
            
            params = [from_date, to_date]
            
            # Add category filter
            if category_name and category_name != "All":
                query += " AND c.category_name = ?"
                params.append(category_name)
            
            # Add item filter
            if item_name and item_name != "All":
                query += " AND i.item_name = ?"
                params.append(item_name)
            
            # Add vendor/line filter
            if vendor_name and vendor_name != "All":
                query += " AND (v.vendor_name = ? OR pl.line_name = ?)"
                params.extend([vendor_name, vendor_name])
            
            # Add movement filter
            if movement != "BOTH":
                query += " AND t.transaction_type = ?"
                params.append(movement)
            
            query += " ORDER BY t.transaction_date DESC"
            
            transactions = conn.execute(query, params).fetchall()
            
            # Add transactions to treeview
            for transaction in transactions:
                # Convert None values to empty strings for display
                display_values = list(transaction[:8]) + [str(val) if val is not None else "" for val in transaction[8:]]
                self.general_report_tree.insert('', tk.END, values=display_values)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is released after report generation
            self.focus_set()
    
    def generate_line_report(self):
        """Generate line issue report"""
        # Clear existing items
        for item in self.line_report_tree.get_children():
            self.line_report_tree.delete(item)
        
        from_date = self.line_from_date_entry.get()
        to_date = self.line_to_date_entry.get()
        # Get values from the new combobox interface
        if hasattr(self, 'line_report_line_combo') and hasattr(self.line_report_line_combo, 'get'):
            line_name = self.line_report_line_combo.get()
        else:
            line_name = self.line_report_line_var.get()
        if hasattr(self, 'line_report_item_combo') and hasattr(self.line_report_item_combo, 'get'):
            item_name = self.line_report_item_combo.get()
        else:
            item_name = self.line_report_item_var.get()
        
        conn = get_db_connection()
        try:
            # Build query based on filters
            query = """
                SELECT 
                    t.transaction_date,
                    i.item_name,
                    t.quantity,
                    i.unit,
                    pl.line_name,
                    t.remarks
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                JOIN production_lines pl ON t.party_id = pl.id
                WHERE t.transaction_type = 'OUT'
                AND t.transaction_date BETWEEN ? AND ?
            """
            
            params = [from_date, to_date]
            
            # Add line filter
            if line_name and line_name != "All":
                query += " AND pl.line_name = ?"
                params.append(line_name)
            
            # Add item filter
            if item_name and item_name != "All":
                query += " AND i.item_name = ?"
                params.append(item_name)
            
            query += " ORDER BY t.transaction_date DESC"
            
            transactions = conn.execute(query, params).fetchall()
            
            # Add transactions to treeview
            for transaction in transactions:
                # Convert None values to empty strings for display
                display_values = list(transaction[:5]) + [str(val) if val is not None else "" for val in transaction[5:]]
                self.line_report_tree.insert('', tk.END, values=display_values)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is released after report generation
            self.focus_set()
    
    def export_general_to_excel(self):
        """Export general report to Excel format"""
        # Check if there's data to export
        children = self.general_report_tree.get_children()
        if not children:
            messagebox.showwarning("Export Warning", "No data to export. Please generate a report first.")
            return
        
        # Ask user for file location
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Save Excel Report As"
        )
        
        if not filename:
            return  # User cancelled
        
        try:
            # Get data from treeview
            columns = ['Date', 'Item', 'Category', 'Movement', 'Quantity', 'Unit', 'Vendor/Line', 'Bill/DC No', 'Remarks']
            data = []
            
            for child in children:
                values = self.general_report_tree.item(child)['values']
                data.append(list(values))
            
            # Create DataFrame and export to Excel
            df = pd.DataFrame(data, columns=columns)
            df.to_excel(filename, index=False)
            
            messagebox.showinfo("Export Success", f"Report exported successfully to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export report: {str(e)}")
        finally:
            # Ensure focus is released after export
            self.focus_set()
    
    def export_general_to_pdf(self):
        """Export general report to PDF format"""
        # Check if there's data to export
        children = self.general_report_tree.get_children()
        if not children:
            messagebox.showwarning("Export Warning", "No data to export. Please generate a report first.")
            return
        
        # Ask user for file location
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Save PDF Report As"
        )
        
        if not filename:
            return  # User cancelled
        
        try:
            # Get data from treeview
            columns = ['Date', 'Item', 'Category', 'Movement', 'Quantity', 'Unit', 'Vendor/Line', 'Bill/DC No', 'Remarks']
            data = [columns]  # Include headers as first row
            
            for child in children:
                values = self.general_report_tree.item(child)['values']
                data.append(list(values))
            
            # Create PDF
            doc = SimpleDocTemplate(filename, pagesize=letter)
            elements = []
            
            # Add title
            styles = getSampleStyleSheet()
            title = Paragraph("Store Maintenance - General Report", styles['Title'])
            elements.append(title)
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            doc.build(elements)
            
            messagebox.showinfo("Export Success", f"Report exported successfully to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export report: {str(e)}")
        finally:
            # Ensure focus is released after export
            self.focus_set()
    
    def export_line_to_excel(self):
        """Export line issue report to Excel format"""
        # Check if there's data to export
        children = self.line_report_tree.get_children()
        if not children:
            messagebox.showwarning("Export Warning", "No data to export. Please generate a report first.")
            return
        
        # Ask user for file location
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Save Excel Report As"
        )
        
        if not filename:
            return  # User cancelled
        
        try:
            # Get data from treeview
            columns = ['Date', 'Item', 'Quantity', 'Unit', 'Line', 'Remarks']
            data = []
            
            for child in children:
                values = self.line_report_tree.item(child)['values']
                data.append(list(values))
            
            # Create DataFrame and export to Excel
            df = pd.DataFrame(data, columns=columns)
            df.to_excel(filename, index=False)
            
            messagebox.showinfo("Export Success", f"Report exported successfully to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export report: {str(e)}")
        finally:
            # Ensure focus is released after export
            self.focus_set()
    
    def export_line_to_pdf(self):
        """Export line issue report to PDF format"""
        # Check if there's data to export
        children = self.line_report_tree.get_children()
        if not children:
            messagebox.showwarning("Export Warning", "No data to export. Please generate a report first.")
            return
        
        # Ask user for file location
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Save PDF Report As"
        )
        
        if not filename:
            return  # User cancelled
        
        try:
            # Get data from treeview
            columns = ['Date', 'Item', 'Quantity', 'Unit', 'Line', 'Remarks']
            data = [columns]  # Include headers as first row
            
            for child in children:
                values = self.line_report_tree.item(child)['values']
                data.append(list(values))
            
            # Create PDF
            doc = SimpleDocTemplate(filename, pagesize=letter)
            elements = []
            
            # Add title
            styles = getSampleStyleSheet()
            title = Paragraph("Store Maintenance - Line Issue Report", styles['Title'])
            elements.append(title)
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            doc.build(elements)
            
            messagebox.showinfo("Export Success", f"Report exported successfully to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export report: {str(e)}")
        finally:
            # Ensure focus is released after export
            self.focus_set()
    
    def refresh_data(self):
        """Refresh report data and reset all filter values to default state"""
        # Load fresh data for comboboxes
        self.load_data()
        
        # Reset date entries to current date
        current_date = datetime.now().strftime("%Y-%m-%d")
        if hasattr(self, 'from_date_entry'):
            self.from_date_entry.delete(0, tk.END)
            self.from_date_entry.insert(0, current_date)
            # Ensure the entry is properly enabled
            self.from_date_entry.configure(state='normal')
        if hasattr(self, 'to_date_entry'):
            self.to_date_entry.delete(0, tk.END)
            self.to_date_entry.insert(0, current_date)
            # Ensure the entry is properly enabled
            self.to_date_entry.configure(state='normal')
        if hasattr(self, 'line_from_date_entry'):
            self.line_from_date_entry.delete(0, tk.END)
            self.line_from_date_entry.insert(0, current_date)
            # Ensure the entry is properly enabled
            self.line_from_date_entry.configure(state='normal')
        if hasattr(self, 'line_to_date_entry'):
            self.line_to_date_entry.delete(0, tk.END)
            self.line_to_date_entry.insert(0, current_date)
            # Ensure the entry is properly enabled
            self.line_to_date_entry.configure(state='normal')
        
        # Clear report results
        if hasattr(self, 'general_report_tree'):
            for item in self.general_report_tree.get_children():
                self.general_report_tree.delete(item)
        if hasattr(self, 'line_report_tree'):
            for item in self.line_report_tree.get_children():
                self.line_report_tree.delete(item)
        
        # Ensure focus is properly managed after refresh
        self.focus_set()
