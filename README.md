# Store Maintenance — Store & Inventory Management System

A desktop **Store & Inventory Management System** built with **Python**, **Tkinter**, and **SQLite**. Designed for manufacturing and maintenance stores to track items, categories, vendors, production lines, stock check-ins/check-outs, real-time inventory levels, and exportable reports (Excel & PDF).

---

## Features

- **Dashboard**:
  - Summary statistic cards for overall store activity.
  - Category/stock distribution pie chart powered by `matplotlib`.
  - Low-stock item alerts based on configured minimum stock thresholds.
- **Master Data Management**:
  - **Categories**: Create, edit, search, and delete item categories.
  - **Items**: Manage item names, categories, units, descriptions, and minimum/maximum stock levels.
  - **Vendors**: Maintain supplier details (vendor name, contact person, phone, email, address).
  - **Production Lines**: Manage production lines / departments for stock issuance.
- **Stock Transactions**:
  - **Check-In (`IN`)**: Record incoming stock from vendors with bill/DC number, batch number, expiry date, quantity, and remarks.
  - **Check-Out (`OUT`)**: Issue stock to production lines with transaction tracking and remarks.
- **Inventory View**:
  - Live stock balance calculation across all items with search and category filtering.
- **Reports & Exports**:
  - **General Store Report**: Filter by date range, category, item, vendor, and movement type (`IN`/`OUT`).
  - **Line Issue Report**: Track stock issued per production line and item.
  - Export reports directly to **Excel (`.xlsx`)** via `pandas` / `openpyxl` and **PDF (`.pdf`)** via `reportlab`.
- **Settings & Security**:
  - **PIN Protection**: 6-digit PIN lock on startup (default PIN: `123456`, changeable in Settings).
  - **Appearance**: Switch between Light and Dark themes and adjust font sizes.
  - **Database Stats**: View table record counts and database status.
  - **License Management**: Built-in license & secret PIN configuration (`Ctrl+Shift+L`).

---

## Tech Stack

- **Language**: Python 3.x
- **GUI**: `tkinter` & `tkinter.ttk` (custom centralized styling in `utils/styles.py`)
- **Database**: `sqlite3` (embedded local database `store.db`)
- **Data & Reporting**: `pandas`, `openpyxl`, `reportlab`, `matplotlib`
- **Packaging**: `pyinstaller`

---

## Project Structure

```text
store/
├── main.py                      # Application entry point, navigation & main window
├── database.py                  # SQLite connection and schema initialization
├── requirements.txt             # Python dependencies
├── simple_build.py              # Helper script to build Windows executable
├── StoreManagementSystem.spec   # PyInstaller build specification
├── modules/
│   ├── dashboard.py             # Dashboard summary, pie chart & low-stock alerts
│   ├── categories.py            # Category CRUD & search
│   ├── items.py                 # Item CRUD & min/max stock thresholds
│   ├── vendors.py               # Vendor CRUD & search
│   ├── production_lines.py      # Production line CRUD & search
│   ├── checkin.py               # Stock Check-In (IN) transactions
│   ├── checkout.py              # Stock Check-Out (OUT) transactions
│   ├── inventory.py             # Current inventory levels & filtering
│   ├── inventory_new.py         # Alternate/extended inventory view
│   ├── reports.py               # General & Line Issue reports + Excel/PDF export
│   ├── settings.py              # Theme, font size, DB stats, PIN & license settings
│   └── pin_protection.py        # Startup 6-digit PIN verification dialog
└── utils/
    ├── styles.py                # Centralized Light/Dark theme & ttk styles
    ├── color_config.py          # Color palette configuration
    ├── combobox_helper.py       # Enhanced combobox dropdown styling
    ├── custom_combobox.py       # Custom combobox widget
    ├── custom_dropdown.py       # Custom dropdown widget
    ├── robust_dropdown.py       # Robust searchable dropdown component
    ├── search_combo_final.py    # Searchable combobox implementation
    ├── focus_manager.py         # Global focus & text widget management
    ├── license_manager.py       # License verification & management
    └── secret_pin.py            # Secret PIN management helper
```

---

## Getting Started

### Prerequisites

- Python 3.8 or higher (with `tkinter` and `sqlite3` included)
- `pip`

### Installation & Running

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Alokkush/store_mgmt.git
   cd store_mgmt
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

4. **First-time Login**:
   - Enter the default 6-digit PIN: **`123456`**
   - You can change the PIN anytime from the **Settings** tab.
   - On first run, `store.db` is automatically created and initialized with an empty database schema.

---

## Building a Standalone Executable (Windows)

You can package the application into a standalone `.exe` using PyInstaller:

```bash
python simple_build.py
```

Or directly via PyInstaller:

```bash
pyinstaller --clean StoreManagementSystem.spec
```

The output executable (`StoreMaintenance.exe`) will be generated in the `dist/` directory.

---

## Database Schema

`database.py` initializes the following SQLite tables in `store.db`:

- `categories` — Item categories (`id`, `category_name`, `description`)
- `items` — Store items (`id`, `item_name`, `category_id`, `unit`, `description`, `min_stock`, `max_stock`, `created_at`)
- `vendors` — Suppliers (`id`, `vendor_name`, `contact_person`, `phone`, `email`, `address`)
- `production_lines` — Production lines (`id`, `line_name`, `description`)
- `transactions` — Stock movements (`id`, `transaction_date`, `item_id`, `transaction_type` [`IN`/`OUT`], `quantity`, `unit`, `party_id`, `bill_dc_no`, `batch_no`, `expiry`, `remarks`)
- `settings` — UI preferences (`theme`, `font_size`)
- `metadata` — Application & developer metadata
- `pin_settings` — Hashed 6-digit startup PIN

---

## Developer

- **Name**: Alok Kushwaha
- **Contact**: +91 86000 64212
