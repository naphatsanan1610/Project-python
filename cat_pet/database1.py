import sqlite3

class Database:
    def __init__(self, db_name="cat_restaurant.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.update_users_table()              # เพิ่มคอลัมน์ profile_image ถ้ายังไม่มี
        self.update_users_add_name_column()    # เพิ่มคอลัมน์ name ถ้ายังไม่มี
        self.add_default_admin()

    # ===================== CREATE TABLES =====================
    def create_tables(self):
        # Users
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                email TEXT,
                phone TEXT,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'customer'
            )
        """)

        # Products
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER DEFAULT 0,
                image TEXT,
                category TEXT,
                description TEXT,
                UNIQUE(name, category)
            )
        """)

        # Orders
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                username TEXT,
                customer_name TEXT,
                customer_phone TEXT,
                customer_address TEXT,
                total REAL,
                order_date TEXT,
                payment_status TEXT DEFAULT 'ยังไม่ชำระ'
            )
        """)

        # Order Items
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY,
                order_id INTEGER,
                product_id INTEGER,
                product_name TEXT,
                price REAL,
                quantity INTEGER,
                FOREIGN KEY(order_id) REFERENCES orders(id),
                FOREIGN KEY(product_id) REFERENCES products(id)
            )
        """)
        self.conn.commit()

    # ===================== UPDATE USERS TABLE =====================
    def update_users_table(self):
        """เพิ่มคอลัมน์ profile_image ถ้ายังไม่มี"""
        try:
            self.cursor.execute("PRAGMA table_info(users)")
            columns = [col[1] for col in self.cursor.fetchall()]
            if "profile_image" not in columns:
                self.cursor.execute("ALTER TABLE users ADD COLUMN profile_image TEXT DEFAULT 'images/default.png'")
                self.conn.commit()
                print("เพิ่มคอลัมน์ profile_image สำเร็จ ")
            else:
                print("คอลัมน์ profile_image มีอยู่แล้ว ")
        except Exception as e:
            print("เกิดข้อผิดพลาดในการเพิ่มคอลัมน์ profile_image:", e)

    def update_users_add_name_column(self):
        """ เพิ่มคอลัมน์ name ถ้ายังไม่มี"""
        try:
            self.cursor.execute("PRAGMA table_info(users)")
            columns = [col[1] for col in self.cursor.fetchall()]
            if "name" not in columns:
                self.cursor.execute("ALTER TABLE users ADD COLUMN name TEXT DEFAULT ''")
                self.conn.commit()
                print("เพิ่มคอลัมน์ name สำเร็จ ")
            else:
                print("คอลัมน์ name มีอยู่แล้ว ")
        except Exception as e:
            print("⚠️ เกิดข้อผิดพลาดในการเพิ่มคอลัมน์ name:", e)

    # ===================== USERS =====================
    def add_user(self, username, email, phone, password, role="customer", profile_image="images/default.png", name=""):
        try:
            self.cursor.execute(
                "INSERT INTO users (username, email, phone, password, role, profile_image, name) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (username, email, phone, password, role, profile_image, name)
            )
            self.conn.commit()
            return True, "สมัครสมาชิกสำเร็จ!"
        except sqlite3.IntegrityError:
            return False, "ชื่อผู้ใช้หรืออีเมลนี้ถูกใช้งานแล้ว"
        except Exception as e:
            return False, f"เกิดข้อผิดพลาด: {e}"

    def add_default_admin(self):
        try:
            self.cursor.execute(
                "INSERT INTO users (username, email, password, role, name) VALUES (?, ?, ?, ?, ?)",
                ("admin", "admin@example.com", "admin123", "admin", "Admin")
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass

    def get_user(self, username):
        """ดึงข้อมูลผู้ใช้ทั้งหมด"""
        self.cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        return self.cursor.fetchone()

    def update_user(self, username, email=None, phone=None, password=None, profile_image=None, name=None):
        """แก้ไขข้อมูลผู้ใช้ตามค่าที่ส่งมา"""
        user = self.get_user(username)
        if not user:
            return False, "ไม่พบผู้ใช้"

        # กำหนดค่าปัจจุบันถ้าไม่มีค่าใหม่
        new_email = email if email is not None else user[2]
        new_phone = phone if phone is not None else user[3]
        new_password = password if password is not None else user[4]
        new_profile_image = profile_image if profile_image is not None else user[6]
        new_name = name if name is not None else user[-1]

        self.cursor.execute("""
            UPDATE users
            SET email=?, phone=?, password=?, profile_image=?, name=?
            WHERE username=?
        """, (new_email, new_phone, new_password, new_profile_image, new_name, username))
        self.conn.commit()
        return True, "อัปเดตข้อมูลสำเร็จ!"

    # ===================== PRODUCTS =====================
    def add_product(self, name, price, stock=0, image="", category="", description=""):
        try:
            self.cursor.execute(
                "INSERT INTO products (name, price, stock, image, category, description) VALUES (?, ?, ?, ?, ?, ?)",
                (name, price, stock, image, category, description)
            )
            self.conn.commit()
            return True, "เพิ่มสินค้าสำเร็จ!"
        except sqlite3.IntegrityError:
            return False, "สินค้านี้มีอยู่แล้ว"

    def update_product(self, product_id, name, price, stock, image, category, description=""):
        self.cursor.execute(
            "UPDATE products SET name=?, price=?, stock=?, image=?, category=?, description=? WHERE id=?",
            (name, price, stock, image, category, description, product_id)
        )
        self.conn.commit()

    def delete_product(self, product_id):
        self.cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
        self.conn.commit()

    def get_all_products(self):
        self.cursor.execute("SELECT * FROM products")
        return self.cursor.fetchall()

    # ===================== ORDERS =====================
    def get_orders_by_user(self, username):
        self.cursor.execute("SELECT * FROM orders WHERE username=? ORDER BY order_date DESC", (username,))
        return self.cursor.fetchall()

    def get_order_items(self, order_id):
        self.cursor.execute("SELECT product_name, price, quantity FROM order_items WHERE order_id=?", (order_id,))
        return self.cursor.fetchall()

    def get_all_orders_with_items(self):
        self.cursor.execute("""
            SELECT 
                o.id, o.customer_name, o.customer_phone, o.customer_address,
                o.order_date, o.total, o.payment_status,
                GROUP_CONCAT(i.product_name || ' ฿' || i.price || ' x' || i.quantity, ', ') AS items
            FROM orders o
            LEFT JOIN order_items i ON o.id = i.order_id
            GROUP BY o.id
            ORDER BY o.order_date ASC
        """)
        return self.cursor.fetchall()

    # ===================== SALES REPORT =====================
    def get_sales_report_with_names(self, report_type="daily", day=None, month=None, year=None):
        query = ""
        params = []

        if report_type == "daily":
            query = """
                SELECT 
                    o.order_date,
                    o.customer_name,
                    GROUP_CONCAT(i.product_name || ' ฿' || i.price || ' x' || i.quantity, ', ') AS products,
                    o.total AS total_sales
                FROM orders o
                LEFT JOIN order_items i ON o.id = i.order_id
                WHERE strftime('%d', o.order_date)=? 
                  AND strftime('%m', o.order_date)=? 
                  AND strftime('%Y', o.order_date)=?
                GROUP BY o.id
                ORDER BY o.order_date DESC
            """
            params = [f"{int(day):02d}", f"{int(month):02d}", str(year)]

        elif report_type == "monthly":
            query = """
                SELECT 
                    o.order_date,
                    o.customer_name,
                    GROUP_CONCAT(i.product_name || ' ฿' || i.price || ' x' || i.quantity, ', ') AS products,
                    o.total AS total_sales
                FROM orders o
                LEFT JOIN order_items i ON o.id = i.order_id
                WHERE strftime('%m', o.order_date)=? 
                  AND strftime('%Y', o.order_date)=?
                GROUP BY o.id
                ORDER BY o.order_date DESC
            """
            params = [f"{int(month):02d}", str(year)]

        elif report_type == "yearly":
            query = """
                SELECT 
                    o.order_date,
                    o.customer_name,
                    GROUP_CONCAT(i.product_name || ' ฿' || i.price || ' x' || i.quantity, ', ') AS products,
                    o.total AS total_sales
                FROM orders o
                LEFT JOIN order_items i ON o.id = i.order_id
                WHERE strftime('%Y', o.order_date)=?
                GROUP BY o.id
                ORDER BY o.order_date ASC
            """
            params = [str(year)]

        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    # ===================== CLEAR ORDERS (optional) =====================
    def delete_all_orders(self):
        self.cursor.execute("DELETE FROM order_items")
        self.cursor.execute("DELETE FROM orders")
        self.conn.commit()

    # ===================== CLOSE CONNECTION =====================
    def close(self):
        self.conn.close()





