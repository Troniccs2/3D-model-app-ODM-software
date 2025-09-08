import sqlite3
import bcrypt
import os

class DBManager:
    def __init__(self, db_name='app.db'):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.connect()
        self.setup_database()

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_name)
            self.cursor = self.conn.cursor()
            print("Database connection successful.")
        except sqlite3.Error as e:
            print(f"Database connection failed: {e}")
            raise # Re-raise the exception to be caught in main.py

    def setup_database(self):
        # Create Insurers table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Insurers (
                Id INTEGER PRIMARY KEY,
                InsurerName TEXT NOT NULL UNIQUE,
                PasswordHash TEXT NOT NULL,
                IsDeleted INTEGER NOT NULL DEFAULT 0
            );
        ''')

        # Create Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Users (
                Id INTEGER PRIMARY KEY,
                Username TEXT NOT NULL UNIQUE,
                PasswordHash TEXT NOT NULL,
                InsurerId INTEGER NOT NULL,
                IsDeleted INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (InsurerId) REFERENCES Insurers(Id)
            );
        ''')

        # Create GLB files table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS GlbFiles (
                Id INTEGER PRIMARY KEY,
                Name TEXT NOT NULL,
                GlbFile BLOB NOT NULL, 
                CreationDate TEXT,
                UserId INTEGER NOT NULL,
                IsDeleted INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (UserId) REFERENCES Users(Id)
            );
        ''')
        
        # Insert a default insurer for testing if it doesn't exist
        self.cursor.execute("SELECT COUNT(*) FROM Insurers")
        if self.cursor.fetchone()[0] == 0:
            default_password_hash = bcrypt.hashpw(b'password123', bcrypt.gensalt()).decode('utf-8')
            self.cursor.execute('''
                INSERT INTO Insurers (InsurerName, PasswordHash)
                VALUES (?, ?);
            ''', ('Default Insurer', default_password_hash))
        
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
            print("Database connection closed.")

    def create_user(self, username, password_hash, insurer_id):
        try:
            self.cursor.execute('''
                INSERT INTO Users (Username, PasswordHash, InsurerId)
                VALUES (?, ?, ?);
            ''', (username, password_hash, insurer_id))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            print("Error: Username already exists.")
            return False

    def get_user(self, username):
        self.cursor.execute('''
            SELECT Id, Username, PasswordHash, InsurerId FROM Users
            WHERE Username = ?;
        ''', (username,))
        user_record = self.cursor.fetchone()
        
        if user_record:
            return {
                "id": user_record[0],
                "username": user_record[1],
                "password_hash": user_record[2],
                "insurer_id": user_record[3]
            }
        return None