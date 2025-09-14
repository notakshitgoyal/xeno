import sqlite3  # import sqlite3 module for database operations
from cryptography.fernet import Fernet  # import Fernet for encryption/decryption
import os  # import os for file system operations
import tkinter as tk  # import tkinter for GUI creation
from tkinter import messagebox, simpledialog  # import specific tkinter dialogs


# Generate a key and save it for encryption (Run once)
def generate_key():  # define function to generate encryption key
    if not os.path.exists("key.key"):  # check if key file already exists
        key = Fernet.generate_key()  # generate a new Fernet key
        with open("key.key", "wb") as key_file:  # open key file in write-binary mode
            key_file.write(key)  # write the generated key to file

generate_key()  # generate key at module load time if not present

# Load the encryption key

def load_key():  # define function to load the encryption key from file
    with open("key.key", "rb") as key_file:  # open key file in read-binary mode
        return key_file.read()  # return the key bytes

encryption_key = load_key()  # load the key into memory
cipher = Fernet(encryption_key)  # create a Fernet cipher object for encryption/decryption

# Initialize the database

def initialize_db():  # define function to set up the SQLite database
    connection = sqlite3.connect("passwords.db")  # connect to (or create) passwords.db
    cursor = connection.cursor()  # create a cursor for executing SQL
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            website TEXT NOT NULL,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)  # create credentials table if it doesn't exist
    connection.commit()  # commit the transaction
    connection.close()  # close the database connection

initialize_db()  # ensure the database is initialized at import time

# Database operations

def add_password_to_db(website, username, password):  # function to add a new credential
    encrypted_password = cipher.encrypt(password.encode())  # encrypt the plain password
    connection = sqlite3.connect("passwords.db")  # open database connection
    cursor = connection.cursor()  # get a cursor
    cursor.execute("""
        INSERT INTO credentials (website, username, password)
        VALUES (?, ?, ?)
    """, (website, username, encrypted_password))  # insert encrypted credential
    connection.commit()  # commit changes
    connection.close()  # close connection

def retrieve_password_from_db(website):  # function to retrieve stored credentials for a website
    connection = sqlite3.connect("passwords.db")  # open database connection
    cursor = connection.cursor()  # get cursor
    cursor.execute("""
        SELECT username, password FROM credentials
        WHERE website = ?
    """, (website,))  # query for matching website
    result = cursor.fetchone()  # fetch first matching row
    connection.close()  # close connection
    return result  # return (username, encrypted_password) or None

def delete_password_from_db(website):  # function to delete credentials for a website
    connection = sqlite3.connect("passwords.db")  # open database connection
    cursor = connection.cursor()  # get a cursor
    cursor.execute("""
        DELETE FROM credentials
        WHERE website = ?
    """, (website,))  # delete matching rows
    connection.commit()  # commit deletion
    connection.close()  # close connection

# GUI Functions

def add_password():  # GUI handler to add a password entry
    website = simpledialog.askstring("Add Password", "Enter website:")  # prompt for website
    username = simpledialog.askstring("Add Password", "Enter username:")  # prompt for username
    password = simpledialog.askstring("Add Password", "Enter password:")  # prompt for password
    
    if website and username and password:  # ensure all fields are provided
        add_password_to_db(website, username, password)  # store encrypted credential
        messagebox.showinfo("Success", f"Password for {website} added successfully!")  # inform user
    else:
        messagebox.showerror("Error", "All fields are required!")  # error if missing fields

def retrieve_password():  # GUI handler to retrieve
    website = simpledialog.askstring("Retrieve Password", "Enter:")  # prompt for website
    
    if website:
        result = retrieve_password_from_db(website)  # fetch stored credential
        if result:
            username, encrypted_password = result  # unpack result
            decrypted_password = cipher.decrypt(encrypted_password).decode()  # decrypt password
            messagebox.showinfo("Password Retrieved", f"Website: {website}\nUsername: {username}\nPassword: {decrypted_password}")  # display
        else:
            messagebox.showerror("Error", f"No credentials found for {website}!")  # not found
    else:
        messagebox.showerror("Error", "Website is required!")  # missing website input

def delete_password():  # GUI handler to delete a password entry
    website = simpledialog.askstring("Delete Password", "Enter website:")  # prompt for website
    
    if website:
        result = retrieve_password_from_db(website)  # check if entry exists
        if result:
            delete_password_from_db(website)  # delete entry
            messagebox.showinfo("Success", f"Credentials for {website} deleted.")  # inform user
        else:
            messagebox.showerror("Error", f"No credentials found for {website}!")  # not found
    else:
        messagebox.showerror("Error", "Website is required!")  # missing input

# Main Application

def main():  # entry point for the GUI application
    root = tk.Tk()  # create main window
    root.title("Password Manager")  # set window title
    root.geometry("300" + "x200")  # set window size

    tk.Label(root, text="Password Manager", font=("Helvetica", 16)).pack(pady=10)  # header label
    
    tk.Button(root, text="Add Password", width=20, command=add_password).pack(pady=5)  # add button
    tk.Button(root, text="Retrieve Password", width=20, command=retrieve_password).pack(pady=5)  # retrieve button
    tk.Button(root, text="Delete Password", width=20, command=delete_password).pack(pady=5)  # delete button
    tk.Button(root, text="Exit", width=20, command=root.quit).pack(pady=10)  # exit button
    
    root.mainloop()  # start event loop

if __name__ == "__main__":  # script execution guard
    main()  # launch the application