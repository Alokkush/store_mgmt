import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import get_db_connection, get_all_items, get_all_vendors

class CheckInFrame(ttk.Frame):
    def __init__(self, parent, styles=None, main_app=None):
        super().__init__(parent)
        
        # Store reference to the centralized styles
        self.styles = styles
        # Store reference to the main application
        self.main_app = main_app
        
        self.items = []
        self.vendors = []
        self.transaction_data = None
        self.load_data()
        
        # Create widgets
        self.create_widgets()
        self.load_transactions()
    
    def load_data(self):
        """Load items and vendors from database"""
        self.items = get_all_items()
        self.vendors = get_all_vendors()
    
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
        
        # Header with reduced padding
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, padx=10, pady=5)  # Reduced padding
        
        if self.styles:
            header_label = ttk.Label(header_frame, text="Material Check-In", style="H2.TLabel")
        else:
            header_label = ttk.Label(header_frame, text="Material Check-In", font=("Arial", 14, "bold"))
        header_label.pack(side=tk.LEFT)
        
        # Add New button with reduced padding
        if self.styles:
            add_btn = ttk.Button(header_frame, text="Add New Check-In Record", style="Primary.TButton", command=self.open_transaction_dialog)
            refresh_btn = ttk.Button(header_frame, text="Refresh", style="Primary.TButton", command=self.refresh_data)
        else:
            add_btn = ttk.Button(header_frame, text="Add New Check-In Record", style="Accent.TButton", command=self.open_transaction_dialog)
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
        
        # Treeview for check-in transactions with full-screen layout
        tree_frame = ttk.Frame(main_frame, relief="solid", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)  # Full expansion
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview with full-screen layout and visible borders
        self.tree = ttk.Treeview(tree_frame, 
                                columns=('ID', 'Date', 'Item', 'Quantity', 'Unit', 'Vendor', 'Bill/DC No', 'Remarks'),
                                show='headings',
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set,
                                selectmode='browse')  # Enable gridlines simulation
        
        # Define headings
        self.tree.heading('ID', text='ID')
        self.tree.heading('Date', text='Date')
        self.tree.heading('Item', text='Item')
        self.tree.heading('Quantity', text='Quantity')
        self.tree.heading('Unit', text='Unit')
        self.tree.heading('Vendor', text='Vendor')
        self.tree.heading('Bill/DC No', text='Bill/DC No')
        self.tree.heading('Remarks', text='Remarks')
        
        # Define column widths to utilize full space with center alignment for specific columns
        self.tree.column('ID', width=50, minwidth=50)
        self.tree.column('Date', width=100, minwidth=80)
        self.tree.column('Item', width=150, minwidth=120)
        self.tree.column('Quantity', width=80, minwidth=60, anchor='center')
        self.tree.column('Unit', width=60, minwidth=50, anchor='center')
        self.tree.column('Vendor', width=150, minwidth=120)
        self.tree.column('Bill/DC No', width=100, minwidth=80, anchor='center')
        self.tree.column('Remarks', width=200, minwidth=150)
        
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
    
    def open_transaction_dialog(self, transaction_data=None):
        """Open dialog to add/edit a transaction"""
        self.transaction_data = transaction_data
        dialog_title = "Edit Check-In Record" if transaction_data else "Add New Check-In Record"
        
        self.transaction_dialog = tk.Toplevel(self)
        self.transaction_dialog.title(dialog_title)
        # Set dialog to maximized window
        self.transaction_dialog.state('zoomed')  # Maximize the window
        # self.transaction_dialog.transient(self)
        self.transaction_dialog.grab_set()
        
        # Create a canvas and scrollbar for the dialog
        canvas = tk.Canvas(self.transaction_dialog)
        scrollbar = ttk.Scrollbar(self.transaction_dialog, orient="vertical", command=canvas.yview)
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
        
        # Form fields arranged in a more compact grid layout
        # Row 1: Date and Item side by side
        ttk.Label(scrollable_frame, text="Date:", font=("Arial", 14)).grid(row=0, column=0, sticky=tk.W, padx=(35, 15), pady=15)  # Larger font and padding
        self.date_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=20)  # Larger font and width
        self.date_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 25), pady=15, ipady=8)  # More padding and internal padding
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        ttk.Label(scrollable_frame, text="Item:", font=("Arial", 14)).grid(row=0, column=2, sticky=tk.W, padx=(0, 15), pady=15)  # Larger font and padding
        self.item_var = tk.StringVar()
        item_names = [item[1] for item in self.items]  # Extract item names
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.item_combo = create_robust_dropdown(scrollable_frame, values=item_names, width=35,
                                                   on_select=self.on_item_select)
            # Set initial value if editing
            if transaction_data:
                # Find item name by ID
                item_name = ""
                for item in self.items:
                    if item[0] == transaction_data[2]:  # item_id
                        item_name = item[1]
                        break
                self.item_combo.set(item_name)
            elif item_names:
                self.item_combo.set(item_names[0] if item_names else "")
        except Exception as e:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.item_combo = create_searchable_combobox(scrollable_frame, values=item_names, width=35)
                # Set initial value if editing
                if transaction_data:
                    # Find item name by ID
                    item_name = ""
                    for item in self.items:
                        if item[0] == transaction_data[2]:  # item_id
                            item_name = item[1]
                            break
                    self.item_combo.set(item_name)
                elif item_names:
                    self.item_combo.set(item_names[0] if item_names else "")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.item_combo = create_custom_combobox(scrollable_frame, textvariable=self.item_var, 
                                                       values=item_names, state="readonly", style="TCombobox", width=35)  # Use centralized style
                    else:
                        self.item_combo = create_custom_combobox(scrollable_frame, textvariable=self.item_var, 
                                                       values=item_names, state="readonly", font=("Arial", 16), width=35)  # Increased width for better visibility
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.item_combo = ttk.Combobox(scrollable_frame, textvariable=self.item_var, 
                                                     values=item_names, state="readonly", style="TCombobox", width=35, font=("Arial", 16))  # Use centralized style with font
                    else:
                        self.item_combo = ttk.Combobox(scrollable_frame, textvariable=self.item_var, 
                                                     values=item_names, state="readonly", font=("Arial", 16), width=35)  # Increased width for better visibility
        self.item_combo.grid(row=0, column=3, sticky=tk.W, padx=(0, 35), pady=15, ipady=10)  # Increased internal padding
        
        # Row 2: Quantity and Vendor side by side
        ttk.Label(scrollable_frame, text="Quantity:", font=("Arial", 14)).grid(row=1, column=0, sticky=tk.W, padx=(35, 15), pady=15)  # Larger font and padding
        self.quantity_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=20)  # Larger font and width
        self.quantity_entry.grid(row=1, column=1, sticky=tk.W, padx=(0, 25), pady=15, ipady=10)  # Increased internal padding
        
        ttk.Label(scrollable_frame, text="Vendor:", font=("Arial", 14)).grid(row=1, column=2, sticky=tk.W, padx=(0, 15), pady=15)  # Larger font and padding
        self.vendor_var = tk.StringVar()
        vendor_names = [vendor[1] for vendor in self.vendors]  # Extract vendor names
        # Use the new robust dropdown to avoid focus issues
        try:
            from utils.robust_dropdown import create_robust_dropdown
            self.vendor_combo = create_robust_dropdown(scrollable_frame, values=vendor_names, width=35,
                                                     on_select=self.on_vendor_select)
            # Set initial value if editing
            if transaction_data:
                # Find vendor name by ID
                vendor_name = ""
                for vendor in self.vendors:
                    if vendor[0] == transaction_data[5]:  # party_id (vendor_id)
                        vendor_name = vendor[1]
                        break
                self.vendor_combo.set(vendor_name)
            elif vendor_names:
                self.vendor_combo.set(vendor_names[0] if vendor_names else "")
        except Exception as e:
            # Fallback to searchable combobox if robust dropdown is not available
            try:
                from utils.search_combo_final import create_searchable_combobox
                self.vendor_combo = create_searchable_combobox(scrollable_frame, values=vendor_names, width=35)
                # Set initial value if editing
                if transaction_data:
                    # Find vendor name by ID
                    vendor_name = ""
                    for vendor in self.vendors:
                        if vendor[0] == transaction_data[5]:  # party_id (vendor_id)
                            vendor_name = vendor[1]
                            break
                    self.vendor_combo.set(vendor_name)
                elif vendor_names:
                    self.vendor_combo.set(vendor_names[0] if vendor_names else "")
            except:
                # Fallback to custom combobox if searchable combobox is not available
                try:
                    from utils.custom_combobox import create_custom_combobox
                    if self.styles:
                        self.vendor_combo = create_custom_combobox(scrollable_frame, textvariable=self.vendor_var, 
                                                        values=vendor_names, state="readonly", style="TCombobox", width=35)  # Use centralized style
                    else:
                        self.vendor_combo = create_custom_combobox(scrollable_frame, textvariable=self.vendor_var, 
                                                        values=vendor_names, state="readonly", font=("Arial", 16), width=35)  # Increased width for better visibility
                except:
                    # Fallback to regular combobox if custom combobox is not available
                    if self.styles:
                        self.vendor_combo = ttk.Combobox(scrollable_frame, textvariable=self.vendor_var, 
                                                       values=vendor_names, state="readonly", style="TCombobox", width=35, font=("Arial", 16))  # Use centralized style with font
                    else:
                        self.vendor_combo = ttk.Combobox(scrollable_frame, textvariable=self.vendor_var, 
                                                       values=vendor_names, state="readonly", font=("Arial", 16), width=35)  # Increased width for better visibility
        self.vendor_combo.grid(row=1, column=3, sticky=tk.W, padx=(0, 35), pady=15, ipady=10)  # Increased internal padding
        
        # Row 3: Bill/DC No (full width)
        ttk.Label(scrollable_frame, text="Bill/DC No:", font=("Arial", 14)).grid(row=2, column=0, sticky=tk.W, padx=(35, 15), pady=15)  # Larger font and padding
        self.bill_dc_entry = ttk.Entry(scrollable_frame, font=("Arial", 14), width=45)  # Larger font and width
        self.bill_dc_entry.grid(row=2, column=1, columnspan=3, sticky=tk.EW, padx=(0, 35), pady=15, ipady=8)  # More padding and internal padding
        
        # Row 4: Remarks (full width)
        ttk.Label(scrollable_frame, text="Remarks:", font=("Arial", 14)).grid(row=3, column=0, sticky=tk.W, padx=(35, 15), pady=15)  # Larger font and padding
        self.remarks_entry = tk.Text(scrollable_frame, height=4, font=("Arial", 14))  # Larger font and height
        self.remarks_entry.grid(row=3, column=1, columnspan=3, sticky=tk.EW, padx=(0, 35), pady=15)  # More padding
        
        # Pre-fill fields if editing
        if transaction_data:
            # Find item and vendor names by ID
            item_name = ""
            vendor_name = ""
            
            for item in self.items:
                if item[0] == transaction_data[2]:  # item_id
                    item_name = item[1]
                    break
            
            for vendor in self.vendors:
                if vendor[0] == transaction_data[5]:  # party_id (vendor_id)
                    vendor_name = vendor[1]
                    break
            
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, transaction_data[1])  # date
            self.item_var.set(item_name)
            self.quantity_entry.insert(0, transaction_data[3])  # quantity
            self.vendor_var.set(vendor_name)
            self.bill_dc_entry.insert(0, transaction_data[6])  # bill_dc_no
            self.remarks_entry.insert(1.0, transaction_data[7])  # remarks
        
        # Configure grid weights for responsive layout
        scrollable_frame.columnconfigure(1, weight=1)
        scrollable_frame.columnconfigure(3, weight=1)
        
        # Buttons centered at the bottom
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.grid(row=4, column=0, columnspan=4, pady=20, padx=35, sticky=tk.EW)  # More padding
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)
        
        if self.styles:
            self.save_btn = ttk.Button(button_frame, text="Save", command=self.save, style="Primary.TButton")
            self.save_btn.grid(row=0, column=0, padx=10, pady=10)  # Larger padding
            
            if transaction_data:
                self.delete_btn = ttk.Button(button_frame, text="Delete", command=self.delete, style="Danger.TButton")
                self.delete_btn.grid(row=0, column=1, padx=10, pady=10)  # Larger padding
            else:
                self.cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.transaction_dialog.destroy, style="Secondary.TButton")
                self.cancel_btn.grid(row=0, column=1, padx=10, pady=10)  # Larger padding
                
            # Add a close button in all cases
            close_btn = ttk.Button(button_frame, text="Close", command=self.transaction_dialog.destroy, style="Secondary.TButton")
            close_btn.grid(row=0, column=2, padx=10, pady=10)  # Larger padding
        else:
            self.save_btn = ttk.Button(button_frame, text="Save", command=self.save, style="Accent.TButton")
            self.save_btn.grid(row=0, column=0, padx=10, pady=10)  # Larger padding
            
            if transaction_data:
                self.delete_btn = ttk.Button(button_frame, text="Delete", command=self.delete, style="Accent.TButton")
                self.delete_btn.grid(row=0, column=1, padx=10, pady=10)  # Larger padding
            else:
                self.cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.transaction_dialog.destroy, style="Accent.TButton")
                self.cancel_btn.grid(row=0, column=1, padx=10, pady=10)  # Larger padding
                
            # Add a close button in all cases
            close_btn = ttk.Button(button_frame, text="Close", command=self.transaction_dialog.destroy, style="Accent.TButton")
            close_btn.grid(row=0, column=2, padx=10, pady=10)  # Larger padding
    
    def save(self):
        """Save the transaction to the database"""
        # Get values from form fields
        date = self.date_entry.get().strip()
        # Get item name from the new combobox interface
        if hasattr(self, 'item_combo') and hasattr(self.item_combo, 'get'):
            item_name = self.item_combo.get().strip()
        else:
            item_name = self.item_var.get().strip()
        quantity_str = self.quantity_entry.get().strip()
        # Get vendor name from the new combobox interface
        if hasattr(self, 'vendor_combo') and hasattr(self.vendor_combo, 'get'):
            vendor_name = self.vendor_combo.get().strip()
        else:
            vendor_name = self.vendor_var.get().strip()
        bill_dc_no = self.bill_dc_entry.get().strip() or None
        remarks = self.remarks_entry.get(1.0, tk.END).strip() or None
        
        # Validation
        if not date or not item_name or not quantity_str or not vendor_name:
            messagebox.showerror("Error", "Please fill in all required fields!")
            return
        
        try:
            quantity = float(quantity_str)
        except ValueError:
            messagebox.showerror("Error", "Quantity must be a valid number!")
            return
        
        # Find item and vendor IDs
        item_id = None
        vendor_id = None
        unit = None  # Initialize unit variable
        
        for item in self.items:
            if item[1] == item_name:  # Match by name
                item_id = item[0]
                # Also get the unit from the item
                unit = item[4] if len(item) > 4 else None  # Get unit from item data
                break
        
        for vendor in self.vendors:
            if vendor[1] == vendor_name:  # Match by name
                vendor_id = vendor[0]
                break
        
        if item_id is None or vendor_id is None:
            messagebox.showerror("Error", "Invalid item or vendor selected!")
            return
        
        conn = get_db_connection()
        try:
            if self.transaction_data:
                # Update existing transaction
                conn.execute("""
                    UPDATE transactions 
                    SET transaction_date=?, item_id=?, quantity=?, unit=?, transaction_type='IN', party_id=?, bill_dc_no=?, remarks=?
                    WHERE id=?
                """, (date, item_id, quantity, unit, vendor_id, bill_dc_no, remarks, self.transaction_data[0]))
                conn.commit()
                messagebox.showinfo("Success", "Check-in record updated successfully!")
            else:
                # Insert new transaction
                conn.execute("""
                    INSERT INTO transactions (transaction_date, item_id, quantity, unit, transaction_type, party_id, bill_dc_no, remarks)
                    VALUES (?, ?, ?, ?, 'IN', ?, ?, ?)
                """, (date, item_id, quantity, unit, vendor_id, bill_dc_no, remarks))
                conn.commit()
                messagebox.showinfo("Success", "Check-in record added successfully!")
            
            self.transaction_dialog.destroy()
            self.load_transactions()
            
            # Refresh related modules
            self.refresh_related_modules()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save check-in record: {str(e)}")
        finally:
            conn.close()
            # Ensure focus is properly managed after save operation
            if hasattr(self, 'transaction_dialog'):
                self.transaction_dialog.focus_set()
    
    def on_item_select(self, value):
        """Handle item selection from dropdown"""
        # This method is called when an item is selected from the dropdown
        # We don't need to do anything special here, but the method must exist
        pass
    
    def on_vendor_select(self, value):
        """Handle vendor selection from dropdown"""
        # This method is called when a vendor is selected from the dropdown
        # We don't need to do anything special here, but the method must exist
        pass
    
    def delete(self):
        """Delete the transaction from the database"""
        if not self.transaction_data:
            return
        
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this check-in record? This action cannot be undone.")
        if result:
            conn = get_db_connection()
            try:
                conn.execute("DELETE FROM transactions WHERE id=?", (self.transaction_data[0],))
                conn.commit()
                messagebox.showinfo("Success", "Check-in record deleted successfully!")
                self.transaction_dialog.destroy()
                self.load_transactions()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete check-in record: {str(e)}")
            finally:
                conn.close()
    
    def on_item_double_click(self, event):
        """Handle double-click on a transaction to edit it"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            # Find item and vendor IDs by name
            item_id = None
            vendor_id = None
            
            for item in self.items:
                if item[1] == values[2]:  # Match by name
                    item_id = item[0]
                    break
            
            for vendor in self.vendors:
                if vendor[1] == values[5]:  # Match by name
                    vendor_id = vendor[0]
                    break
            
            transaction_data = (
                values[0],  # id
                values[1],  # date
                item_id,    # item_id
                values[3],  # quantity
                values[4],  # unit
                vendor_id,  # vendor_id
                values[6],  # bill_dc_no
                values[7]   # remarks
            )
            self.open_transaction_dialog(transaction_data)
    
    def load_transactions(self):
        """Load transactions from database into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            transactions = conn.execute("""
                SELECT t.id, t.transaction_date, i.item_name, t.quantity, i.unit, v.vendor_name, t.bill_dc_no, t.remarks
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                JOIN vendors v ON t.party_id = v.id
                WHERE t.transaction_type = 'IN'
                ORDER BY t.transaction_date DESC
            """).fetchall()
            for transaction in transactions:
                # Convert None values to empty strings for display
                display_values = list(transaction[:6]) + [str(val) if val is not None else "" for val in transaction[6:]]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def on_search_change(self, *args):
        """Filter transactions based on search term"""
        search_term = self.search_var.get().lower()
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        try:
            if search_term:
                transactions = conn.execute("""
                    SELECT t.id, t.transaction_date, i.item_name, t.quantity, i.unit, v.vendor_name, t.bill_dc_no, t.remarks
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    JOIN vendors v ON t.party_id = v.id
                    WHERE t.transaction_type = 'IN'
                    AND (t.transaction_date LIKE ? OR i.item_name LIKE ? OR v.vendor_name LIKE ? OR t.bill_dc_no LIKE ? OR t.remarks LIKE ?)
                    ORDER BY t.transaction_date DESC
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%")).fetchall()
            else:
                transactions = conn.execute("""
                    SELECT t.id, t.transaction_date, i.item_name, t.quantity, i.unit, v.vendor_name, t.bill_dc_no, t.remarks
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    JOIN vendors v ON t.party_id = v.id
                    WHERE t.transaction_type = 'IN'
                    ORDER BY t.transaction_date DESC
                """).fetchall()
            
            for transaction in transactions:
                # Convert None values to empty strings for display
                display_values = list(transaction[:6]) + [str(val) if val is not None else "" for val in transaction[6:]]
                self.tree.insert('', tk.END, values=display_values)
        finally:
            conn.close()
    
    def refresh_data(self):
        self.load_data()
        self.load_transactions()
    

    
    def refresh_related_modules(self):
        """Refresh related modules after adding a transaction"""
        # Try to refresh inventory, reports, and items modules if they exist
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
                
                # Refresh items module
                items_frame = self.main_app.frames.get('items')
                if items_frame and hasattr(items_frame, 'refresh_data'):
                    items_frame.refresh_data()
        except Exception as e:
            print(f"Warning: Could not refresh related modules: {e}")
