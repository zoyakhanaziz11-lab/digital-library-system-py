import tkinter as tk
from tkinter import messagebox
import mysql.connector
import datetime

# ----------- DATABASE CONNECTION -----------

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root123",   # Change to your password
        database="library_db"
    )

# ----------- ADD BOOK -----------

def add_book():
    title = title_entry.get()
    author = author_entry.get()
    quantity = quantity_entry.get()

    if title == "" or author == "" or quantity == "":
        messagebox.showerror("Error", "All fields required!")
        return

    conn = connect_db()
    cursor = conn.cursor()

    query = "INSERT INTO books (title, author, quantity) VALUES (%s, %s, %s)"
    cursor.execute(query, (title, author, quantity))
    conn.commit()

    cursor.close()
    conn.close()

    messagebox.showinfo("Success", "Book Added Successfully!")

# ----------- SEARCH BOOK -----------

def search_book():
    title = search_entry.get()

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books WHERE title = %s", (title,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result:
        messagebox.showinfo("Book Found",
                            f"ID: {result[0]}\nTitle: {result[1]}\nAuthor: {result[2]}\nQuantity: {result[3]}")
    else:
        messagebox.showerror("Error", "Book Not Found!")

# ----------- ISSUE BOOK -----------

def issue_book():
    book_id = issue_book_id_entry.get()
    student = student_entry.get()

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM books WHERE book_id = %s", (book_id,))
    book = cursor.fetchone()

    if book and book[0] > 0:
        issue_date = datetime.date.today()
        cursor.execute(
            "INSERT INTO issued_books (book_id, student_name, issue_date) VALUES (%s, %s, %s)",
            (book_id, student, issue_date)
        )
        cursor.execute("UPDATE books SET quantity = quantity - 1 WHERE book_id = %s", (book_id,))
        conn.commit()
        messagebox.showinfo("Success", "Book Issued Successfully!")
    else:
        messagebox.showerror("Error", "Book Not Available!")

    cursor.close()
    conn.close()

# ----------- RETURN BOOK -----------

def return_book():
    book_id = return_book_id_entry.get()

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT issue_date FROM issued_books WHERE book_id = %s", (book_id,))
    record = cursor.fetchone()

    if record:
        issue_date = record[0]
        today = datetime.date.today()
        days = (today - issue_date).days

        fine = 0
        if days > 7:
            fine = (days - 7) * 5

        cursor.execute("DELETE FROM issued_books WHERE book_id = %s", (book_id,))
        cursor.execute("UPDATE books SET quantity = quantity + 1 WHERE book_id = %s", (book_id,))
        conn.commit()

        messagebox.showinfo("Return Success", f"Book Returned!\nFine: ₹{fine}")
    else:
        messagebox.showerror("Error", "No Record Found!")

    cursor.close()
    conn.close()

# ----------- GUI -----------

root = tk.Tk()
root.title("Library Management System - MySQL")
root.geometry("600x600")
root.configure(bg="#E6F2FF")

tk.Label(root, text="📚 Digital Library System", font=("Arial", 18, "bold"), bg="#E6F2FF").pack(pady=10)

# Add Book
tk.Label(root, text="Add Book", bg="#E6F2FF").pack()
title_entry = tk.Entry(root)
title_entry.pack()
author_entry = tk.Entry(root)
author_entry.pack()
quantity_entry = tk.Entry(root)
quantity_entry.pack()
tk.Button(root, text="Add Book", command=add_book).pack(pady=5)

# Search Book
tk.Label(root, text="Search Book", bg="#E6F2FF").pack(pady=10)
search_entry = tk.Entry(root)
search_entry.pack()
tk.Button(root, text="Search", command=search_book).pack()

# Issue Book
tk.Label(root, text="Issue Book", bg="#E6F2FF").pack(pady=10)
issue_book_id_entry = tk.Entry(root)
issue_book_id_entry.pack()
student_entry = tk.Entry(root)
student_entry.pack()
tk.Button(root, text="Issue Book", command=issue_book).pack()

# Return Book
tk.Label(root, text="Return Book", bg="#E6F2FF").pack(pady=10)
return_book_id_entry = tk.Entry(root)
return_book_id_entry.pack()
tk.Button(root, text="Return Book", command=return_book).pack()

root.mainloop()
