import pandas as pd

class LogsManager:
    def __init__(self, db):
        self.db = db

    def get_all_logs(self, limit=100):
        conn = self.db.get_connection()
        query = f"SELECT * FROM actions ORDER BY timestamp DESC LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def export_csv(self, file_path):
        conn = self.db.get_connection()
        df = pd.read_sql_query("SELECT * FROM actions", conn)
        df.to_csv(file_path, index=False)
        conn.close()

    def clear_logs(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM actions")
        conn.commit()
        conn.close()
