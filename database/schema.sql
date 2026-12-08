-- Schema of Test_dbbb.db. The app creates it automatically on first run.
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
CREATE TABLE IF NOT EXISTS Admin (
            Admin_User_Name     TEXT,
            Password_Admin      INTEGER PRIMARY KEY,
            password_hash       TEXT
        );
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

-- One row per sale: the invoice it belongs to, the product, the quantity and the money.
CREATE TABLE IF NOT EXISTS Invoices (
            Invoice_Id          INTEGER PRIMARY KEY AUTOINCREMENT,
            Invoice_Date        TEXT,
            Emp_Id              INTEGER,
            Total_Amount        REAL,
            FOREIGN KEY(Emp_Id) REFERENCES Employee(Emp_Id)
        );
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

-- Every add, update and delete, with who did it and when.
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

INSERT INTO Admin (Admin_User_Name, Password_Admin) SELECT 'admin', 123 WHERE NOT EXISTS (SELECT 1 FROM Admin);
