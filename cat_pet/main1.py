import customtkinter as ctk  # ใช้ customtkinter ในการสร้าง GUI
from login import LoginFrame
from register import RegisterFrame
from forgot_password import ForgotPasswordFrame
from admin_login import AdminLoginFrame
from admin import AdminPanel
from database import Database
from category_page import CategoryFrame
from product import ProductFrame

# import ระบบสั่งซื้อ
from order_frame import OrderFrame
from order_receipt import OrderReceipt
from order_history import OrderHistoryFrame


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Kati Cat Food")
        self.resizable(True, True)
        self.state("zoomed")

        # เชื่อมต่อฐานข้อมูล
        self.db = Database()

        # เก็บ cart ทั้งแอป
        self.cart = []

        # เก็บผู้ใช้ปัจจุบัน
        self.current_user = None

        # เก็บ Frame ปัจจุบัน
        self.current_frame = None
        self.show_login()  # เริ่มต้นหน้าล็อกอิน

    # ฟังก์ชันสำหรับเปลี่ยนหน้า (เปลี่ยน Frame)
    def show_frame(self, frame_class, **kwargs):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame_class(self, **kwargs)
        self.current_frame.pack(fill="both", expand=True)

    # ---------- หน้าต่างต่างๆ ----------

    # หน้า Login
    def show_login(self):
        self.show_frame(
            LoginFrame,
            switch_to_register=self.show_register,
            switch_to_admin=self.show_admin,
            switch_to_category=self.show_category,
            switch_to_forgot_password=self.show_forgot_password,
            db=self.db,
        )

    # ตั้งผู้ใช้ปัจจุบัน
    def set_current_user(self, username):
        self.current_user = username

    # หน้า Register
    def show_register(self):
        self.show_frame(
            RegisterFrame,
            switch_to_login=self.show_login,
            db=self.db
        )

    # หน้า Forgot Password
    def show_forgot_password(self):
        self.show_frame(
            ForgotPasswordFrame,
            switch_to_login=self.show_login,
            db=self.db
        )

    # หน้า Admin Login
    def show_admin_login(self):
        self.show_frame(
            AdminLoginFrame,
            switch_to_admin_panel=self.show_admin_panel,
            switch_to_login=self.show_login,
            db=self.db
        )

    # หน้า Admin Panel
    def show_admin_panel(self):
        self.show_frame(AdminPanel, switch_to_login=self.show_login, db=self.db)

    # เวลาเรียก show_admin จะไปหน้า Admin Login
    def show_admin(self):
        self.show_admin_login()

    # หน้า Category (หมวดหมู่สินค้า)
    def show_category(self):
        if not self.current_user:
            ctk.CTkMessagebox.show_info("แจ้งเตือน", "กรุณาล็อกอินก่อนดูหมวดหมู่")
            return

        self.show_frame(
            CategoryFrame,
            switch_to_login=self.show_login,
            switch_to_product=self.show_product,
            current_user=self.current_user,
            db=self.db
        )

    # หน้า Product (สินค้าในหมวดหมู่)
    def show_product(self, category_name):
        self.show_frame(
            ProductFrame,
            db=self.db,
            category=category_name,
            cart=self.cart,
            switch_to_category=self.show_category,
            switch_to_login=self.show_login
        )

    # หน้า OrderHistory
    def show_order_history(self):
        if not self.current_user:
            ctk.CTkMessagebox.show_info("แจ้งเตือน", "กรุณาล็อกอินก่อนดูประวัติ")
            return
        self.show_frame(
            OrderHistoryFrame,
            db=self.db,
            username=self.current_user
        )

    # หน้า OrderFrame (หน้าสั่งซื้อ)
    def show_order(self, cart_items):
        if not self.current_user:
            ctk.CTkMessagebox.show_info("แจ้งเตือน", "กรุณาล็อกอินก่อนสั่งซื้อ")
            return
        self.show_frame(
            OrderFrame,
            db=self.db,
            cart=cart_items,
            username=self.current_user
        )

    # เวลากดปิดหน้าต่าง -> ปิด Database ก่อน
    def on_closing(self):
        self.db.close()
        self.destroy()


# ------------------- ส่วนรันโปรแกรม -------------------
if __name__ == "__main__":
    ctk.set_appearance_mode("light")       # ธีมสี
    ctk.set_default_color_theme("blue")    # ธีมปุ่มสีฟ้า

    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


