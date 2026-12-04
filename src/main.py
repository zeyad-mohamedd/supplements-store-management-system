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
            FOREIGN KEY(Password_Admin) REFERENCES Admin(Password_Admin),
            FOREIGN KEY(Emp_Id) REFERENCES Employee(Emp_Id)
        );
    '''
    create_table_Admin = '''
        CREATE TABLE IF NOT EXISTS Admin (
            Admin_User_Name     TEXT,
            Password_Admin      INTEGER PRIMARY KEY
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
            FOREIGN KEY(Password_Admin) REFERENCES Admin(Password_Admin)
        );
    '''

    cursor.execute(create_table_products)
    cursor.execute(create_table_Admin)
    cursor.execute(create_table_Employee)

    values_to_insert = ('admin', 123)
    cursor.execute("SELECT COUNT(*) FROM Admin WHERE Admin_User_Name = ? AND Password_Admin = ?", values_to_insert)
    result = cursor.fetchone()[0]
    if result == 0:
        cursor.execute('INSERT INTO Admin (Admin_User_Name, Password_Admin) VALUES (?, ?)', values_to_insert)

    conn.commit()
    conn.close()


""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""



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

        
        """ employee Frame """
        self.employee_dashboard_frame   = ctk.CTkFrame(self, fg_color = "transparent")

        self.employee_left_frame        = ctk.CTkFrame(self.employee_dashboard_frame)

        self.employee_add_frame         = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_update_frame      = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_delete_frame      = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")
        self.employee_database_frame    = ctk.CTkFrame(self.employee_dashboard_frame, fg_color = "transparent")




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
        self.switch_appearance.grid(row = 8, column = 0, padx = 20, pady = 20, sticky = "s")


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
        self.emp_id = ctk.IntVar()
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
        self.emp_id_del = ctk.IntVar()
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
        self.admin_emp_tree.heading("#6", text = "Password")
        self.admin_emp_tree.heading("#7", text = "Salary")
        self.admin_emp_tree.pack(fill = "both", expand = True)

        #### show product database Frame ####
        self.admin_product_tree = ttk.Treeview(self.admin_product_database_frame, columns = (1, 2, 3, 4, 5), show = "headings")
        self.admin_product_tree.heading("#1", text = "ID")
        self.admin_product_tree.heading("#2", text = "Name")
        self.admin_product_tree.heading("#3", text = "Quantity")
        self.admin_product_tree.heading("#4", text = "Price")
        self.admin_product_tree.heading("#5", text = "Description")
        self.admin_product_tree.pack(fill = "both", expand = True)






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
        self.switch_appearance.grid(row = 7, column = 0, padx = 20, pady = 20, sticky = "s")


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

        self.add_button         = ctk.CTkButton(self.employee_add_frame, 
                                                text = "Add product", 
                                                command = self.add_product)
        self.add_button.grid(row = 9, column = 0, columnspan = 2, padx = (40, 0), pady = (40, 30))


        #### Update Product Frame ####
        self.space              = ctk.CTkLabel(self.employee_update_frame, text = "")
        self.space.grid(row = 0, column = 0, columnspan = 2)
        self.product_code_label = ctk.CTkLabel(self.employee_update_frame, text = "Product Code")
        self.product_code_label.grid(row = 1, column = 0, padx = (0, 100))
        self.prod_code_update = ctk.IntVar()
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

        self.emp_product_tree   = ttk.Treeview(self.employee_database_frame, columns = (1, 2, 3, 4, 5), show = "headings")
        self.emp_product_tree.heading("#1", text = "ID")
        self.emp_product_tree.heading("#2", text = "Name")
        self.emp_product_tree.heading("#3", text = "Quantity")
        self.emp_product_tree.heading("#4", text = "Price")
        self.emp_product_tree.heading("#5", text = "Description")
        self.emp_product_tree.grid(row = 1, column = 0, columnspan = 3, sticky = ctk.NSEW)
        # self.emp_product_tree.pack(fill = ctk.BOTH, expand = True)




    """ Sign In Functions """



    def on_sign_in(self):
        
        self.user_name = self.signin_user_name.get()
        self.password = self.signin_password.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        select_query = f'''SELECT User_Name FROM Employee WHERE User_Name = "{self.user_name}"'''
        cursor.execute(select_query)
        row = cursor.fetchone()

        if row:
            select_query = f'''SELECT Password FROM Employee WHERE Password = "{self.password}"'''
            cursor.execute(select_query)
            row = cursor.fetchone()
            if row:
                self.employee = employee_role()

                self.signin_form.destroy()

                self.show_employee_dashboard()
            else:
                CTkMessagebox(title = "Failed", message = "Not Found")

        elif self.user_name == "admin":
            select_query = f'''SELECT Password_Admin FROM Admin WHERE Password_Admin = "{self.password}"'''
            cursor.execute(select_query)
            row = cursor.fetchone()

            if row:
                self.admin = admin_role()   # singlton  

                self.signin_form.destroy()

                self.show_admin_dashboard()
            else:
                CTkMessagebox(title = "Failed", message = "Not Found")
        else:
            CTkMessagebox(title = "Failed", message = "Not Found")


    """ admin dashboard functions """
    def show_admin_dashboard(self):
        self.admin_dashboard_frame.grid_rowconfigure(0, weight = 1)
        self.admin_dashboard_frame.grid_columnconfigure(1, weight = 1)
        self.admin_dashboard_frame.pack(fill = ctk.BOTH, expand = True)
        self.admin_left_frame.grid(row = 0, column = 0, sticky = ctk.NSEW)
        self.admin_left_frame.grid_rowconfigure(6, weight = 1)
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

    def admin_add_employee(self):
        employee_name       = self.employee_name_entry.get()
        employee_username   = self.employee_username_entry.get()
        employee_password   = self.employee_password_entry.get()
        employee_country    = self.employee_country_entry.get()
        employee_city       = self.employee_city_entry.get()
        employee_salary     = self.employee_salary_entry.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        insert_data = [employee_name, employee_country, employee_city, employee_username, employee_password, employee_salary, 123]

        cursor.execute('INSERT INTO Employee (Name, Country, City, User_Name, Password, Salary, Password_Admin) VALUES (?, ?, ?, ?, ?, ?, ?)', insert_data)
        
        conn.commit()
        conn.close()
        CTkMessagebox(title = "Success ", message = "Employee added successfully")

    def admin_update_employee(self):
        employee_id         = self.emp_id.get()
        employee_username   = self.emp_user.get()
        employee_password   = self.emp_pass.get()
        employee_salary     = self.emp_sal.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        select_query = f'''SELECT Emp_Id FROM Employee WHERE Emp_Id = {employee_id}'''
        cursor.execute(select_query)
        result = cursor.fetchone()

        if result:
            updated_data = [employee_username, employee_password, employee_salary, employee_id]
            cursor.execute('UPDATE Employee SET User_Name = ?, Password = ?, Salary = ? WHERE Emp_Id = ?', updated_data)
            conn.commit()

            CTkMessagebox(title = "Success ", message = "Employee Updated successfully")
        else:
            CTkMessagebox(title = "Failed ", message = "the employee id doesn't exist")
            
        conn.close()

    def admin_delete_employee(self):
        employee_id         = self.emp_id_del.get()
        self.emp_id_del.set("")
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT Emp_Id FROM Employee WHERE Emp_Id = ?', [employee_id])
        conn.commit()
        row = cursor.fetchone()

        if row:
            cursor.execute('DELETE FROM Employee WHERE Emp_Id = ?', [employee_id])
            conn.commit()
            CTkMessagebox(title = "Success", message = "Employee Deleted successfully")
        else:
            CTkMessagebox(title = "Failed", message = "Employee id Not Found")






    def show_admin_Employee_TreeView(self):
        self.admin_emp_tree.delete(*self.admin_emp_tree.get_children())
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Employee")
        rows = cursor.fetchall()
        for row in rows:
            data = (row[0], row[1], row[2], row[3], row[4], row[5], row[6])
            self.admin_emp_tree.insert(parent = '', index = 0, values = data)
    
        conn.close()

    def show_admin_Product_TreeView(self):
        self.admin_product_tree.delete(*self.admin_product_tree.get_children())
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        rows = cursor.fetchall()
        for row in rows:
            data = (row[0], row[1], row[2], row[3], row[4])
            self.admin_product_tree.insert(parent = '', index = 0, values = data)
    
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
        self.employee_left_frame.grid_rowconfigure(5, weight = 1)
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

    def show_add_product_frame(self):
        self.change_dashboard_frame("add")
    def show_update_product_frame(self):
        self.change_dashboard_frame("update")
    def show_delete_product_frame(self):
        self.change_dashboard_frame("delete")
    def show_database_frame(self):
        self.change_dashboard_frame("database")
    
    def add_product(self):
        prod_name   = self.prod_name_add.get()
        prod_price  = self.prod_price_add.get()
        prod_ctr    = self.product_ctr_entry.get()
        prod_desc   = self.prod_desc_add.get()

        conn        = sqlite3.connect(DB_PATH)
        cursor      = conn.cursor()

        # get employee id
        cursor.execute('SELECT * FROM Employee WHERE User_Name = ?', [self.user_name])
        rows = cursor.fetchall()
        self.employee_id = rows[0][0]

        insert_data = [prod_name, prod_price, prod_ctr, prod_desc, self.employee_id, 123]
        cursor.execute('INSERT INTO products (Product_Name, Price, Quantity, Description, Emp_Id, Password_Admin) VALUES (?, ?, ?, ?, ?, ?)', insert_data)
        conn.commit()
        conn.close()
        CTkMessagebox(title = "Success", message = "Product added successfully")

    def update_product(self):
        prod_id     = self.prod_code_update.get()
        prod_name   = self.prod_name_update.get()
        prod_price  = self.prod_price_update.get()
        prod_desc   = self.product_desc_text.get()
        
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
            updated_data = [prod_name, prod_price, prod_desc, self.employee_id, prod_id]
            cursor.execute('UPDATE Products SET Product_Name = ?, Price = ?, Description = ?, Emp_Id = ? WHERE Product_Id = ?', updated_data)
            conn.commit()
            CTkMessagebox(title = "Success", message = "Product Updated successfully")
 
        else:
            CTkMessagebox(title = "Failed", message = "the product code doesn't exist")

        conn.close()

    def delete_product(self):
        prod_id = self.product_code_entry.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT Product_Id FROM products WHERE Product_Id = ?', [prod_id])
        row = cursor.fetchone()

        if row:
            cursor.execute('DELETE FROM Products WHERE Product_Id = ?', [prod_id])
            conn.commit()
            CTkMessagebox(title = "Success", message = "Product Delted successfully")

        else:
            CTkMessagebox(title = "Failed", message = "Product Not Found")


    def show_Product_TreeView(self):
        self.emp_product_tree.delete(*self.emp_product_tree.get_children())
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        rows = cursor.fetchall()
        for row in rows:
            data = (row[0], row[1], row[2], row[3], row[4])
            self.emp_product_tree.insert(parent = '', index = 0, values = data)
    
        conn.close()

    def select_product(self):
        selected_id = self.ID_entry.get()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        if selected_id:
            self.emp_product_tree.delete(*self.emp_product_tree.get_children())
            cursor.execute('SELECT * FROM products WHERE Product_Id = ?', [selected_id])
            rows = cursor.fetchall()
            for row in rows:
                data = (row[0], row[1], row[2], row[3], row[4])
                self.emp_product_tree.insert(parent = '', index = 0, values = data)
        else:
            CTkMessagebox(title = "Failed", message = "Please select a product id")
            self.show_Product_TreeView()
        conn.close()




    def back_to_signin_employee(self):
        return
        self.employee_dashboard_frame.destroy()
        self.signin_form.place(relx = 0.5, rely = 0.5, anchor = "center")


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
