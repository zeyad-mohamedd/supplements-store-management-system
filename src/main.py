import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
import os
import sys
import numpy
import random 
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import sqlite3
import bcrypt
from datetime import datetime


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


"""""""""""""""""""""""""""""""""""""""""""""""""""""""      Create Database       """""""""""""""""""""""""""""""""""""""""""""""""""""""""


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    create_table_products = '''
        CREATE TABLE IF NOT EXISTS products (
            Product_Id          INTEGER PRIMARY KEY,
            Product_Name        varchar(20),
            Price               Real,
            Quantity            INTEGER,
            Description         varchar(100),
            Emp_Id              INTEGER,
            Password_Admin      INTEGER ,
            Min_Quantity        INTEGER DEFAULT 0,
            FOREIGN KEY(Password_Admin) REFERENCES Admin(Password_Admin),
            FOREIGN KEY(Emp_Id) REFERENCES Employee(Emp_Id)
        );
    '''
    create_table_Admin = '''
        CREATE TABLE IF NOT EXISTS Admin (
            Admin_User_Name     TEXT,
            Password_Admin      INTEGER PRIMARY KEY,
            password_hash       TEXT
        );
    '''
    create_table_Employee = '''
        CREATE TABLE IF NOT EXISTS Employee (
            Emp_Id              INTEGER PRIMARY KEY,
            Name                varchar(100),
            Country             varchar(100),
            City                varchar(100),
            User_Name           varchar(100),
            Password            varchar(100),
            Salary              REAL,
            Password_Admin      INTEGER,
            password_hash       TEXT,
            FOREIGN KEY(Password_Admin) REFERENCES Admin(Password_Admin)
        );
    '''

    create_table_invoices = '''
        CREATE TABLE IF NOT EXISTS Invoices (
            Invoice_Id          INTEGER PRIMARY KEY AUTOINCREMENT,
            Invoice_Date        TEXT,
            Emp_Id              INTEGER,
            Total_Amount        REAL,
            FOREIGN KEY(Emp_Id) REFERENCES Employee(Emp_Id)
        );
    '''
    create_table_sales = '''
        CREATE TABLE IF NOT EXISTS Sales (
            Sale_Id             INTEGER PRIMARY KEY AUTOINCREMENT,
            Invoice_Id          INTEGER,
            Product_Id          INTEGER,
            Product_Name        varchar(20),
            Quantity            INTEGER,
            Unit_Price          REAL,
            Total_Price         REAL,
            Sale_Date           TEXT,
            Emp_Id              INTEGER,
            FOREIGN KEY(Invoice_Id) REFERENCES Invoices(Invoice_Id),
            FOREIGN KEY(Product_Id) REFERENCES products(Product_Id),
            FOREIGN KEY(Emp_Id) REFERENCES Employee(Emp_Id)
        );
    '''
    create_table_audit_log = '''
        CREATE TABLE IF NOT EXISTS Audit_Log (
            Audit_Id            INTEGER PRIMARY KEY AUTOINCREMENT,
            Action              TEXT,
            Table_Name          TEXT,
            Record_Id           INTEGER,
            Details             TEXT,
            User_Name           TEXT,
            User_Role           TEXT,
            Action_Time         TEXT
        );
    '''

    cursor.execute(create_table_products)
    cursor.execute(create_table_Admin)
    cursor.execute(create_table_Employee)
    cursor.execute(create_table_invoices)
    cursor.execute(create_table_sales)
    cursor.execute(create_table_audit_log)

    upgrade_database(cursor)

    cursor.execute("SELECT COUNT(*) FROM Admin WHERE Admin_User_Name = ?", ('admin',))
    result = cursor.fetchone()[0]
    if result == 0:
        cursor.execute('INSERT INTO Admin (Admin_User_Name, Password_Admin, password_hash) VALUES (?, ?, ?)',
                       ('admin', 123, hash_password('123')))

    conn.commit()
    conn.close()


def upgrade_database(cursor):
    """Add the columns the new features need to a database created by an older version.
    Runs on every start and only touches what is missing, so an existing database keeps its data."""
    cursor.execute("PRAGMA table_info(products)")
    product_columns = [row[1] for row in cursor.fetchall()]
    if "Min_Quantity" not in product_columns:
        cursor.execute("ALTER TABLE products ADD COLUMN Min_Quantity INTEGER DEFAULT 0")

    for table in ("Admin", "Employee"):
        cursor.execute(f"PRAGMA table_info({table})")
        table_columns = [row[1] for row in cursor.fetchall()]
        if "password_hash" not in table_columns:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN password_hash TEXT")


""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""



def hash_password(password):
    """bcrypt hash of a password. Only the hash is stored, never the password itself."""
    return bcrypt.hashpw(str(password).encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(entered_password, stored_hash):
    if not stored_hash:
        return False
    try:
        return bcrypt.checkpw(str(entered_password).encode("utf-8"), stored_hash.encode("utf-8"))
    except ValueError:
        return False


def now_stamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def read_number_field(text, field_name):
    """Read a number out of an entry box.

    The ID boxes are plain text so they can be cleared and retyped, which an
    IntVar cannot do (it throws a TclError traceback on an empty value).
    Returns (number, None) when the text is a number, or (None, message).
    """
    value = str(text).strip()
    if value == "":
        return None, f"please enter the {field_name}"
    try:
        return int(value), None
    except ValueError:
        return None, f"the {field_name} must be a number"


def log_action(cursor, action, table_name, record_id, details, user_name, user_role):
    """Write one audit log row. Call it inside the same transaction as the change it records."""
    cursor.execute(
        "INSERT INTO Audit_Log (Action, Table_Name, Record_Id, Details, User_Name, User_Role, Action_Time) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (action, table_name, record_id, details, user_name, user_role, now_stamp()))


def sell_product(conn, product_id, quantity, emp_id, user_name, user_role):
    """Sell a quantity of one product: deduct the stock, write the invoice and the sale row, log it.

    All of it runs in one transaction, and the sale is refused when the stock is not enough,
    so the stock is never deducted for a sale that does not happen.
    Returns (saved, message, invoice_id, total).
    """
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT Product_Name, Price, Quantity FROM products WHERE Product_Id = ?", (product_id,))
        row = cursor.fetchone()
        if row is None:
            conn.rollback()
            return False, "the product code doesn't exist", None, 0

        product_name, price, stock = row[0], row[1], row[2]
        if quantity <= 0:
            conn.rollback()
            return False, "quantity must be greater than zero", None, 0
        if stock < quantity:
            conn.rollback()
            return False, f"not enough stock: only {stock} left in the store", None, 0

        cursor.execute("UPDATE products SET Quantity = Quantity - ? WHERE Product_Id = ? AND Quantity >= ?",
                       (quantity, product_id, quantity))
        if cursor.rowcount != 1:
            conn.rollback()
            return False, f"not enough stock: only {stock} left in the store", None, 0

        total = round(float(price) * quantity, 2)
        stamp = now_stamp()
        cursor.execute("INSERT INTO Invoices (Invoice_Date, Emp_Id, Total_Amount) VALUES (?, ?, ?)",
                       (stamp, emp_id, total))
        invoice_id = cursor.lastrowid
        cursor.execute("INSERT INTO Sales (Invoice_Id, Product_Id, Product_Name, Quantity, Unit_Price, Total_Price, Sale_Date, Emp_Id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       (invoice_id, product_id, product_name, quantity, price, total, stamp, emp_id))
        sale_id = cursor.lastrowid
        log_action(cursor, "SELL", "Sales", sale_id,
                   f"Invoice #{invoice_id}: {quantity} x {product_name} = {total}", user_name, user_role)
        conn.commit()
        return True, f"Invoice #{invoice_id} saved: {quantity} x {product_name} = {total}", invoice_id, total
    except Exception as error:
        conn.rollback()
        return False, f"the sale could not be saved ({error})", None, 0


def get_low_stock_products(conn):
    """Products whose quantity reached their minimum quantity or went below it."""
    cursor = conn.cursor()
    cursor.execute("SELECT Product_Id, Product_Name, Quantity, COALESCE(Min_Quantity, 0) FROM products "
                   "WHERE Quantity <= COALESCE(Min_Quantity, 0) ORDER BY Quantity ASC")
    return cursor.fetchall()


def get_sales_total(conn, period):
    """Number of sales and money taken, for "today" or for the current month."""
    cursor = conn.cursor()
    if period == "today":
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(Total_Price), 0) FROM Sales "
                       "WHERE date(Sale_Date) = date('now', 'localtime')")
    else:
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(Total_Price), 0) FROM Sales "
                       "WHERE strftime('%Y-%m', Sale_Date) = strftime('%Y-%m', 'now', 'localtime')")
    count, total = cursor.fetchone()
    return count, total


