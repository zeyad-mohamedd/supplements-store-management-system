-- Schema of Test_dbbb.db. The app creates it automatically on first run.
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
CREATE TABLE IF NOT EXISTS Admin (
            Admin_User_Name     TEXT,
            Password_Admin      INTEGER PRIMARY KEY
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
            FOREIGN KEY(Password_Admin) REFERENCES Admin(Password_Admin)
        );

INSERT INTO Admin (Admin_User_Name, Password_Admin) SELECT 'admin', 123 WHERE NOT EXISTS (SELECT 1 FROM Admin);
