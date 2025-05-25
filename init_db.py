import sqlite3

def create_database():
    # Connect to SQLite database (creates file if it doesn't exist)
    conn = sqlite3.connect('livejobsbot.db', check_same_thread=False)
    cursor = conn.cursor()

    # Create users table to track user info and form submission status
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        first_name TEXT NOT NULL,
        form_submitted BOOLEAN DEFAULT 0,
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    conn.commit()
    print("Database and users table created successfully.")
    
    # Closing connection explicitly for clean resource management
    conn.close()

if __name__ == "__main__":
    create_database()