def get_today_sales(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT Invoice_Id, Product_Name, Quantity, Unit_Price, Total_Price FROM Sales "
                   "WHERE date(Sale_Date) = date('now', 'localtime') ORDER BY Sale_Id DESC")
    return cursor.fetchall()


def get_best_selling_products(conn, limit = 10):
    cursor = conn.cursor()
    cursor.execute("SELECT Product_Name, SUM(Quantity), SUM(Total_Price) FROM Sales "
                   "GROUP BY Product_Id, Product_Name ORDER BY SUM(Quantity) DESC, SUM(Total_Price) DESC LIMIT ?",
                   (limit,))
    return cursor.fetchall()


def get_audit_log(conn, limit = 200):
    cursor = conn.cursor()
    cursor.execute("SELECT Audit_Id, Action, Table_Name, Record_Id, Details, User_Name, User_Role, Action_Time "
                   "FROM Audit_Log ORDER BY Audit_Id DESC LIMIT ?", (limit,))
    return cursor.fetchall()


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "database", "Test_dbbb.db")


# # # # # # #
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = BASE_DIR

    return os.path.join(base_path, relative_path)
# # # # # # #



dashboard_img   = ctk.CTkImage(light_image = Image.open(resource_path(os.path.join("assets", "icons", "dashboard_light.png"))), 
                               dark_image  = Image.open(resource_path(os.path.join("assets", "icons", "dashboard_dark.png"))),
                               size=(20, 20))
add_image       = ctk.CTkImage(light_image = Image.open(resource_path(os.path.join("assets", "icons", "add_light.png"))),
                               dark_image  = Image.open(resource_path(os.path.join("assets", "icons", "add_dark.png"))), 
                               size=(20, 20))
update_image    = ctk.CTkImage(light_image = Image.open(resource_path(os.path.join("assets", "icons", "update_light.png"))),
                               dark_image  = Image.open(resource_path(os.path.join("assets", "icons", "update_dark.png"))), 
                               size=(20, 20))
delete_image    = ctk.CTkImage(light_image = Image.open(resource_path(os.path.join("assets", "icons", "delete_light.png"))),
                               dark_image  = Image.open(resource_path(os.path.join("assets", "icons", "delete_dark.png"))), 
                               size=(20, 20))
database_image  = ctk.CTkImage(light_image = Image.open(resource_path(os.path.join("assets", "icons", "database_light.png"))),
                               dark_image  = Image.open(resource_path(os.path.join("assets", "icons", "database_dark.png"))), 
                               size=(20, 20))


Defult_Height: int = 550
Defult_Width : int = 950


""" Roles """

class admin_role(object):
    def __new__(cls):
        if not hasattr(cls, 'instance'):
            cls.instance = super(admin_role, cls).__new__(cls)
        return cls.instance
    

class employee_role:
    pass




