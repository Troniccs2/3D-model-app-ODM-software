import sqlite3
import bcrypt
import os
import datetime
from app.paths import DB_PATH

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
            raise

    def setup_database(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Insurers (
                Id INTEGER PRIMARY KEY,
                InsurerName TEXT NOT NULL UNIQUE,
                PasswordHash TEXT NOT NULL,
                IsDeleted INTEGER NOT NULL DEFAULT 0
            );
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Users (
                Id INTEGER PRIMARY KEY,
                Email TEXT NOT NULL UNIQUE,
                PasswordHash TEXT NOT NULL,
                InsurerId INTEGER NOT NULL,
                IsAdmin INTEGER NOT NULL DEFAULT 0,  
                IsDeleted INTEGER NOT NULL DEFAULT 0,
                Name TEXT,
                Surname TEXT,
                Insurance TEXT,
                ProfileImage BLOB,
                FOREIGN KEY (InsurerId) REFERENCES Insurers(Id)
            );
        ''')
        
        self.cursor.execute('PRAGMA table_info(Users);')
        columns = [column[1] for column in self.cursor.fetchall()]
        
        # Add missing profile columns
        if 'Name' not in columns:
            self.cursor.execute('ALTER TABLE Users ADD COLUMN Name TEXT;')
        if 'Surname' not in columns:
            self.cursor.execute('ALTER TABLE Users ADD COLUMN Surname TEXT;')
        if 'Insurance' not in columns:
            self.cursor.execute('ALTER TABLE Users ADD COLUMN Insurance TEXT;')
        if 'ProfileImage' not in columns:
            self.cursor.execute('ALTER TABLE Users ADD COLUMN ProfileImage BLOB;')
        
        # Check for and rename the old 'Username' column to 'Email'
        if 'Username' in columns:
             self.cursor.execute('ALTER TABLE Users RENAME COLUMN Username TO Email;')
        self.conn.commit()
        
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
        
        # --- NEW CODE: Add Description column if it doesn't exist ---
        self.cursor.execute('PRAGMA table_info(GlbFiles);')
        glb_columns = [column[1] for column in self.cursor.fetchall()]
        if 'Description' not in glb_columns:
            self.cursor.execute('ALTER TABLE GlbFiles ADD COLUMN Description TEXT;')
            print("DBManager: Added 'Description' column to GlbFiles table.")
        # --- END NEW CODE ---
        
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

    def create_user(self, email, password_hash, insurer_id):
        try:
            self.cursor.execute('''
                INSERT INTO Users (Email, PasswordHash, InsurerId)
                VALUES (?, ?, ?);
            ''', (email, password_hash, insurer_id))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            print("Error: Email already exists.")
            return False

    def get_user(self, email):
        self.cursor.execute('''
            SELECT Id, Email, PasswordHash, InsurerId, IsAdmin FROM Users
            WHERE Email = ?;
        ''', (email,))
        user_record = self.cursor.fetchone()
        
        if user_record:
            return {
                "id": user_record[0],
                "email": user_record[1],
                "password_hash": user_record[2],
                "insurer_id": user_record[3],
                "is_admin": bool(user_record[4]) 
            }
        return None

    def get_user_by_id(self, user_id):
        self.cursor.execute('''
            SELECT Id, Email, PasswordHash, IsAdmin, Name, Surname, Insurance FROM Users
            WHERE Id = ?;
        ''', (user_id,))
        user_record = self.cursor.fetchone()
        if user_record:
            return {
                "id": user_record[0],
                "email": user_record[1],
                "password": user_record[2],
                "is_admin": bool(user_record[3]),
                "name": user_record[4],
                "surname": user_record[5],
                "insurance_company": user_record[6]
            }
        return None

    def update_user_data(self, user_id, **kwargs):
        """
        Updates user data dynamically using keyword arguments.
        Example: update_user_data(user_id=1, password=new_hash, name="New Name")
        """
        if not kwargs:
            return False

        set_clauses = []
        values = []
        
        # Mapping from keyword args to database column names
        column_map = {
            'password': 'PasswordHash',
            'name': 'Name',
            'surname': 'Surname',
            'insurance_company': 'Insurance',
            'is_admin': 'IsAdmin',
            'profile_image': 'ProfileImage'
        }

        for key, value in kwargs.items():
            if key in column_map:
                set_clauses.append(f"{column_map[key]} = ?")
                values.append(value)
            
        if not set_clauses:
            return False

        sql = f"UPDATE Users SET {', '.join(set_clauses)} WHERE Id = ?;"
        values.append(user_id)
        
        try:
            self.cursor.execute(sql, tuple(values))
            self.conn.commit()
            print(f"Successfully updated user {user_id} data.")
            return True
        except sqlite3.Error as e:
            print(f"Error updating user data: {e}")
            return False
            
    # --- REVISED METHOD: Add a default description parameter ---
    def save_glb_file(self, user_id, name, glb_data, description=""):
        try:
            creation_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.cursor.execute('''
                INSERT INTO GlbFiles (Name, GlbFile, CreationDate, UserId, Description)
                VALUES (?, ?, ?, ?, ?);
            ''', (name, sqlite3.Binary(glb_data), creation_date, user_id, description))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error saving GLB file to database: {e}")
            return False
    # --- END REVISED METHOD ---

    def get_user_glb_files(self, user_id):
        self.cursor.execute('''
            SELECT Id, Name, CreationDate FROM GlbFiles
            WHERE UserId = ? AND IsDeleted = 0;
        ''', (user_id,))
        return self.cursor.fetchall()

    def get_glb_file_data(self, file_id):
        self.cursor.execute('''
            SELECT GlbFile FROM GlbFiles
            WHERE Id = ? AND IsDeleted = 0;
        ''', (file_id,))
        result = self.cursor.fetchone()
        if result:
            return result[0]
        return None

    # --- NEW METHOD: Get description by file ID ---
    def get_glb_file_description(self, file_id):
        """
        Retrieves the description for a specific GLB file.
        """
        self.cursor.execute('''
            SELECT Description FROM GlbFiles
            WHERE Id = ?;
        ''', (file_id,))
        result = self.cursor.fetchone()
        return result[0] if result else ""
    # --- END NEW METHOD ---

    # --- NEW METHOD: Update description by file ID ---
    def update_glb_file_description(self, file_id, description: str):
        """
        Updates the description for a specific GLB file.
        """
        try:
            self.cursor.execute('''
                UPDATE GlbFiles SET Description = ? WHERE Id = ?;
            ''', (description, file_id))
            self.conn.commit()
            print(f"DBManager: Updated description for model ID: {file_id}")
            return True
        except sqlite3.Error as e:
            print(f"DBManager: Error updating description for file {file_id}: {e}")
            return False
    # --- END NEW METHOD ---

    def delete_glb_file(self, file_id: int):
        """
        Performs a soft delete on a GLB file by setting its IsDeleted flag to 1.
        """
        try:
            self.cursor.execute("UPDATE GlbFiles SET IsDeleted = 1 WHERE Id = ?;", (file_id,))
            self.conn.commit()
            print(f"DBManager: Soft deleted model with ID: {file_id}")
            return True
        except sqlite3.Error as e:
            print(f"DBManager: Error soft deleting file with ID {file_id}: {e}")
            return False