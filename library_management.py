import csv
import os
from datetime import datetime

# -------------------- FILES --------------------
BOOKS_FILE = "books.csv"
MEMBERS_FILE = "members.csv"
ISSUED_FILE = "issued_books.csv"

# -------------------- CSV SETUP --------------------
def create_file_if_missing(filename, headers):
    """Create a CSV file with headers if it does not already exist."""
    if not os.path.exists(filename):
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(headers)

def setup_files():
    create_file_if_missing(BOOKS_FILE, ["book_id", "title", "author", "category", "quantity"])
    create_file_if_missing(MEMBERS_FILE, ["member_id", "name", "phone"])
    create_file_if_missing(ISSUED_FILE, ["issue_id", "book_id", "member_id", "issue_date", "status"])

# -------------------- CSV HELPERS --------------------
def read_csv(filename):
    with open(filename, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))

def write_csv(filename, headers, rows):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

def next_id(rows, key, prefix):
    """Generate IDs such as B001, M001, and I001."""
    numbers = []
    for row in rows:
        value = row.get(key, "")
        if value.startswith(prefix):
            try:
                numbers.append(int(value[len(prefix):]))
            except ValueError:
                pass
    return f"{prefix}{max(numbers, default=0) + 1:03d}"

# -------------------- DISPLAY FUNCTIONS --------------------
def show_books():
    books = read_csv(BOOKS_FILE)
    if not books:
        print("\nNo books found.")
        return

    print("\n" + "-" * 78)
    print(f"{'ID':<8}{'TITLE':<25}{'AUTHOR':<20}{'CATEGORY':<15}{'QTY':<5}")
    print("-" * 78)
    for book in books:  # loop
        print(f"{book['book_id']:<8}{book['title'][:23]:<25}"
              f"{book['author'][:18]:<20}{book['category'][:13]:<15}{book['quantity']:<5}")
    print("-" * 78)

def show_members():
    members = read_csv(MEMBERS_FILE)
    if not members:
        print("\nNo members registered.")
        return

    print("\n--- Registered Members ---")
    for member in members:
        print(f"{member['member_id']} | {member['name']} | {member['phone']}")

# -------------------- BOOK FUNCTIONS --------------------
def add_book():
    books = read_csv(BOOKS_FILE)
    title = input("Enter book title: ").strip()
    author = input("Enter author name: ").strip()
    category = input("Enter category: ").strip()

    if not title or not author or not category:
        print("All fields are required.")
        return

    try:
        quantity = int(input("Enter quantity: "))
        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return
    except ValueError:
        print("Please enter a valid whole number for quantity.")
        return

    book_id = next_id(books, "book_id", "B")
    books.append({
        "book_id": book_id,
        "title": title,
        "author": author,
        "category": category,
        "quantity": str(quantity)
    })
    write_csv(BOOKS_FILE, ["book_id", "title", "author", "category", "quantity"], books)
    print(f"Book added successfully! Book ID: {book_id}")

def search_book():
    books = read_csv(BOOKS_FILE)
    keyword = input("Enter book title, author, or category to search: ").strip().lower()
    matches = []

    for book in books:
        # Nested condition: check multiple fields for a match.
        if keyword:
            if (keyword in book["title"].lower()
                or keyword in book["author"].lower()
                or keyword in book["category"].lower()):
                matches.append(book)

    if matches:
        print("\nSearch Results:")
        for book in matches:
            print(f"{book['book_id']} | {book['title']} | {book['author']} "
                  f"| {book['category']} | Available: {book['quantity']}")
    else:
        print("No matching book found.")

def update_book():
    books = read_csv(BOOKS_FILE)
    book_id = input("Enter Book ID to update: ").strip().upper()
    found = False

    for book in books:
        if book["book_id"].upper() == book_id:
            found = True
            print("Leave a field blank to keep its current value.")
            new_title = input(f"Title [{book['title']}]: ").strip()
            new_author = input(f"Author [{book['author']}]: ").strip()
            new_category = input(f"Category [{book['category']}]: ").strip()
            new_quantity = input(f"Quantity [{book['quantity']}]: ").strip()

            if new_title:
                book["title"] = new_title
            if new_author:
                book["author"] = new_author
            if new_category:
                book["category"] = new_category
            if new_quantity:
                try:
                    quantity = int(new_quantity)
                    if quantity < 0:
                        print("Quantity cannot be negative. Keeping old quantity.")
                    else:
                        book["quantity"] = str(quantity)
                except ValueError:
                    print("Invalid quantity. Keeping old quantity.")

            write_csv(BOOKS_FILE, ["book_id", "title", "author", "category", "quantity"], books)
            print("Book updated successfully.")
            break

    if not found:
        print("Book ID not found.")

