import sqlite3

class database:
    def __init__(self, db_name="bot_data.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        # جدول لحفظ حسابات المستخدمين (الجلسات)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_string TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                user_telegram_id INTEGER NOT NULL,
                added_members_count INTEGER DEFAULT 0 -- New column
            )
        """)
        # جدول للمستخدمين المصرح لهم باستخدام البوت
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS authorized_users (
                user_telegram_id INTEGER PRIMARY KEY,
                password TEXT NOT NULL,
                is_banned INTEGER DEFAULT 0, -- 0 غير محظور، 1 محظور
                username TEXT -- اسم المستخدم (اختياري، لراحة المالك)
            )
        """)
        self.conn.commit()

    def AddAcount(self, session_string, phone_number, user_telegram_id):
        self.cursor.execute("INSERT INTO accounts (session_string, phone_number, user_telegram_id, added_members_count) VALUES (?, ?, ?, 0)",
                            (session_string, phone_number, user_telegram_id))
        self.conn.commit()

    def accounts(self, user_telegram_id):
        # الحصول على عدد الحسابات لمستخدم معين
        self.cursor.execute("SELECT COUNT(*) FROM accounts WHERE user_telegram_id = ?", (user_telegram_id,))
        return self.cursor.fetchone()[0]

    def add_authorized_user(self, user_telegram_id, password, username=None):
        try:
            self.cursor.execute("INSERT OR REPLACE INTO authorized_users (user_telegram_id, password, username) VALUES (?, ?, ?)",
                                (user_telegram_id, password, username))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error adding authorized user: {e}")
            return False

    def get_user_password(self, user_telegram_id):
        self.cursor.execute("SELECT password FROM authorized_users WHERE user_telegram_id = ?", (user_telegram_id,))
        result = self.cursor.fetchone()
        return result[0] if result else None

    def is_user_authorized(self, user_telegram_id):
        self.cursor.execute("SELECT 1 FROM authorized_users WHERE user_telegram_id = ?", (user_telegram_id,))
        return self.cursor.fetchone() is not None

    def ban_user(self, user_telegram_id):
        self.cursor.execute("UPDATE authorized_users SET is_banned = 1 WHERE user_telegram_id = ?", (user_telegram_id,))
        self.conn.commit()

    def unban_user(self, user_telegram_id):
        self.cursor.execute("UPDATE authorized_users SET is_banned = 0 WHERE user_telegram_id = ?", (user_telegram_id,))
        self.conn.commit()

    def is_user_banned(self, user_telegram_id):
        self.cursor.execute("SELECT is_banned FROM authorized_users WHERE user_telegram_id = ?", (user_telegram_id,))
        result = self.cursor.fetchone()
        return result[0] == 1 if result else False

    def delete_user_data(self, user_telegram_id):
        # حذف بيانات المستخدم من جدول الحسابات
        self.cursor.execute("DELETE FROM accounts WHERE user_telegram_id = ?", (user_telegram_id,))
        # حذف المستخدم من جدول المصرح لهم
        self.cursor.execute("DELETE FROM authorized_users WHERE user_telegram_id = ?", (user_telegram_id,))
        self.conn.commit()

    def get_all_authorized_users(self):
        self.cursor.execute("SELECT user_telegram_id, username, is_banned FROM authorized_users")
        return self.cursor.fetchall()

    def get_all_session_strings(self):
        """
        تسترجع جميع سلاسل الجلسات (session strings) من جدول accounts.
        هذه الوظيفة ضرورية للباك إند (app.py) للوصول إلى الحسابات.
        """
        self.cursor.execute("SELECT session_string FROM accounts")
        # ترجع قائمة بسلاسل الجلسات
        return [row[0] for row in self.cursor.fetchall()]

    def get_accounts_by_user_id(self, user_telegram_id):
        """
        تسترجع معرفات وأرقام هواتف وعدد الأعضاء المضافين لجميع الحسابات المسجلة لمستخدم معين.
        تستخدم لعرض قائمة الحسابات التي يمكن حذفها ولعرض حالة الحسابات.
        """
        self.cursor.execute("SELECT id, phone_number, added_members_count FROM accounts WHERE user_telegram_id = ?", (user_telegram_id,))
        return self.cursor.fetchall() # ستعيد قائمة من tuple (id, phone_number, added_members_count)

    def delete_account_by_id(self, account_id):
        """
        تحذف حسابًا معينًا من جدول accounts بناءً على معرف الحساب (id).
        """
        self.cursor.execute("DELETE FROM accounts WHERE id = ?", (account_id,))
        self.conn.commit()
    
    def get_session_string_and_id(self):
        """
        Retrieves all session strings along with their account IDs and phone numbers.
        This is needed for the backend to link sessions to their database entries
        and update counts.
        """
        self.cursor.execute("SELECT id, session_string, phone_number FROM accounts")
        return self.cursor.fetchall() # Returns a list of (id, session_string, phone_number)

    def update_added_members_count(self, account_id, count_to_add=1):
        """
        Increments the added_members_count for a specific account.
        """
        self.cursor.execute("UPDATE accounts SET added_members_count = added_members_count + ? WHERE id = ?", (count_to_add, account_id))
        self.conn.commit()

    def reset_added_members_count(self, account_id):
        """
        Resets the added_members_count for a specific account.
        """
        self.cursor.execute("UPDATE accounts SET added_members_count = 0 WHERE id = ?", (account_id,))
        self.conn.commit()

    def get_account_details_by_id(self, account_id):
        """
        Retrieves full details for a single account by its ID, including user_telegram_id.
        """
        self.cursor.execute("SELECT id, session_string, phone_number, user_telegram_id, added_members_count FROM accounts WHERE id = ?", (account_id,))
        return self.cursor.fetchone()