class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Supplemnt Store Managment System")
        self.geometry(f"{Defult_Width}x{Defult_Height}")

        self.current_user = ""
        self.current_role = ""


        """ signin Frames """
        self.signin_form                = ctk.CTkFrame(self, fg_color = "transparent")
        self.signin_form.place(relx = 0.5, rely = 0.5, anchor = "center")


        """ admin Frame """
        self.admin_dashboard_frame          = ctk.CTkFrame(self, fg_color = "transparent")

        self.admin_left_frame               = ctk.CTkFrame(self.admin_dashboard_frame)

        self.admin_add_employee_frame       = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_update_emp_frame         = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_delete_emp_frame         = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_employee_database_frame  = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_product_database_frame   = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_report_frame             = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_audit_frame              = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")
        self.admin_low_stock_frame          = ctk.CTkFrame(self.admin_dashboard_frame, fg_color = "transparent")

        
        """ employee Frame """
        self.employee_dashboard_frame   = ctk.CTkFrame(self, fg_color = "transparent")

        self.employee_left_frame        = ctk.CTkFrame(self.employee_dashboard_frame)

        self.employee_add_frame         = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_update_frame      = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_delete_frame      = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_database_frame    = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_sale_frame        = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_report_frame      = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_low_stock_frame   = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")




        #### signin form widgets ####
        self.signin_welcome     = ctk.CTkLabel(self.signin_form, 
                                            text = "Welcome back ...", 
                                            font = ("Arial", 24, "bold"))
        self.signin_welcome.pack(pady = (0, 10))
        self.signin_user_name   = ctk.CTkEntry(self.signin_form, 
                                            font = ("Arial", 20), 
                                            width = 350, height = 35, 
                                            placeholder_text = "Enter your user name")
        self.signin_user_name.pack(pady = 10)
        self.signin_password    = ctk.CTkEntry(self.signin_form, 
                                            font = ("Arial", 20), 
                                            width = 350, height = 35, 
                                            placeholder_text = "Enter your password", 
                                            show = "*")
        self.signin_password.pack(pady = 10)
        self.sign_in_button     = ctk.CTkButton(self.signin_form, 
                                            text = "Sign In", 
                                            font = ("Arial", 20, "bold"), 
                                            width = 350, height = 35,
                                            corner_radius = 20,
                                            command = self.on_sign_in)
        self.sign_in_button.pack(pady = (20, 10))



        #### Admin dashboard frame widgets ####
        """ Admin (Left Frame) """
        self.left_main_label        = ctk.CTkLabel(self.admin_left_frame, 
                                            text     = "   Admin Dashboard",
                                            font     = ctk.CTkFont(size = 15),
                                            image    = dashboard_img,
                                            compound = "left")
        self.left_main_label.grid(row = 0, column = 0, padx = 20, pady = 20)
        self.add_emp_button         = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10, 
                                            text = " Add employee",
                                            image = add_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_add_employee_frame)
        self.add_emp_button.grid(row = 1, column = 0, sticky = ctk.EW)
        self.update_emp_button      = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10, 
                                            text = " Update employee",
                                            image = update_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_update_employee_frame)
        self.update_emp_button.grid(row = 2, column = 0, sticky = ctk.EW)

        
        self.delete_emp_button      = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10, 
                                            text = " Delete employee",
                                            image = delete_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_delete_employee_frame)
        self.delete_emp_button.grid(row = 3, column = 0, sticky = ctk.EW)
        self.show_emp_database      = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10,
                                            text = " Show Employees",
                                            image = database_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_employee_database_frame)
        self.show_emp_database.grid(row = 4, column = 0, sticky = ctk.EW)
        self.show_product_database  = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10,
                                            text = " Show Products",
                                            image = database_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_product_database_frame)
        self.show_product_database.grid(row = 5, column = 0, sticky = ctk.EW)
        self.show_report_button     = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10,
                                            text = " Sales Report",
                                            image = database_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_admin_report_frame)
        self.show_report_button.grid(row = 6, column = 0, sticky = ctk.EW)
        self.show_audit_button      = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10,
                                            text = " Audit Log",
                                            image = update_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_admin_audit_frame)
        self.show_audit_button.grid(row = 7, column = 0, sticky = ctk.EW)
        self.show_low_stock_button  = ctk.CTkButton(self.admin_left_frame,
                                            height = 45,  
                                            border_spacing = 10,
                                            text = " Low Stock Alert",
                                            image = delete_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_admin_low_stock_frame)
        self.show_low_stock_button.grid(row = 8, column = 0, sticky = ctk.EW)
        self.back_button            = ctk.CTkButton(self.admin_left_frame, 
                                            height = 30,
                                            text = "Back",
                                            font = ctk.CTkFont(size = 15, weight = "bold"),
                                            command = self.back_to_signin_admin)
        # self.back_button.grid(row = 7, column = 0)
        self.switch_appearance      = ctk.CTkSwitch(self.admin_left_frame, 
                                            text = "Dark Mode", 
                                            onvalue = 1,
                                            offvalue = 0,
                                            command = self.change_appearance_mode_event)
        self.switch_appearance.grid(row = 10, column = 0, padx = 20, pady = 20, sticky = "s")


        """ Admin add employee frame """
        self.space                      = ctk.CTkLabel(self.admin_add_employee_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2, pady = 20)
        
        self.employee_name_label        = ctk.CTkLabel(self.admin_add_employee_frame, text = "Employee name   ")
        self.employee_name_label.grid(row = 1, column = 0, padx = (0, 100))    
        self.employee_name_entry        = ctk.CTkEntry(self.admin_add_employee_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter full name")
        self.employee_name_entry.grid(row = 2, column = 0, padx = (55, 30), pady = (0, 30))
        self.employee_usename_label     = ctk.CTkLabel(self.admin_add_employee_frame, text = "User name       ")
        self.employee_usename_label.grid(row = 3, column = 0, padx = (0, 115))
        self.employee_username_entry    = ctk.CTkEntry(self.admin_add_employee_frame,
                                                width = 230, 
                                                placeholder_text = "Enter user name")
        self.employee_username_entry.grid(row = 4, column = 0, padx = (55, 30), pady = (0, 30))
        self.employee_password_label    = ctk.CTkLabel(self.admin_add_employee_frame, text = "User password   ")
        self.employee_password_label.grid(row = 3, column = 1, padx = (0, 115))
        self.employee_password_entry    = ctk.CTkEntry(self.admin_add_employee_frame,
                                                width = 230, 
                                                placeholder_text = "Enter user password")
        self.employee_password_entry.grid(row = 4, column = 1, padx = (45, 30), pady = (0, 30))
        self.employee_country_label     = ctk.CTkLabel(self.admin_add_employee_frame, text = "Employee country")
        self.employee_country_label.grid(row = 5, column = 0, padx = (0, 100))
        self.employee_country_entry     = ctk.CTkEntry(self.admin_add_employee_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter employee country")
        self.employee_country_entry.grid(row = 6, column = 0, padx = (55, 30), pady = (0, 30))
        self.employee_city_label        = ctk.CTkLabel(self.admin_add_employee_frame, text = "Employee city   ")
        self.employee_city_label.grid(row = 5, column = 1, padx = (0, 115))
        self.employee_city_entry        = ctk.CTkEntry(self.admin_add_employee_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter employee city")
        self.employee_city_entry.grid(row = 6, column = 1, padx = (45, 30), pady = (0, 30))
        self.employee_salary_label      = ctk.CTkLabel(self.admin_add_employee_frame, text = "Employee salary ")
        self.employee_salary_label.grid(row = 7, column = 0, padx = (0, 100))
        self.employee_salary_entry      = ctk.CTkEntry(self.admin_add_employee_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter employee salary")
        self.employee_salary_entry.grid(row = 8, column = 0, padx = (55, 30), pady = (0, 30))
        self.add_employee_button        = ctk.CTkButton(self.admin_add_employee_frame, 
                                                height = 30,
                                                text = "Add Employee",
                                                font = ctk.CTkFont(size = 15),
                                                command = self.admin_add_employee)
        self.add_employee_button.grid(row = 9, columnspan = 2, padx = 20, pady = 20, sticky = "s")

        
        #### Update employee Frame ####
        self.space                  = ctk.CTkLabel(self.admin_update_emp_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2, pady = 30)
        self.employee_id_label      = ctk.CTkLabel(self.admin_update_emp_frame, text = "Employee ID")
        self.employee_id_label.grid(row = 1, column = 0, padx = (0, 100))
        self.emp_id = ctk.StringVar()
        self.employee_id_entry      = ctk.CTkEntry(self.admin_update_emp_frame, 
                                                width = 230, 
                                                textvariable = self.emp_id)
        self.employee_id_entry.grid(row = 2, column = 0, padx = (40, 0), pady = (0, 30))
        self.user_name_label        = ctk.CTkLabel(self.admin_update_emp_frame, text = "User name")
        self.user_name_label.grid(row = 3, column = 0, padx = (0, 115))
        self.emp_user = ctk.StringVar()
        self.user_name_entry        = ctk.CTkEntry(self.admin_update_emp_frame, 
                                                width = 230, 
                                                textvariable = self.emp_user)
        self.user_name_entry.grid(row = 4, column = 0, padx = (40, 0), pady = (0, 30))
        self.password_label         = ctk.CTkLabel(self.admin_update_emp_frame, text = "Password")
        self.password_label.grid(row = 3, column = 1, padx = (0, 130))
        self.emp_pass = ctk.StringVar()
        self.password_entry         = ctk.CTkEntry(self.admin_update_emp_frame, 
                                                width = 230, 
                                                textvariable = self.emp_pass)
        self.password_entry.grid(row = 4, column = 1, padx = (30, 0), pady = (0, 30))
        self.emp_salary_label       = ctk.CTkLabel(self.admin_update_emp_frame, text = "Employee Salary")
        self.emp_salary_label.grid(row = 5, column = 0, padx = (0, 85))
        self.emp_sal = ctk.StringVar()
        self.emp_salary_entry       = ctk.CTkEntry(self.admin_update_emp_frame, 
                                                width = 230,
                                                textvariable = self.emp_sal)
        self.emp_salary_entry.grid(row = 6, column = 0, padx = (40, 0), pady = (0, 60))
        self.update_button          = ctk.CTkButton(self.admin_update_emp_frame, 
                                                text = "Update product", 
                                                command = self.admin_update_employee)
        self.update_button.grid(row = 7, column = 0, columnspan = 2, padx = (40, 0), pady = (15, 30))


        #### Delete employee Frame ####
        self.space                  = ctk.CTkLabel(self.admin_delete_emp_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2, pady = 50)
        self.emp_id_del = ctk.StringVar()
        self.employee_id_entry      = ctk.CTkEntry(self.admin_delete_emp_frame, 
                                                width = 230, 
                                                textvariable = self.emp_id_del,
                                                placeholder_text = "Enter Employee ID to delete")
        self.employee_id_entry.grid(row = 2, column = 0, columnspan = 2, padx = (20, 0), pady = (0, 20))
        self.delete_button          = ctk.CTkButton(self.admin_delete_emp_frame, text = "Delete Employee", 
                                                width = 230,  
                                                command = self.admin_delete_employee)
        self.delete_button.grid(row = 3, column = 0, columnspan = 2, padx = (20, 0))


        #### show employee database Frame ####
        self.admin_emp_tree     = ttk.Treeview(self.admin_employee_database_frame, columns = (1, 2, 3, 4, 5, 6, 7), show = "headings")
        self.admin_emp_tree.heading("#1", text = "ID")
        self.admin_emp_tree.heading("#2", text = "Name")
        self.admin_emp_tree.heading("#3", text = "City")
        self.admin_emp_tree.heading("#4", text = "Country")
        self.admin_emp_tree.heading("#5", text = "User name")
        self.admin_emp_tree.heading("#6", text = "Password hash")
        self.admin_emp_tree.heading("#7", text = "Salary")
        self.admin_emp_tree.column("#1", width = 60)
        self.admin_emp_tree.column("#2", width = 160)
        self.admin_emp_tree.column("#3", width = 100)
        self.admin_emp_tree.column("#4", width = 100)
        self.admin_emp_tree.column("#5", width = 120)
        self.admin_emp_tree.column("#6", width = 110)
        self.admin_emp_tree.column("#7", width = 90)
        self.admin_emp_tree.pack(fill = "both", expand = True)

        #### show product database Frame ####
        self.admin_product_tree = ttk.Treeview(self.admin_product_database_frame, columns = (1, 2, 3, 4, 5, 6), show = "headings")
        self.admin_product_tree.heading("#1", text = "ID")
        self.admin_product_tree.heading("#2", text = "Name")
        self.admin_product_tree.heading("#3", text = "Quantity")
        self.admin_product_tree.heading("#4", text = "Price")
        self.admin_product_tree.heading("#5", text = "Description")
        self.admin_product_tree.heading("#6", text = "Min qty")
        self.admin_product_tree.column("#1", width = 60)
        self.admin_product_tree.column("#2", width = 170)
        self.admin_product_tree.column("#3", width = 90)
        self.admin_product_tree.column("#4", width = 90)
        self.admin_product_tree.column("#5", width = 230)
        self.admin_product_tree.column("#6", width = 90)
        self.admin_product_tree.pack(fill = "both", expand = True)

        #### sales report frame (admin) ####
        self.admin_today_label      = ctk.CTkLabel(self.admin_report_frame, text = "Today", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.admin_today_label.grid(row = 0, column = 0, padx = 20, pady = (15, 5), sticky = "w")
        self.admin_month_label      = ctk.CTkLabel(self.admin_report_frame, text = "This month", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.admin_month_label.grid(row = 0, column = 1, padx = 20, pady = (15, 5), sticky = "w")
        self.admin_today_sales_tree = ttk.Treeview(self.admin_report_frame, columns = (1, 2, 3, 4, 5), show = "headings", height = 6)
        self.admin_today_sales_tree.heading("#1", text = "Invoice")
        self.admin_today_sales_tree.heading("#2", text = "Product")
        self.admin_today_sales_tree.heading("#3", text = "Quantity")
        self.admin_today_sales_tree.heading("#4", text = "Unit price")
        self.admin_today_sales_tree.heading("#5", text = "Total")
        self.admin_today_sales_tree.column("#1", width = 80)
        self.admin_today_sales_tree.column("#2", width = 240)
        self.admin_today_sales_tree.column("#3", width = 110)
        self.admin_today_sales_tree.column("#4", width = 130)
        self.admin_today_sales_tree.column("#5", width = 130)
        self.admin_today_sales_tree.grid(row = 1, column = 0, columnspan = 2, padx = 20, sticky = "nsew")
        self.admin_best_label       = ctk.CTkLabel(self.admin_report_frame, text = "Best selling products", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.admin_best_label.grid(row = 2, column = 0, columnspan = 2, padx = 20, pady = (15, 5), sticky = "w")
        self.admin_best_tree        = ttk.Treeview(self.admin_report_frame, columns = (1, 2, 3), show = "headings", height = 5)
        self.admin_best_tree.heading("#1", text = "Product")
        self.admin_best_tree.heading("#2", text = "Quantity sold")
        self.admin_best_tree.heading("#3", text = "Revenue")
        self.admin_best_tree.column("#1", width = 300)
        self.admin_best_tree.column("#2", width = 180)
        self.admin_best_tree.column("#3", width = 180)
        self.admin_best_tree.grid(row = 3, column = 0, columnspan = 2, padx = 20, pady = (0, 15), sticky = "nsew")

        #### audit log frame (admin) ####
        self.admin_audit_tree = ttk.Treeview(self.admin_audit_frame, columns = (1, 2, 3, 4, 5, 6, 7, 8), show = "headings")
        self.admin_audit_tree.heading("#1", text = "ID")
        self.admin_audit_tree.heading("#2", text = "Action")
        self.admin_audit_tree.heading("#3", text = "Table")
        self.admin_audit_tree.heading("#4", text = "Record")
        self.admin_audit_tree.heading("#5", text = "Details")
        self.admin_audit_tree.heading("#6", text = "User")
        self.admin_audit_tree.heading("#7", text = "Role")
        self.admin_audit_tree.heading("#8", text = "Time")
        self.admin_audit_tree.column("#1", width = 45)
        self.admin_audit_tree.column("#2", width = 75)
        self.admin_audit_tree.column("#3", width = 85)
        self.admin_audit_tree.column("#4", width = 55)
        self.admin_audit_tree.column("#5", width = 200)
        self.admin_audit_tree.column("#6", width = 85)
        self.admin_audit_tree.column("#7", width = 70)
        self.admin_audit_tree.column("#8", width = 125)
        self.admin_audit_tree.pack(fill = "both", expand = True)

        #### low stock frame (admin) ####
        self.admin_low_stock_label  = ctk.CTkLabel(self.admin_low_stock_frame, text = "Products that need reordering", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.admin_low_stock_label.grid(row = 0, column = 0, columnspan = 2, padx = 20, pady = 15, sticky = "w")
        self.admin_low_stock_tree   = ttk.Treeview(self.admin_low_stock_frame, columns = (1, 2, 3, 4), show = "headings", height = 13)
        self.admin_low_stock_tree.heading("#1", text = "ID")
        self.admin_low_stock_tree.heading("#2", text = "Product")
        self.admin_low_stock_tree.heading("#3", text = "Quantity")
        self.admin_low_stock_tree.heading("#4", text = "Minimum quantity")
        self.admin_low_stock_tree.column("#1", width = 60)
        self.admin_low_stock_tree.column("#2", width = 300)
        self.admin_low_stock_tree.column("#3", width = 120)
        self.admin_low_stock_tree.column("#4", width = 180)
        self.admin_low_stock_tree.grid(row = 1, column = 0, columnspan = 2, padx = 20, sticky = "nsew")
        self.admin_low_stock_refresh = ctk.CTkButton(self.admin_low_stock_frame, text = "Refresh", width = 120, command = self.refresh_low_stock_trees)
        self.admin_low_stock_refresh.grid(row = 2, column = 0, columnspan = 2, pady = 15)






        #### Employee dashboard frame widgets ####
        """ Employee Dashboard (Left Frame) """
        self.left_main_label    = ctk.CTkLabel(self.employee_left_frame, 
                                            text     = "   Employee Dashboard",
                                            font     = ctk.CTkFont(size = 15),
                                            image    = dashboard_img,
                                            compound = "left")
        self.left_main_label.grid(row = 0, column = 0, padx = 20, pady = 20)
        self.add_button         = ctk.CTkButton(self.employee_left_frame,
                                            height = 45,  
                                            border_spacing = 10, 
                                            text = " Add Product",
                                            image = add_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_add_product_frame)
        self.add_button.grid(row = 1, column = 0, sticky = ctk.EW)
        self.update_button      = ctk.CTkButton(self.employee_left_frame,
                                            height = 45, 
                                            border_spacing = 10, 
                                            text = " Update Product",
                                            image = update_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_update_product_frame)
        self.update_button.grid(row = 2, column = 0, sticky = ctk.EW)
        self.delete_button      = ctk.CTkButton(self.employee_left_frame, 
                                            height = 45, 
                                            border_spacing = 10, 
                                            text = " Delete Product",
                                            image = delete_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_delete_product_frame)
        self.delete_button.grid(row = 3, column = 0, sticky = ctk.EW)
        self.show_data_button   = ctk.CTkButton(self.employee_left_frame, 
                                            height = 45, 
                                            border_spacing = 10, 
                                            text = " Show Database",
                                            image = database_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_database_frame)
        self.show_data_button.grid(row = 4, column = 0, sticky = ctk.EW)
        self.sell_product_button = ctk.CTkButton(self.employee_left_frame,
                                            height = 45, 
                                            border_spacing = 10, 
                                            text = " New Sale",
                                            image = add_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_sale_frame)
        self.sell_product_button.grid(row = 5, column = 0, sticky = ctk.EW)
        self.report_button      = ctk.CTkButton(self.employee_left_frame, 
                                            height = 45, 
                                            border_spacing = 10, 
                                            text = " Sales Report",
                                            image = database_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_report_frame)
        self.report_button.grid(row = 6, column = 0, sticky = ctk.EW)
        self.low_stock_button   = ctk.CTkButton(self.employee_left_frame, 
                                            height = 45, 
                                            border_spacing = 10, 
                                            text = " Low Stock Alert",
                                            image = update_image,
                                            fg_color = "transparent", 
                                            text_color = ("black", "mint cream"), 
                                            hover_color = ("SteelBlue"),
                                            anchor = "w", 
                                            command = self.show_low_stock_frame)
        self.low_stock_button.grid(row = 7, column = 0, sticky = ctk.EW)
        self.back_button        = ctk.CTkButton(self.employee_left_frame, 
                                            height = 30,
                                            text = "Back",
                                            font = ctk.CTkFont(size = 15, weight = "bold"),
                                            command = self.back_to_signin_employee)
        # self.back_button.grid(row = 6, column = 0)
        self.switch_appearance      = ctk.CTkSwitch(self.employee_left_frame, 
                                            text = "Dark Mode", 
                                            onvalue = 1,
                                            offvalue = 0,
                                            command = self.change_appearance_mode_event)
        self.switch_appearance.grid(row = 9, column = 0, padx = 20, pady = 20, sticky = "s")


        #### Add Product Frame ####
        self.space              = ctk.CTkLabel(self.employee_add_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2)
        self.product_name_label = ctk.CTkLabel(self.employee_add_frame, text = "Product name")
        self.product_name_label.grid(row = 1, column = 0, padx = (0, 98))
        self.prod_name_add = ctk.StringVar()
        self.product_name_entry = ctk.CTkEntry(self.employee_add_frame, 
                                                width = 230, 
                                                textvariable = self.prod_name_add)
        self.product_name_entry.grid(row = 2, column = 0, padx = (40, 0), pady = (0, 30))
        self.product_ctr_label  = ctk.CTkLabel(self.employee_add_frame, text = "Product Quantity")
        self.product_ctr_label.grid(row = 3, column = 0, padx = (0, 80))
        self.product_ctr_entry  = ctk.CTkEntry(self.employee_add_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter product quantity")
        self.product_ctr_entry.grid(row = 4, column = 0, padx = (40, 0), pady = (0, 30))
        self.product_desc_label = ctk.CTkLabel(self.employee_add_frame, text = "Product description")
        self.product_desc_label.grid(row = 5, column = 0, padx = (0, 70))
        self.prod_desc_add = ctk.StringVar()
        self.product_desc_text  = ctk.CTkEntry(self.employee_add_frame, 
                                                width = 230,
                                                textvariable = self.prod_desc_add)
        self.product_desc_text.grid(row = 6, column = 0, padx = (40, 0), pady = (0, 30))
        self.price_label        = ctk.CTkLabel(self.employee_add_frame, text = "Product price")
        self.price_label.grid(row = 5, column = 1, padx = (0, 110))
        self.prod_price_add = ctk.StringVar()
        self.price_entry        = ctk.CTkEntry(self.employee_add_frame, 
                                                width = 230, 
                                                textvariable = self.prod_price_add)
        self.price_entry.grid(row = 6, column = 1, padx = (30, 0), pady = (0, 30))

        self.prod_min_label     = ctk.CTkLabel(self.employee_add_frame, text = "Minimum quantity")
        self.prod_min_label.grid(row = 7, column = 0, padx = (0, 90))
        self.prod_min_add = ctk.StringVar(value = "5")
        self.prod_min_entry     = ctk.CTkEntry(self.employee_add_frame, 
                                                width = 230, 
                                                textvariable = self.prod_min_add)
        self.prod_min_entry.grid(row = 8, column = 0, padx = (40, 0), pady = (0, 30))

        self.add_button         = ctk.CTkButton(self.employee_add_frame, 
                                                text = "Add product", 
                                                command = self.add_product)
        self.add_button.grid(row = 9, column = 0, columnspan = 2, padx = (40, 0), pady = (40, 30))


        #### Update Product Frame ####
        self.space              = ctk.CTkLabel(self.employee_update_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2)
        self.product_code_label = ctk.CTkLabel(self.employee_update_frame, text = "Product Code")
        self.product_code_label.grid(row = 1, column = 0, padx = (0, 100))
        self.prod_code_update = ctk.StringVar()
        self.product_code_entry = ctk.CTkEntry(self.employee_update_frame, 
                                                width = 230, 
                                                textvariable = self.prod_code_update)
        self.product_code_entry.grid(row = 2, column = 0, padx = (40, 0), pady = (0, 30))
        self.product_name_label = ctk.CTkLabel(self.employee_update_frame, text = "Product name")
        self.product_name_label.grid(row = 3, column = 0, padx = (0, 100))
        self.prod_name_update = ctk.StringVar()
        self.product_name_entry = ctk.CTkEntry(self.employee_update_frame, 
                                                width = 230, 
                                                textvariable = self.prod_name_update)
        self.product_name_entry.grid(row = 4, column = 0, padx = (40, 0), pady = (0, 30))
        self.price_label        = ctk.CTkLabel(self.employee_update_frame, text = "Product price")
        self.price_label.grid(row = 3, column = 1, padx = (0, 110))
        self.prod_price_update = ctk.StringVar()
        self.price_entry        = ctk.CTkEntry(self.employee_update_frame, 
                                                width = 230, 
                                                textvariable = self.prod_price_update)
        self.price_entry.grid(row = 4, column = 1, padx = (30, 0), pady = (0, 30))
        self.product_desc_label = ctk.CTkLabel(self.employee_update_frame, text = "Product description")
        self.product_desc_label.grid(row = 5, column = 0, padx = (0, 70))
        self.prod_desc_update = ctk.StringVar()
        self.product_desc_text  = ctk.CTkEntry(self.employee_update_frame, 
                                               width = 230,
                                               textvariable = self.prod_desc_update)
        self.product_desc_text.grid(row = 6, column = 0, padx = (40, 0), pady = (0, 60))
        self.prod_min_label     = ctk.CTkLabel(self.employee_update_frame, text = "Minimum quantity")
        self.prod_min_label.grid(row = 5, column = 1, padx = (0, 100))
        self.prod_min_update = ctk.StringVar()
        self.prod_min_entry     = ctk.CTkEntry(self.employee_update_frame, 
                                               width = 230,
                                               textvariable = self.prod_min_update,
                                               placeholder_text = "Leave empty to keep it")
        self.prod_min_entry.grid(row = 6, column = 1, padx = (30, 0), pady = (0, 60))
        self.update_button      = ctk.CTkButton(self.employee_update_frame, 
                                                text = "Update product", 
                                                command = self.update_product)
        self.update_button.grid(row = 7, column = 0, columnspan = 2, padx = (40, 0), pady = (15, 30))


        #### Delete Product Frame ####
        self.space              = ctk.CTkLabel(self.employee_delete_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2)
        self.product_code_label = ctk.CTkLabel(self.employee_delete_frame, text = "Product Code")
        self.product_code_label.grid(row = 1, column = 0, columnspan = 2, padx = (0, 110))
        self.product_code_entry = ctk.CTkEntry(self.employee_delete_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter product code")
        self.product_code_entry.grid(row = 2, column = 0, columnspan = 2, padx = (40, 0), pady = (0, 30))
        self.delete_button      = ctk.CTkButton(self.employee_delete_frame, text = "Delete product", 
                                                width = 230,  
                                                command = self.delete_product)
        self.delete_button.grid(row = 3, column = 0, columnspan = 2, padx = (40, 0), pady = (0, 30))



        #### show product database frame ####
        #### treeview ####
        self.selcet_label       = ctk.CTkLabel(self.employee_database_frame, text = "Select product")
        self.selcet_label.grid(row = 0, column = 0, pady = 20)
        self.ID_entry           = ctk.CTkEntry(self.employee_database_frame, width = 150, placeholder_text = "ID")
        self.ID_entry.grid(row = 0, column = 1, pady = 20)
        self.select_button      = ctk.CTkButton(self.employee_database_frame, text = "Select", command = self.select_product)
        self.select_button.grid(row = 0, column = 2, pady = 20)

        self.emp_product_tree   = ttk.Treeview(self.employee_database_frame, columns = (1, 2, 3, 4, 5, 6), show = "headings")
        self.emp_product_tree.heading("#1", text = "ID")
        self.emp_product_tree.heading("#2", text = "Name")
        self.emp_product_tree.heading("#3", text = "Quantity")
        self.emp_product_tree.heading("#4", text = "Price")
        self.emp_product_tree.heading("#5", text = "Description")
        self.emp_product_tree.heading("#6", text = "Min qty")
        self.emp_product_tree.column("#1", width = 60)
        self.emp_product_tree.column("#2", width = 170)
        self.emp_product_tree.column("#3", width = 90)
        self.emp_product_tree.column("#4", width = 90)
        self.emp_product_tree.column("#5", width = 230)
        self.emp_product_tree.column("#6", width = 90)
        self.emp_product_tree.grid(row = 1, column = 0, columnspan = 3, sticky = ctk.NSEW)
        # self.emp_product_tree.pack(fill = ctk.BOTH, expand = True)

        #### sale frame ####
        self.space                  = ctk.CTkLabel(self.employee_sale_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2, pady = 20)
        self.sale_product_label     = ctk.CTkLabel(self.employee_sale_frame, text = "Product code")
        self.sale_product_label.grid(row = 1, column = 0, padx = (0, 100))
        self.sale_product_entry     = ctk.CTkEntry(self.employee_sale_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter product code")
        self.sale_product_entry.grid(row = 2, column = 0, padx = (40, 0), pady = (0, 30))
        self.sale_product_entry.bind("<FocusOut>", self.show_sale_product_info)
        self.sale_quantity_label    = ctk.CTkLabel(self.employee_sale_frame, text = "Quantity sold")
        self.sale_quantity_label.grid(row = 1, column = 1, padx = (0, 110))
        self.sale_quantity_entry    = ctk.CTkEntry(self.employee_sale_frame, 
                                                width = 230, 
                                                placeholder_text = "Enter quantity")
        self.sale_quantity_entry.grid(row = 2, column = 1, padx = (30, 0), pady = (0, 30))
        self.sale_info_label        = ctk.CTkLabel(self.employee_sale_frame, text = "")
        self.sale_info_label.grid(row = 3, column = 0, columnspan = 2, pady = (10, 0))
        self.sell_button            = ctk.CTkButton(self.employee_sale_frame, 
                                                text = "Sell product", 
                                                command = self.sell_product_action)
        self.sell_button.grid(row = 4, column = 0, columnspan = 2, padx = (40, 0), pady = (20, 30))

        #### sales report frame (employee) ####
        self.employee_today_label      = ctk.CTkLabel(self.employee_report_frame, text = "Today", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.employee_today_label.grid(row = 0, column = 0, padx = 20, pady = (15, 5), sticky = "w")
        self.employee_month_label      = ctk.CTkLabel(self.employee_report_frame, text = "This month", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.employee_month_label.grid(row = 0, column = 1, padx = 20, pady = (15, 5), sticky = "w")
        self.employee_today_sales_tree = ttk.Treeview(self.employee_report_frame, columns = (1, 2, 3, 4, 5), show = "headings", height = 6)
        self.employee_today_sales_tree.heading("#1", text = "Invoice")
        self.employee_today_sales_tree.heading("#2", text = "Product")
        self.employee_today_sales_tree.heading("#3", text = "Quantity")
        self.employee_today_sales_tree.heading("#4", text = "Unit price")
        self.employee_today_sales_tree.heading("#5", text = "Total")
        self.employee_today_sales_tree.column("#1", width = 80)
        self.employee_today_sales_tree.column("#2", width = 240)
        self.employee_today_sales_tree.column("#3", width = 110)
        self.employee_today_sales_tree.column("#4", width = 130)
        self.employee_today_sales_tree.column("#5", width = 130)
        self.employee_today_sales_tree.grid(row = 1, column = 0, columnspan = 2, padx = 20, sticky = "nsew")
        self.employee_best_label       = ctk.CTkLabel(self.employee_report_frame, text = "Best selling products", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.employee_best_label.grid(row = 2, column = 0, columnspan = 2, padx = 20, pady = (15, 5), sticky = "w")
        self.employee_best_tree        = ttk.Treeview(self.employee_report_frame, columns = (1, 2, 3), show = "headings", height = 5)
        self.employee_best_tree.heading("#1", text = "Product")
        self.employee_best_tree.heading("#2", text = "Quantity sold")
        self.employee_best_tree.heading("#3", text = "Revenue")
        self.employee_best_tree.column("#1", width = 300)
        self.employee_best_tree.column("#2", width = 180)
        self.employee_best_tree.column("#3", width = 180)
        self.employee_best_tree.grid(row = 3, column = 0, columnspan = 2, padx = 20, pady = (0, 15), sticky = "nsew")

        #### low stock frame (employee) ####
        self.employee_low_stock_label  = ctk.CTkLabel(self.employee_low_stock_frame, text = "Products that need reordering", font = ctk.CTkFont(size = 15, weight = "bold"))
        self.employee_low_stock_label.grid(row = 0, column = 0, columnspan = 2, padx = 20, pady = 15, sticky = "w")
        self.employee_low_stock_tree   = ttk.Treeview(self.employee_low_stock_frame, columns = (1, 2, 3, 4), show = "headings", height = 13)
        self.employee_low_stock_tree.heading("#1", text = "ID")
        self.employee_low_stock_tree.heading("#2", text = "Product")
        self.employee_low_stock_tree.heading("#3", text = "Quantity")
        self.employee_low_stock_tree.heading("#4", text = "Minimum quantity")
        self.employee_low_stock_tree.column("#1", width = 60)
        self.employee_low_stock_tree.column("#2", width = 300)
        self.employee_low_stock_tree.column("#3", width = 120)
        self.employee_low_stock_tree.column("#4", width = 180)
        self.employee_low_stock_tree.grid(row = 1, column = 0, columnspan = 2, padx = 20, sticky = "nsew")
        self.employee_low_stock_refresh = ctk.CTkButton(self.employee_low_stock_frame, text = "Refresh", width = 120, command = self.refresh_low_stock_trees)
        self.employee_low_stock_refresh.grid(row = 2, column = 0, columnspan = 2, pady = 15)




    """ Sign In Functions """



    def on_sign_in(self):
        
        self.user_name = self.signin_user_name.get()
        self.password = self.signin_password.get()
        self.current_user = self.user_name

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('SELECT Emp_Id, Password, password_hash FROM Employee WHERE User_Name = ?', [self.user_name])
        row = cursor.fetchone()

        if row:
            employee_id, old_password, password_hash = row[0], row[1], row[2]

            signed_in = False
            if password_hash:
                signed_in = verify_password(self.password, password_hash)
            elif old_password not in (None, ""):
                # database from before the hashing change: check the plain password, then keep only the hash
                if str(self.password) == str(old_password):
                    cursor.execute('UPDATE Employee SET Password = NULL, password_hash = ? WHERE Emp_Id = ?',
                                   [hash_password(self.password), employee_id])
                    conn.commit()
                    signed_in = True
            conn.close()

            if signed_in:
                self.employee = employee_role()
                self.current_role = "Employee"
                self.employee_id = employee_id

                self.signin_form.destroy()

                self.show_employee_dashboard()
                self.check_low_stock_alert()
            else:
                CTkMessagebox(title = "Failed", message = "Not Found")

        elif self.user_name == "admin":
            cursor.execute('SELECT Password_Admin, password_hash FROM Admin WHERE Admin_User_Name = ?', ['admin'])
            row = cursor.fetchone()

            signed_in = False
            if row:
                old_password, password_hash = row[0], row[1]
                if password_hash:
                    signed_in = verify_password(self.password, password_hash)
                elif old_password is not None and str(self.password) == str(old_password):
                    # database from before the hashing change
                    cursor.execute('UPDATE Admin SET password_hash = ? WHERE Admin_User_Name = ?',
                                   [hash_password(self.password), 'admin'])
                    conn.commit()
                    signed_in = True
            conn.close()

            if signed_in:
                self.admin = admin_role()   # singlton  

                self.current_role = "Admin"
                self.signin_form.destroy()

                self.show_admin_dashboard()
                self.check_low_stock_alert()
            else:
                CTkMessagebox(title = "Failed", message = "Not Found")
        else:
            conn.close()
            CTkMessagebox(title = "Failed", message = "Not Found")


    """ admin dashboard functions """
    def show_admin_dashboard(self):
        self.admin_dashboard_frame.grid_rowconfigure(0, weight = 1)
        self.admin_dashboard_frame.grid_columnconfigure(1, weight = 1)
        self.admin_dashboard_frame.pack(fill = ctk.BOTH, expand = True)
        self.admin_left_frame.grid(row = 0, column = 0, sticky = ctk.NSEW)
        self.admin_left_frame.grid_rowconfigure(9, weight = 1)
        self.change_admin_frame("add employee")

    def change_admin_frame(self, frame_name):
        if frame_name == "add employee":
            self.admin_add_employee_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_add_employee_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.admin_add_employee_frame.grid_forget()

        if frame_name == "update employee":
            # print("show update frame")
            self.admin_update_emp_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_update_emp_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.admin_update_emp_frame.grid_forget()

        if frame_name == "delete employee":
            # print("show delete frame")
            self.admin_delete_emp_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_delete_emp_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.admin_delete_emp_frame.grid_forget()

        if frame_name == "show employee database":
            self.admin_employee_database_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_employee_database_frame.grid_columnconfigure((0, 1), weight = 1)
            self.show_admin_Employee_TreeView()
        else:
            self.admin_employee_database_frame.grid_forget()

        if frame_name == "show product database":
            self.admin_product_database_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_product_database_frame.grid_columnconfigure((0, 1), weight = 1)
            self.show_admin_Product_TreeView()
        else:
            self.admin_product_database_frame.grid_forget()

        if frame_name == "sales report":
            self.admin_report_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_report_frame.grid_columnconfigure((0, 1), weight = 1)
            self.admin_report_frame.grid_rowconfigure(1, weight = 1)
            self.admin_report_frame.grid_rowconfigure(3, weight = 1)
            self.show_admin_report_values()
        else:
            self.admin_report_frame.grid_forget()

        if frame_name == "audit log":
            self.admin_audit_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.show_audit_TreeView()
        else:
            self.admin_audit_frame.grid_forget()

        if frame_name == "low stock":
            self.admin_low_stock_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.admin_low_stock_frame.grid_columnconfigure((0, 1), weight = 1)
            self.admin_low_stock_frame.grid_rowconfigure(1, weight = 1)
            self.show_low_stock_TreeView(self.admin_low_stock_tree)
        else:
            self.admin_low_stock_frame.grid_forget()

    def show_add_employee_frame(self):
        self.change_admin_frame("add employee")
    def show_update_employee_frame(self):
        self.change_admin_frame("update employee")
    def show_delete_employee_frame(self):
        self.change_admin_frame("delete employee")
    def show_employee_database_frame(self):
        self.change_admin_frame("show employee database")
    def show_product_database_frame(self):
        self.change_admin_frame("show product database")
    def show_admin_report_frame(self):
        self.change_admin_frame("sales report")
    def show_admin_audit_frame(self):
        self.change_admin_frame("audit log")
    def show_admin_low_stock_frame(self):
        self.change_admin_frame("low stock")

    def admin_add_employee(self):
        employee_name       = self.employee_name_entry.get()
        employee_username   = self.employee_username_entry.get()
        employee_password   = self.employee_password_entry.get()
        employee_country    = self.employee_country_entry.get()
        employee_city       = self.employee_city_entry.get()
        employee_salary     = self.employee_salary_entry.get()

        if not employee_username or not employee_password:
            CTkMessagebox(title = "Failed", message = "User name and password are required")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        insert_data = [employee_name, employee_country, employee_city, employee_username, hash_password(employee_password), employee_salary, 123]

        cursor.execute('INSERT INTO Employee (Name, Country, City, User_Name, password_hash, Salary, Password_Admin) VALUES (?, ?, ?, ?, ?, ?, ?)', insert_data)
        log_action(cursor, "ADD", "Employee", cursor.lastrowid,
                   f"Added employee {employee_name} (user name {employee_username})", self.current_user, self.current_role)
        
        conn.commit()
        conn.close()
        CTkMessagebox(title = "Success ", message = "Employee added successfully")

    def admin_update_employee(self):
        employee_id, error = read_number_field(self.emp_id.get(), "employee id")
        if error:
            CTkMessagebox(title = "Failed ", message = error)
            return
        employee_username   = self.emp_user.get()
        employee_password   = self.emp_pass.get()
        employee_salary     = self.emp_sal.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('SELECT Emp_Id FROM Employee WHERE Emp_Id = ?', [employee_id])
        result = cursor.fetchone()

        if result:
            if employee_password:
                updated_data = [employee_username, hash_password(employee_password), employee_salary, employee_id]
                cursor.execute('UPDATE Employee SET User_Name = ?, Password = NULL, password_hash = ?, Salary = ? WHERE Emp_Id = ?', updated_data)
                details = f"Updated employee {employee_id} (user name {employee_username}, salary {employee_salary}, new password)"
            else:
                updated_data = [employee_username, employee_salary, employee_id]
                cursor.execute('UPDATE Employee SET User_Name = ?, Salary = ? WHERE Emp_Id = ?', updated_data)
                details = f"Updated employee {employee_id} (user name {employee_username}, salary {employee_salary})"

            log_action(cursor, "UPDATE", "Employee", employee_id, details, self.current_user, self.current_role)
            conn.commit()

            CTkMessagebox(title = "Success ", message = "Employee Updated successfully")
        else:
            CTkMessagebox(title = "Failed ", message = "the employee id doesn't exist")
            
        conn.close()

    def admin_delete_employee(self):
        employee_id, error = read_number_field(self.emp_id_del.get(), "employee id")
        if error:
            CTkMessagebox(title = "Failed", message = error)
            return
        self.emp_id_del.set("")
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT Emp_Id FROM Employee WHERE Emp_Id = ?', [employee_id])
        conn.commit()
        row = cursor.fetchone()

        if row:
            cursor.execute('DELETE FROM Employee WHERE Emp_Id = ?', [employee_id])
            log_action(cursor, "DELETE", "Employee", employee_id, f"Deleted employee {employee_id}",
                       self.current_user, self.current_role)
            conn.commit()
            CTkMessagebox(title = "Success", message = "Employee Deleted successfully")
        else:
            CTkMessagebox(title = "Failed", message = "Employee id Not Found")
        conn.close()

    def show_admin_Employee_TreeView(self):
        self.admin_emp_tree.delete(*self.admin_emp_tree.get_children())
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT Emp_Id, Name, Country, City, User_Name, Salary, password_hash FROM Employee")
        rows = cursor.fetchall()
        for row in rows:
            data = (row[0], row[1], row[2], row[3], row[4], "hashed" if row[6] else "not set", row[5])
            self.admin_emp_tree.insert(parent = '', index = 0, values = data)
    
        conn.close()

    def show_admin_Product_TreeView(self):
        self.admin_product_tree.delete(*self.admin_product_tree.get_children())
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT Product_Id, Product_Name, Quantity, Price, Description, COALESCE(Min_Quantity, 0) FROM products")
        rows = cursor.fetchall()
        for row in rows:
            self.admin_product_tree.insert(parent = '', index = 0, values = row)
    
        conn.close()

    def back_to_signin_admin(self):
        return
        self.admin_dashboard_frame.destroy()
        self.signin_form.place(relx = 0.5, rely = 0.5, anchor = "center")



    """ employee dashboard functions """
    def show_employee_dashboard(self):
        self.employee_dashboard_frame.grid_rowconfigure(0, weight = 1)
        self.employee_dashboard_frame.grid_columnconfigure(1, weight = 1)
        self.employee_dashboard_frame.pack(fill = ctk.BOTH, expand = True)
        self.employee_left_frame.grid(row = 0, column = 0, sticky = ctk.NSEW)
        self.employee_left_frame.grid_rowconfigure(8, weight = 1)
        self.change_dashboard_frame("add")

    def change_dashboard_frame(self, frame_name):
        if frame_name == "add":
            # print("show add frame")
            self.employee_add_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_add_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.employee_add_frame.grid_forget()

        if frame_name == "update":
            # print("show update frame")
            self.employee_update_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_update_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.employee_update_frame.grid_forget()

        if frame_name == "delete":
            self.employee_delete_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_delete_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.employee_delete_frame.grid_forget()

        if frame_name == "database":
            self.employee_database_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_database_frame.grid_columnconfigure((0, 1, 2), weight = 1)
            self.show_Product_TreeView()
        else:
            self.employee_database_frame.grid_forget()

        if frame_name == "sale":
            self.employee_sale_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_sale_frame.grid_columnconfigure((0, 1), weight = 1)
        else:
            self.employee_sale_frame.grid_forget()

        if frame_name == "report":
            self.employee_report_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_report_frame.grid_columnconfigure((0, 1), weight = 1)
            self.employee_report_frame.grid_rowconfigure(1, weight = 1)
            self.employee_report_frame.grid_rowconfigure(3, weight = 1)
            self.show_employee_report_values()
        else:
            self.employee_report_frame.grid_forget()

        if frame_name == "low stock":
            self.employee_low_stock_frame.grid(row = 0, column = 1, sticky = ctk.NSEW)
            self.employee_low_stock_frame.grid_columnconfigure((0, 1), weight = 1)
            self.employee_low_stock_frame.grid_rowconfigure(1, weight = 1)
            self.show_low_stock_TreeView(self.employee_low_stock_tree)
        else:
            self.employee_low_stock_frame.grid_forget()

    def show_add_product_frame(self):
        self.change_dashboard_frame("add")
    def show_update_product_frame(self):
        self.change_dashboard_frame("update")
    def show_delete_product_frame(self):
        self.change_dashboard_frame("delete")
    def show_database_frame(self):
        self.change_dashboard_frame("database")
    def show_sale_frame(self):
        self.change_dashboard_frame("sale")
    def show_report_frame(self):
        self.change_dashboard_frame("report")
    def show_low_stock_frame(self):
        self.change_dashboard_frame("low stock")
    
    def add_product(self):
        prod_name   = self.prod_name_add.get()
        prod_price  = self.prod_price_add.get()
        prod_ctr    = self.product_ctr_entry.get()
        prod_desc   = self.prod_desc_add.get()
        prod_min    = self.prod_min_add.get()

        try:
            prod_min = int(prod_min)
        except ValueError:
            CTkMessagebox(title = "Failed", message = "the minimum quantity must be a number")
            return

        conn        = sqlite3.connect(DB_PATH)
        cursor      = conn.cursor()

        # get employee id
        cursor.execute('SELECT * FROM Employee WHERE User_Name = ?', [self.user_name])
        rows = cursor.fetchall()
        self.employee_id = rows[0][0]

        insert_data = [prod_name, prod_price, prod_ctr, prod_desc, self.employee_id, 123, prod_min]
        cursor.execute('INSERT INTO products (Product_Name, Price, Quantity, Description, Emp_Id, Password_Admin, Min_Quantity) VALUES (?, ?, ?, ?, ?, ?, ?)', insert_data)
        log_action(cursor, "ADD", "products", cursor.lastrowid,
                   f"Added product {prod_name} (quantity {prod_ctr}, price {prod_price}, minimum {prod_min})",
                   self.current_user, self.current_role)
        conn.commit()
        conn.close()
        self.refresh_low_stock_trees()
        CTkMessagebox(title = "Success", message = "Product added successfully")

    def update_product(self):
        prod_id, error = read_number_field(self.prod_code_update.get(), "product code")
        if error:
            CTkMessagebox(title = "Failed", message = error)
            return
        prod_name   = self.prod_name_update.get()
        prod_price  = self.prod_price_update.get()
        prod_desc   = self.product_desc_text.get()
        prod_min    = self.prod_min_update.get().strip()
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # get employee id
        cursor.execute('SELECT * FROM Employee WHERE User_Name = ?', [self.user_name])
        rows = cursor.fetchall()
        self.employee_id = rows[0][0]


        cursor.execute('SELECT Product_Id FROM products WHERE Product_Id = ?', [prod_id])
        row = cursor.fetchone()
        conn.commit()

        if row:
            if prod_min != "":
                try:
                    prod_min = int(prod_min)
                except ValueError:
                    conn.close()
                    CTkMessagebox(title = "Failed", message = "the minimum quantity must be a number")
                    return
                updated_data = [prod_name, prod_price, prod_desc, prod_min, self.employee_id, prod_id]
                cursor.execute('UPDATE Products SET Product_Name = ?, Price = ?, Description = ?, Min_Quantity = ?, Emp_Id = ? WHERE Product_Id = ?', updated_data)
                details = f"Updated product {prod_id} (name {prod_name}, price {prod_price}, minimum {prod_min})"
            else:
                updated_data = [prod_name, prod_price, prod_desc, self.employee_id, prod_id]
                cursor.execute('UPDATE Products SET Product_Name = ?, Price = ?, Description = ?, Emp_Id = ? WHERE Product_Id = ?', updated_data)
                details = f"Updated product {prod_id} (name {prod_name}, price {prod_price})"

            log_action(cursor, "UPDATE", "products", prod_id, details, self.current_user, self.current_role)
            conn.commit()
            conn.close()
            self.refresh_low_stock_trees()
            CTkMessagebox(title = "Success", message = "Product Updated successfully")
 
        else:
            conn.close()
            CTkMessagebox(title = "Failed", message = "the product code doesn't exist")

    def delete_product(self):
        prod_id = self.product_code_entry.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT Product_Id, Product_Name FROM products WHERE Product_Id = ?', [prod_id])
        row = cursor.fetchone()

        if row:
            cursor.execute('DELETE FROM Products WHERE Product_Id = ?', [prod_id])
            log_action(cursor, "DELETE", "products", prod_id, f"Deleted product {prod_id} ({row[1]})",
                       self.current_user, self.current_role)
            conn.commit()
            conn.close()
            self.refresh_low_stock_trees()
            CTkMessagebox(title = "Success", message = "Product Delted successfully")

        else:
            conn.close()
            CTkMessagebox(title = "Failed", message = "Product Not Found")

    def show_Product_TreeView(self):
        self.emp_product_tree.delete(*self.emp_product_tree.get_children())
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT Product_Id, Product_Name, Quantity, Price, Description, COALESCE(Min_Quantity, 0) FROM products")
        rows = cursor.fetchall()
        for row in rows:
            self.emp_product_tree.insert(parent = '', index = 0, values = row)
    
        conn.close()

    def select_product(self):
        selected_id = self.ID_entry.get()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        if selected_id:
            self.emp_product_tree.delete(*self.emp_product_tree.get_children())
            cursor.execute('SELECT Product_Id, Product_Name, Quantity, Price, Description, COALESCE(Min_Quantity, 0) FROM products WHERE Product_Id = ?', [selected_id])
            rows = cursor.fetchall()
            for row in rows:
                self.emp_product_tree.insert(parent = '', index = 0, values = row)
        else:
            CTkMessagebox(title = "Failed", message = "Please select a product id")
            self.show_Product_TreeView()
        conn.close()


    def back_to_signin_employee(self):
        return
        self.employee_dashboard_frame.destroy()
        self.signin_form.place(relx = 0.5, rely = 0.5, anchor = "center")


    """ sales, reports, audit log and low stock functions """

    def show_sale_product_info(self, event = None):
        product_id = self.sale_product_entry.get().strip()
        if not product_id:
            self.sale_info_label.configure(text = "")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT Product_Name, Price, Quantity FROM products WHERE Product_Id = ?", [product_id])
        row = cursor.fetchone()
        conn.close()

        if row:
            self.sale_info_label.configure(text = f"{row[0]} - price {float(row[1]):.2f} - in stock {row[2]}")
        else:
            self.sale_info_label.configure(text = "no product with this code")

    def sell_product_action(self):
        product_id  = self.sale_product_entry.get().strip()
        quantity    = self.sale_quantity_entry.get().strip()

        if not product_id or not quantity:
            CTkMessagebox(title = "Failed", message = "Please enter the product code and the quantity")
            return

        try:
            product_id = int(product_id)
            quantity   = int(quantity)
        except ValueError:
            CTkMessagebox(title = "Failed", message = "Product code and quantity must be numbers")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # get employee id
        cursor.execute('SELECT Emp_Id FROM Employee WHERE User_Name = ?', [self.user_name])
        rows = cursor.fetchall()
        if not rows:
            conn.close()
            CTkMessagebox(title = "Failed", message = "the signed in employee was not found")
            return
        self.employee_id = rows[0][0]

        saved, message, invoice_id, total = sell_product(conn, product_id, quantity, self.employee_id,
                                                         self.current_user, self.current_role)

        cursor.execute("SELECT Quantity, COALESCE(Min_Quantity, 0) FROM products WHERE Product_Id = ?", [product_id])
        row = cursor.fetchone()
        conn.close()

        if saved:
            self.sale_product_entry.delete(0, "end")
            self.sale_quantity_entry.delete(0, "end")
            self.sale_info_label.configure(text = "")
            CTkMessagebox(title = "Success", message = message)
            self.refresh_low_stock_trees()
            self.show_employee_report_values()
            if row and row[0] <= row[1]:
                CTkMessagebox(title = "Low stock alert",
                              message = f"Product {product_id} reached its minimum quantity ({row[0]} left). It is time to reorder.")
        else:
            CTkMessagebox(title = "Failed", message = message)

    def show_report_values(self, today_label, month_label, today_tree, best_tree):
        conn = sqlite3.connect(DB_PATH)
        today_count, today_total = get_sales_total(conn, "today")
        month_count, month_total = get_sales_total(conn, "month")
        today_rows = get_today_sales(conn)
        best_rows  = get_best_selling_products(conn)
        conn.close()

        today_label.configure(text = f"Today: {today_count} sales, {float(today_total):.2f}")
        month_label.configure(text = f"This month: {month_count} sales, {float(month_total):.2f}")

        today_tree.delete(*today_tree.get_children())
        for row in today_rows:
            today_tree.insert(parent = '', index = 0,
                              values = (row[0], row[1], row[2], f"{float(row[3]):.2f}", f"{float(row[4]):.2f}"))

        best_tree.delete(*best_tree.get_children())
        for row in best_rows:
            best_tree.insert(parent = '', index = 0, values = (row[0], row[1], f"{float(row[2]):.2f}"))

    def show_admin_report_values(self):
        self.show_report_values(self.admin_today_label, self.admin_month_label,
                                self.admin_today_sales_tree, self.admin_best_tree)

    def show_employee_report_values(self):
        self.show_report_values(self.employee_today_label, self.employee_month_label,
                                self.employee_today_sales_tree, self.employee_best_tree)

    def show_audit_TreeView(self):
        self.admin_audit_tree.delete(*self.admin_audit_tree.get_children())
        conn = sqlite3.connect(DB_PATH)
        rows = get_audit_log(conn)
        conn.close()
        for row in rows:
            self.admin_audit_tree.insert(parent = '', index = 0, values = row)

    def show_low_stock_TreeView(self, tree):
        tree.delete(*tree.get_children())
        conn = sqlite3.connect(DB_PATH)
        rows = get_low_stock_products(conn)
        conn.close()
        for row in rows:
            tree.insert(parent = '', index = 0, values = row)

    def refresh_low_stock_trees(self):
        self.show_low_stock_TreeView(self.admin_low_stock_tree)
        self.show_low_stock_TreeView(self.employee_low_stock_tree)

    def check_low_stock_alert(self):
        conn = sqlite3.connect(DB_PATH)
        rows = get_low_stock_products(conn)
        conn.close()
        if not rows:
            return

        lines = "\n".join(f"ID {row[0]} - {row[1]}: {row[2]} left (minimum {row[3]})" for row in rows[:10])
        if len(rows) > 10:
            lines = lines + f"\n... and {len(rows) - 10} more"
        CTkMessagebox(title = "Low stock alert", message = "These products need reordering:\n" + lines)


    def change_appearance_mode_event(self):
        current_mode = self.switch_appearance.get()
        if current_mode:
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")


if __name__ == "__main__":
    create_database()
    app = MainApp()
    app.mainloop()