def delete_book():
    books = read_csv(BOOKS_FILE)
    issued = read_csv(ISSUED_FILE)
    book_id = input("Enter Book ID to delete: ").strip().upper()

    # Do not delete a book while it has an active issue record.
    active_issue = False
    for record in issued:
        if record["book_id"].upper() == book_id and record["status"] == "Issued":
            active_issue = True
            break

    if active_issue:
        print("This book has an active issue record. Return it before deleting.")
        return

    updated_books = [book for book in books if book["book_id"].upper() != book_id]
    if len(updated_books) == len(books):
        print("Book ID not found.")
    else:
        write_csv(BOOKS_FILE, ["book_id", "title", "author", "category", "quantity"], updated_books)
        print("Book deleted successfully.")

# -------------------- MEMBER FUNCTIONS --------------------
def add_member():
    members = read_csv(MEMBERS_FILE)
    name = input("Enter member name: ").strip()
    phone = input("Enter phone number: ").strip()

    if not name or not phone:
        print("Name and phone number are required.")
        return
    if not phone.isdigit() or len(phone) < 10:
        print("Enter a valid phone number (at least 10 digits).")
        return

    member_id = next_id(members, "member_id", "M")
    members.append({"member_id": member_id, "name": name, "phone": phone})
    write_csv(MEMBERS_FILE, ["member_id", "name", "phone"], members)
    print(f"Member registered successfully! Member ID: {member_id}")

# -------------------- ISSUE / RETURN FUNCTIONS --------------------
def issue_book():
    books = read_csv(BOOKS_FILE)
    members = read_csv(MEMBERS_FILE)
    issued = read_csv(ISSUED_FILE)

    book_id = input("Enter Book ID: ").strip().upper()
    member_id = input("Enter Member ID: ").strip().upper()

    selected_book = None
    selected_member = None

    for book in books:
        if book["book_id"].upper() == book_id:
            selected_book = book
            break

    for member in members:
        if member["member_id"].upper() == member_id:
            selected_member = member
            break

    if selected_book is None:
        print("Book not found.")
    else:
        if selected_member is None:  # nested condition
            print("Member not found.")
        else:
            if int(selected_book["quantity"]) <= 0:
                print("This book is currently out of stock.")
            else:
                # Prevent the same member from issuing the same book twice while active.
                already_issued = False
                for record in issued:
                    if (record["book_id"] == book_id
                        and record["member_id"] == member_id
                        and record["status"] == "Issued"):
                        already_issued = True
                        break

                if already_issued:
                    print("This member already has this book issued.")
                else:
                    selected_book["quantity"] = str(int(selected_book["quantity"]) - 1)
                    issue_id = next_id(issued, "issue_id", "I")
                    issued.append({
                        "issue_id": issue_id,
                        "book_id": book_id,
                        "member_id": member_id,
                        "issue_date": datetime.now().strftime("%Y-%m-%d"),
                        "status": "Issued"
                    })
                    write_csv(BOOKS_FILE, ["book_id", "title", "author", "category", "quantity"], books)
                    write_csv(ISSUED_FILE, ["issue_id", "book_id", "member_id", "issue_date", "status"], issued)
                    print(f"Book issued successfully! Issue ID: {issue_id}")

def return_book():
    issued = read_csv(ISSUED_FILE)
    books = read_csv(BOOKS_FILE)
    issue_id = input("Enter Issue ID: ").strip().upper()
    found_record = None

    for record in issued:
        if record["issue_id"].upper() == issue_id and record["status"] == "Issued":
            found_record = record
            break

    if found_record is None:
        print("Active issue record not found.")
        return

    for book in books:
        if book["book_id"] == found_record["book_id"]:
            book["quantity"] = str(int(book["quantity"]) + 1)
            break

    found_record["status"] = "Returned"
    write_csv(BOOKS_FILE, ["book_id", "title", "author", "category", "quantity"], books)
    write_csv(ISSUED_FILE, ["issue_id", "book_id", "member_id", "issue_date", "status"], issued)
    print("Book returned successfully.")

def show_issued_books():
    issued = read_csv(ISSUED_FILE)
    active_records = [record for record in issued if record["status"] == "Issued"]

    if not active_records:
        print("\nNo books are currently issued.")
        return

    print("\n--- Currently Issued Books ---")
    for record in active_records:
        print(f"Issue ID: {record['issue_id']} | Book ID: {record['book_id']} "
              f"| Member ID: {record['member_id']} | Date: {record['issue_date']}")

# -------------------- MAIN MENU --------------------
def main():
    setup_files()
    while True:  # main menu loop
        print("\n========== LIBRARY MANAGEMENT SYSTEM ==========")
        print("1. Add Book")
        print("2. View All Books")
        print("3. Search Book")
        print("4. Update Book")
        print("5. Delete Book")
        print("6. Register Member")
        print("7. View Members")
        print("8. Issue Book")
        print("9. Return Book")
        print("10. View Issued Books")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_book()
        elif choice == "2":
            show_books()
        elif choice == "3":
            search_book()
        elif choice == "4":
            update_book()
        elif choice == "5":
            delete_book()
        elif choice == "6":
            add_member()
        elif choice == "7":
            show_members()
        elif choice == "8":
            issue_book()
        elif choice == "9":
            return_book()
        elif choice == "10":
            show_issued_books()
        elif choice == "0":
            print("Thank you for using Library Management System. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number from 0 to 10.")

if __name__ == "__main__":
    main()
