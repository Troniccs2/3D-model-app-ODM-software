import sqlite3
import bcrypt
import os
import datetime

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
                Name TEXT,                       -- NEW PROFILE FIELD
                Surname TEXT,                    -- NEW PROFILE FIELD
                Insurance TEXT,                  -- NEW PROFILE FIELD
                ProfileImage BLOB,               -- NEW PROFILE FIELD (for image data)
                FOREIGN KEY (InsurerId) REFERENCES Insurers(Id)
            );
        ''')

        # Logic to add new columns if they don't exist
        self.cursor.execute('PRAGMA table_info(Users);')
        columns = [column[1] for column in self.cursor.fetchall()]
        
        # Add missing profile columns (Name, Surname, Insurance, ProfileImage)
        missing_columns = {
            'Name': 'ALTER TABLE Users ADD COLUMN Name TEXT;',
            'Surname': 'ALTER TABLE Users ADD COLUMN Surname TEXT;',
            'Insurance': 'ALTER TABLE Users ADD COLUMN Insurance TEXT;',
            'ProfileImage': 'ALTER TABLE Users ADD COLUMN ProfileImage BLOB;',
            'Email': 'ALTER TABLE Users RENAME COLUMN Username TO Email;'
        }
        
        for col, alter_sql in missing_columns.items():
            if col not in columns:
                try:
                    self.cursor.execute(alter_sql)
                    self.conn.commit()
                except sqlite3.OperationalError:
                    pass # Ignore if RENAME fails because Username didn't exist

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
        # UPDATED: Select all profile fields
        self.cursor.execute('''
            SELECT Id, Email, PasswordHash, InsurerId, IsAdmin, Name, Surname, Insurance, ProfileImage FROM Users
            WHERE Id = ?;
        ''', (user_id,))
        user_record = self.cursor.fetchone()
        if user_record:
            return {
                "id": user_record[0],
                "email": user_record[1],
                "password_hash": user_record[2],
                "insurer_id": user_record[3],
                "is_admin": bool(user_record[4]),
                "name": user_record[5],           # NEW
                "surname": user_record[6],        # NEW
                "insurance": user_record[7],      # NEW
                "profile_image": user_record[8]   # NEW
            }
        return None

    def update_user_profile(self, user_id, name, surname, insurance):
        """Updates the non-sensitive profile fields of a user."""
        try:
            self.cursor.execute('''
                UPDATE Users SET Name = ?, Surname = ?, Insurance = ? WHERE Id = ?;
            ''', (name, surname, insurance, user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating profile: {e}")
            return False

    def save_profile_image(self, user_id, image_data):
        """Saves the profile image BLOB data to the Users table."""
        try:
            # Use sqlite3.Binary to correctly store the image data as a BLOB
            self.cursor.execute('''
                UPDATE Users SET ProfileImage = ? WHERE Id = ?;
            ''', (sqlite3.Binary(image_data), user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error saving profile image: {e}")
            return False

    def set_user_admin_status(self, user_id, is_admin):
        """Sets or revokes admin status for a user."""
        try:
            self.cursor.execute('''
                UPDATE Users SET IsAdmin = ? WHERE Id = ?;
            ''', (1 if is_admin else 0, user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating admin status: {e}")
            return False

    def save_glb_file(self, user_id, name, glb_data):
        try:
            creation_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.cursor.execute('''
                INSERT INTO GlbFiles (Name, GlbFile, CreationDate, UserId)
                VALUES (?, ?, ?, ?);
            ''', (name, sqlite3.Binary(glb_data), creation_date, user_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error saving GLB file to database: {e}")
            return False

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