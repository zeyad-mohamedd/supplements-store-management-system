# 🚀 Supplements Store Management System

A desktop store management system for a supplements store, built with Python, customtkinter and SQLite. It has separate admin and employee sign-in, full CRUD for employees and products, sales with invoices that deduct stock, an audit log of every change, sales reports, low stock alerts, bcrypt-hashed passwords, and a light/dark theme switch.

Built as my Software Engineering course project (third year, Computer & Control Systems Engineering).

![Python](https://img.shields.io/badge/Python-3.x-blue) ![customtkinter](https://img.shields.io/badge/UI-customtkinter-1f6aa5) ![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)

![Demo of the app: sign in with the low stock alert, add a product, sell one and see the stock drop, a refused sale, the sales report, the audit log and the low stock list](assets/15-demo.gif)

## 📑 Table of contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Database schema](#database-schema)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Notes on the code](#notes-on-the-code)

## 📖 Overview

The application models how a small supplements store is run day to day. An **admin** manages the staff accounts. **Employees** sign in with the account the admin created for them and manage the product catalogue. Every product is linked to the employee who handled it and to the admin account behind the store, so each record can be traced.

Products are sold from the employee dashboard. A sale writes an invoice and a sale row and deducts the quantity from the stock in one transaction, so a sale that asks for more than the store has is refused and nothing is written. Every add, update, delete and sale is recorded in an audit log with the user name, the role and the time. Each product carries a minimum quantity: when its quantity reaches that minimum or goes below it, the app shows an alert at sign-in and lists the product under low stock. Both roles can open the sales report and the low stock list; the audit log is on the admin side.

Everything runs locally. Data is stored in a single SQLite file that the app creates on first launch.

## ✨ Features

### Admin

- Sign in with the admin account.
- **Add employee**: name, country, city, username, password and salary.
- **Update employee**: change an employee's username, password and salary by employee ID.
- **Delete employee** by employee ID.
- **Show employees**: full employee table.
- **Show products**: read-only view of every product in the store, with its minimum quantity.
- **Sales report**: today's and this month's sales, the invoices behind today's sales, and the best-selling products.
- **Audit log**: every add, update, delete and sale, with who did it, their role and when.
- **Low stock alert**: the products that reached their minimum quantity and need reordering.

### Employee

- Sign in with the username and password the admin set up.
- **Add product**: name, quantity, description and price. The product is saved with the signed-in employee's ID.
- **Update product** by product code: name, price and description.
- **Delete product** by product code.
- **Show database**: the full products table, plus search by product ID.
- **New sale**: sell a quantity of a product by its code. The stock is deducted, an invoice is created, and the sale is refused when the stock is not enough.
- **Sales report**: today's and this month's sales, the invoices behind today's sales, and the best-selling products.
- **Low stock alert**: the products that need reordering, with their quantity and minimum quantity.

### General

- Login is validated against the Admin and Employee tables, with the entered password checked against the stored bcrypt hash.
- Confirmation dialogs after every add, update and delete, and a low stock alert when products need reordering.
- Light and dark theme switch on every dashboard.
- Single-window UI with a left navigation panel for each role.

## 📸 Screenshots

### Sign in

![Sign in](screenshots/01_signin.png)

*01 Sign In. Role-based login validating credentials against the Admin and Employee tables.*

### Admin side

![Admin dashboard, add employee](screenshots/03_admin_dashboard_add_employee.png)

*03 Admin Dashboard, Add Employee. Admin form for creating an employee account: name, country, city, username, password and salary.*

![Add employee, form filled](screenshots/04_admin_add_employee_filled.png)

*04 Add Employee, Form Filled. The completed employee form before saving.*

![Employee added](screenshots/05_admin_employee_added.png)

*05 Employee Added. Confirmation after the new employee record is written to the database.*

![Update employee](screenshots/06b_admin_update_done.png)

*06b Update Employee. An existing employee record edited and saved, with a confirmation dialog.*

![Employee list](screenshots/07_admin_show_employees_before.png)

*07 Employee List. The full employee table read live from SQLite.*

![Products list](screenshots/09_admin_show_products.png)

*09 Products List. Every product with its ID, name, price, quantity and description.*

### Employee side

![Employee dashboard, add product](screenshots/11_employee_dashboard_add_product.png)

*11 Employee Dashboard, Add Product. Employee-side form for adding a product, automatically linked to the signed-in employee.*

![Product added](screenshots/13_employee_product_added.png)

*13 Product Added. Confirmation after the product record is inserted.*

![Update product](screenshots/14b_employee_update_done.png)

*14b Update Product. An existing product updated and saved.*

![Delete product](screenshots/15b_employee_delete_done.png)

*15b Delete Product. A product removed after the confirmation dialog.*

![Product database view](screenshots/16_employee_show_database.png)

*16 Product Database View. The full product table read directly from SQLite.*

### Sales, reports and low stock

![Low stock alert at sign-in](screenshots/20_signin_low_stock_alert.png)

*20 Low Stock Alert. The products that reached their minimum quantity, shown right after sign-in.*

![New sale](screenshots/21_employee_sale.png)

*21 New Sale. Product code and quantity, with the product name, price and stock shown before the sale is saved.*

![Sales report](screenshots/22_sales_report.png)

*22 Sales Report. Today's and this month's totals, today's invoices, and the best-selling products.*

![Audit log](screenshots/23_admin_audit_log.png)

*23 Audit Log. Every add, update, delete and sale, with the user, the role and the time.*

![Low stock list](screenshots/24_low_stock_list.png)

*24 Low Stock List. The products that need reordering, with their quantity and their minimum quantity.*

### Dark mode

![Dark mode](screenshots/18_employee_dark_mode.png)

*18 Dark Mode. The interface switched to its dark theme.*

![Dark mode, database view](screenshots/19_employee_dark_database.png)

*19 Dark Mode, Database View. The product database view in dark theme.*

## 🛠️ Tech stack

| Layer | Technology |
| --- | --- |
| Language | Python 3 |
| UI | [customtkinter](https://github.com/TomSchimansky/CustomTkinter), CTkMessagebox, tkinter `ttk.Treeview` for tables |
| Images | Pillow |
| Passwords | [bcrypt](https://pypi.org/project/bcrypt/) |
| Database | SQLite via the standard `sqlite3` module |

## 🗂️ Database schema

Six tables: `Admin`, `Employee`, `Products`, `Invoices`, `Sales` and `Audit_Log`. All relationships are one-to-many.

![Entity relationship diagram](docs/erd.png)

| Table | Columns | Keys |
| --- | --- | --- |
| `Admin` | `Admin_User_Name` TEXT, `Password_Admin` INTEGER, `password_hash` TEXT | PK `Password_Admin` |
| `Employee` | `Emp_Id`, `Name`, `Country`, `City`, `User_Name`, `Password`, `Salary`, `Password_Admin`, `password_hash` | PK `Emp_Id`, FK `Password_Admin` to `Admin` |
| `Products` | `Product_Id`, `Product_Name`, `Price`, `Quantity`, `Description`, `Emp_Id`, `Password_Admin`, `Min_Quantity` | PK `Product_Id`, FK `Emp_Id` to `Employee`, FK `Password_Admin` to `Admin` |
| `Invoices` | `Invoice_Id`, `Invoice_Date`, `Emp_Id`, `Total_Amount` | PK `Invoice_Id`, FK `Emp_Id` to `Employee` |
| `Sales` | `Sale_Id`, `Invoice_Id`, `Product_Id`, `Product_Name`, `Quantity`, `Unit_Price`, `Total_Price`, `Sale_Date`, `Emp_Id` | PK `Sale_Id`, FK `Invoice_Id` to `Invoices`, FK `Product_Id` to `Products`, FK `Emp_Id` to `Employee` |
| `Audit_Log` | `Audit_Id`, `Action`, `Table_Name`, `Record_Id`, `Details`, `User_Name`, `User_Role`, `Action_Time` | PK `Audit_Id` |

The admin row keeps `Password_Admin` as the account id that the employee and product rows point to; the password itself is checked against `password_hash`. The plain `Password` column of `Employee` is kept for the old schema and stays empty.

The SQL is in [`database/schema.sql`](database/schema.sql). The app creates the database and seeds a demo admin account on first run. On every start it also adds any table or column a newer version needs, so a database from an older version keeps its rows and is upgraded in place.

## 📁 Project structure

```
supplements-store-management-system/
|-- src/
|   `-- main.py            # Application: UI, roles, database access
|-- assets/
|   |-- icons/             # Light and dark UI icons
|   `-- logo.ico           # Application icon
|-- database/
|   |-- schema.sql         # Table definitions and admin seed
|   `-- migrate_passwords.py  # One-time migration: plain passwords to bcrypt hashes
|-- screenshots/           # App screenshots used in this README
|-- docs/
|   `-- erd.png            # Entity relationship diagram
|-- requirements.txt
|-- .gitignore
`-- README.md
```

## ⚙️ Getting started

Requirements: Python 3.9 or newer with tkinter (included in the standard Windows and macOS installers).

```bash
git clone https://github.com/zeyad-mohamedd/supplements-store-management-system.git
cd supplements-store-management-system

python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
python src/main.py
```

On first launch the app creates `database/Test_dbbb.db` and seeds the demo admin account, **username `admin`, password `123`**. Sign in as admin, add an employee, then sign out and sign in as that employee to manage products and sell them.

A database from an older version of the app is upgraded the first time it opens, and the first successful sign-in of each account replaces its plain password with a hash. To convert every account at once, run the one-time migration script:

```bash
python database/migrate_passwords.py
```

## 📝 Notes on the code

- Icon paths are resolved relative to the project folder, so the app runs from any machine. The database path is resolved the same way.
- The `sys._MEIPASS` lookup used for PyInstaller builds was corrected.
- An unused import was removed.
- Passwords are hashed with bcrypt in a `password_hash` column; the plain `Password` column of `Employee` is emptied. Sign-in compares the entered password with `bcrypt.checkpw`. Accounts that still hold a plain password are converted on their first successful sign-in, and `database/migrate_passwords.py` converts them all in one go.
- A sale, its invoice and its audit row are written in one transaction, and the stock is deducted with a guarded `UPDATE ... WHERE Quantity >= ?`, so the stock can never go below zero.
- This is still a coursework project: the connection settings, the roles and the rest of the design are unchanged.

## 👤 Author

Ziad Mohamed, Computer & Control Systems Engineering graduate (2025).

Connect with me on [LinkedIn](https://www.linkedin.com/in/ziad-mohamed-759a73240).
