import json
import os

class ProfileManager:
    def __init__(self, db, profiles_dir="profiles"):
        self.db = db
        self.profiles_dir = profiles_dir
        if not os.path.exists(self.profiles_dir):
            os.makedirs(self.profiles_dir)

    def save_profile(self, name, data):
        json_data = json.dumps(data)
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO profiles (profile_name, json_data, created_at, updated_at)
            VALUES (?, ?, datetime('now'), datetime('now'))
            ON CONFLICT(profile_name) DO UPDATE SET json_data=?, updated_at=datetime('now')
        ''', (name, json_data, json_data))
        conn.commit()
        conn.close()
        
        # Also save to file for export
        file_path = os.path.join(self.profiles_dir, f"{name}.json")
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=4)

    def load_profiles(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT profile_name, json_data FROM profiles")
        rows = cursor.fetchall()
        conn.close()
        return {row[0]: json.loads(row[1]) for row in rows}

    def delete_profile(self, name):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM profiles WHERE profile_name=?", (name,))
        conn.commit()
        conn.close()
        file_path = os.path.join(self.profiles_dir, f"{name}.json")
        if os.path.exists(file_path):
            os.remove(file_path)
