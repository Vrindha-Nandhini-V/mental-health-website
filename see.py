import sqlite3

def check_journal_entries():
    conn = sqlite3.connect('users.db')  # Ensure the correct database file is used
    cursor = conn.cursor()
    
    # Query to fetch all entries
    cursor.execute('SELECT * FROM journal_entries')
    rows = cursor.fetchall()
    conn.close()

    # Display the fetched rows
    if rows:
        for row in rows:
            print(row)
    else:
        print("No entries found in the journal_entries table.")

check_journal_entries()