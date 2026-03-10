import customtkinter as ctk
from PIL import Image

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, switch_to_register, switch_to_admin, switch_to_category, switch_to_forgot_password, db):
        super().__init__(master, fg_color="transparent")
        self.master = master  # ใช้เรียก current_user
        self.db = db
        self.switch_to_register = switch_to_register
        self.switch_to_admin = switch_to_admin
        self.switch_to_category = switch_to_category
        self.switch_to_forgot_password = switch_to_forgot_password

        # ===== พื้นหลัง =====
        try:
            bg_image = Image.open("images/nn.png")
            screen_width = master.winfo_screenwidth()
            screen_height = master.winfo_screenheight()
            bg_photo = ctk.CTkImage(bg_image, size=(screen_width, screen_height))
            bg_label = ctk.CTkLabel(self, image=bg_photo, text="", fg_color="transparent")
            bg_label.image = bg_photo
            bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception as e:
            print("โหลดพื้นหลังไม่สำเร็จ:", e)

        # ===== Title =====
        title_label = ctk.CTkLabel(
            self, text="ยินดีต้อนรับสู่ Kati Cat Food",
            font=("Arial", 20, "bold"),
            text_color="#144B81",
            fg_color="transparent"
        )
        title_label.pack(pady=(250, 15))

        # ===== ช่องกรอกข้อมูล =====
        self.entry_username = ctk.CTkEntry(self, placeholder_text="ชื่อผู้ใช้", width=250, height=40, fg_color="white")
        self.entry_username.pack(pady=5)
        self.entry_password = ctk.CTkEntry(self, placeholder_text="รหัสผ่าน", width=250, height=40, show="*", fg_color="white")
        self.entry_password.pack(pady=5)

        # ===== ปุ่ม show/hide รหัสผ่าน =====
        self.show_password = False
        def toggle_password():
            if self.show_password:
                self.entry_password.configure(show="*")
                self.show_password = False
            else:
                self.entry_password.configure(show="")
                self.show_password = True

        self.eye_button = ctk.CTkButton(
            self, text="👁", width=40, height=30,
            fg_color="#626161", hover_color="#A9A5A5",
            command=toggle_password
        )
        self.eye_button.place(in_=self.entry_password, relx=1.0, x=-5, rely=0.5, anchor="e")

        # ===== ปุ่มต่างๆ =====
        login_btn = ctk.CTkButton(self, text="เข้าสู่ระบบ", width=250, height=38, fg_color="#3887D6", hover_color="#2C6CB8",
                                  command=self.login)
        login_btn.pack(pady=(15,5))

        register_btn = ctk.CTkButton(self, text="ยังไม่มีบัญชี สมัครสมาชิก", width=250, height=38,
                                     fg_color="#D54F40", hover_color="#CC4233",
                                     command=self.switch_to_register)
        register_btn.pack(pady=5)

        admin_btn = ctk.CTkButton(self, text="Admin", width=250, height=38,
                                  fg_color="#1da664", hover_color="#3cbf66",
                                  command=self.switch_to_admin)
        admin_btn.pack(pady=(5,10))

        forgot_password_btn = ctk.CTkButton(self, text="ลืมรหัสผ่าน", width=250, height=38,
                                            fg_color="#da6ba6", hover_color="#a23b72",
                                            command=self.switch_to_forgot_password)
        forgot_password_btn.pack(pady=(5,10))

        # ===== Status =====
        self.status_label = ctk.CTkLabel(self, text="", fg_color="transparent")
        self.status_label.pack(pady=5)

    # ===== ฟังก์ชันล็อกอิน =====
    def login(self):
        username = self.entry_username.get()
        password = self.entry_password.get()

        if not username or not password:
            self.status_label.configure(text="กรุณากรอกข้อมูลให้ครบ", text_color="red")
            return

        # ตรวจสอบฐานข้อมูล
        self.db.cursor.execute(
            "SELECT role FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = self.db.cursor.fetchone()
        if user:
            role = user[0]
            self.master.current_user = username  # ตั้งผู้ใช้ปัจจุบัน

            self.status_label.configure(text="เข้าสู่ระบบสำเร็จ!", text_color="#27AE60")
            if role == "admin":
                self.switch_to_admin()
            else:
                self.switch_to_category()  # user ปกติ → CategoryFrame
        else:
            self.status_label.configure(text="ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง", text_color="red")
