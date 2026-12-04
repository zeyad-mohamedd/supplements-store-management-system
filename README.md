# Supplements Store Management System

A desktop store management system for a supplements store, built with Python, customtkinter and SQLite. It has separate admin and employee sign-in, full CRUD for employees and products, and a light/dark theme switch.

Built as my Software Engineering course project (third year, Computer & Control Systems Engineering).

![Python](https://img.shields.io/badge/Python-3.x-blue) ![customtkinter](https://img.shields.io/badge/UI-customtkinter-1f6aa5) ![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)

![Demo of the app: sign in, add an employee, add a product, dark mode](assets/15-demo.gif)

## Table of contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Database schema](#database-schema)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Notes on the code](#notes-on-the-code)

## Overview

The application models how a small supplements store is run day to day. An **admin** manages the staff accounts. **Employees** sign in with the account the admin created for them and manage the product catalogue. Every product is linked to the employee who handled it and to the admin account behind the store, so each record can be traced.

Everything runs locally. Data is stored in a single SQLite file that the app creates on first launch.

## Features

### Admin

- Sign in with the admin account.
- **Add employee**: name, country, city, username, password and salary.
- **Update employee**: change an employee's username, password and salary by employee ID.
- **Delete employee** by employee ID.
- **Show employees**: full employee table.
- **Show products**: read-only view of every product in the store.

### Employee

- Sign in with the username and password the admin set up.
- **Add product**: name, quantity, description and price. The product is saved with the signed-in employee's ID.
- **Update product** by product code: name, price and description.
- **Delete product** by product code.
- **Show database**: the full products table, plus search by product ID.

### General

- Login is validated against the Admin and Employee tables.
- Confirmation dialogs after every add, update and delete.
- Light and dark theme switch on every dashboard.
- Single-window UI with a left navigation panel for each role.

## Screenshots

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

### Dark mode

![Dark mode](screenshots/18_employee_dark_mode.png)

*18 Dark Mode. The interface switched to its dark theme.*

![Dark mode, database view](screenshots/19_employee_dark_database.png)

*19 Dark Mode, Database View. The product database view in dark theme.*

## Tech stack

| Layer | Technology |
| --- | --- |
| Language | Python 3 |
| UI | [customtkinter](https://github.com/TomSchimansky/CustomTkinter), CTkMessagebox, tkinter `ttk.Treeview` for tables |
| Images | Pillow |
| Database | SQLite via the standard `sqlite3` module |

## Database schema

Three tables: `Admin`, `Employee` and `Products`. All relationships are one-to-many.

![Entity relationship diagram](docs/erd.png)

| Table | Columns | Keys |
| --- | --- | --- |
| `Admin` | `Admin_User_Name` TEXT, `Password_Admin` INTEGER | PK `Password_Admin` |
| `Employee` | `Emp_Id`, `Name`, `Country`, `City`, `User_Name`, `Password`, `Salary`, `Password_Admin` | PK `Emp_Id`, FK `Password_Admin` to `Admin` |
| `Products` | `Product_Id`, `Product_Name`, `Price`, `Quantity`, `Description`, `Emp_Id`, `Password_Admin` | PK `Product_Id`, FK `Emp_Id` to `Employee`, FK `Password_Admin` to `Admin` |

The SQL is in [`database/schema.sql`](database/schema.sql). The app creates the database and seeds a demo admin account on first run.

## Project structure

```
supplements-store-management-system/
├── src/
│   └── main.py            # Application: UI, roles, database access
├── assets/
│   ├── icons/             # Light and dark UI icons
│   └── logo.ico           # Application icon
├── database/
│   └── schema.sql         # Table definitions and admin seed
├── screenshots/           # App screenshots used in this README
├── docs/
│   └── erd.png            # Entity relationship diagram
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting started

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

On first launch the app creates `database/Test_dbbb.db` and seeds the demo admin account, **username `admin`, password `123`**. Sign in as admin, add an employee, then sign out and sign in as that employee to manage products.

## Notes on the code

- Icon paths are resolved relative to the project folder, so the app runs from any machine. The database path is resolved the same way.
- The `sys._MEIPASS` lookup used for PyInstaller builds was corrected.
- An unused import was removed.
- Passwords are stored as plain text. This is a coursework project, not production software. Hashing passwords would be the first thing to add.

## Author

Ziad Mohamed, Computer & Control Systems Engineering graduate (2025).

Connect with me on [LinkedIn](https://www.linkedin.com/in/ziad-mohamed-759a73240).
