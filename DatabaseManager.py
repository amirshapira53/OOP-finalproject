import sqlite3
from datetime import datetime
# מייבאים את המחלקות מהקבצים החדשים שיצרנו באותה תיקייה
from Income import Income
from Expense import Expense

class DatabaseManager:
    def __init__(self):
        self.db_name = 'budget.db'
        self.setup_db()

    #תשתית עם sqlite
    def setup_db(self):
        conn = sqlite3.connect(self.db_name)
        #מבצע את הפקודות שלנו בפועל בsqlite
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS transactions 
                          (id INTEGER PRIMARY KEY, type TEXT, amount REAL, date TEXT, category TEXT)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS settings 
                          (key TEXT PRIMARY KEY, value REAL)''')
        #שמירה וסגירת החיבור
        conn.commit()
        conn.close()

    def set_budget(self, amount):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("REPLACE INTO settings (key, value) VALUES ('budget', ?)", (amount,))
        conn.commit()
        conn.close()

    def get_budget(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key='budget'")
        #שולף ממסד הנתונים את השורה הראשונה שמכילה את התקציב
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 0.0

    def add_transaction(self, t_type, amount, category):
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        #השימוש בסימני השאלה נועד להגן על מסד הנתונים. הוא מונע התקפות SQL Injection על ידי הפרדת הנתונים מהפקודה עצמה.
        cursor.execute("INSERT INTO transactions (type, amount, date, category) VALUES (?, ?, ?, ?)",
                       (t_type, amount, date_str, category))
        conn.commit()
        conn.close()

    def get_all_transactions(self):
        transactions_list = []
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT id, type, amount, date, category FROM transactions")
        #להביא את כל השורות מהטבלה של העסקאות ולשמור אותן במשתנה rows
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            t_id, t_type, amount, date, category = row
            if t_type == 'Income':
                transactions_list.append(Income(t_id, amount, date, category))
            elif t_type == 'Expense':
                transactions_list.append(Expense(t_id, amount, date, category))

        return transactions_list

    def reset_data(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transactions")
        cursor.execute("DELETE FROM settings")
        conn.commit()
        conn.close()