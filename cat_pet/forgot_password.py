import customtkinter as ctk
from database import Database
from PIL import Image, ImageTk
import re  # สำหรับตรวจสอบรหัสผ่าน

class ForgotPasswordFrame(ctk.CTkFrame):
    def __init__(self, master, switch_to_login, db):
        super().__init__(master, fg_color="transparent")  # Frame โปร่งใส
        self.db = db
        self.switch_to_login = switch_to_login

        # ===== พื้นหลัง =====
        try:
            bg_image = Image.open("images/nn.png")  # path ภาพพื้นหลังของคุณ
            screen_width = master.winfo_screenwidth()
            screen_height = master.winfo_screenheight()
            bg_photo = ctk.CTkImage(bg_image, size=(screen_width, screen_height))
            bg_label = ctk.CTkLabel(self, image=bg_photo, text="")
            bg_label.image = bg_photo
            bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception as e:
            print("โหลดพื้นหลังไม่สำเร็จ:", e)

        # ===== ชื่อหน้า =====
        label = ctk.CTkLabel(self, text="ลืมรหัสผ่าน", font=("Arial", 24, "bold"))
        label.pack(pady=(250,15))

        # ===== ช่องกรอกเบอร์โทร =====
        self.entry_phone = ctk.CTkEntry(self, placeholder_text="เบอร์มือถือ", width=300, height=40)
        self.entry_phone.pack(pady=5)

        # ===== ช่องกรอกรหัสผ่านใหม่ =====
        self.entry_new_password = ctk.CTkEntry(self, placeholder_text="รหัสผ่านใหม่", show="*", width=300, height=40)
        self.entry_new_password.pack(pady=5)

        # ===== ช่องยืนยันรหัสผ่านใหม่ =====
        self.entry_confirm_password = ctk.CTkEntry(self, placeholder_text="ยืนยันรหัสผ่านใหม่", show="*", width=300, height=40)
        self.entry_confirm_password.pack(pady=5)

        # ===== Label แจ้งเงื่อนไขรหัสผ่าน =====
        password_rule_label = ctk.CTkLabel(
            self,
            text="รหัสผ่านต้องมีอย่างน้อย 8 ตัวอักษร, มีทั้ง A-Z/a-z และตัวเลข 0-9",
            font=("Arial", 10),
            text_color="#EC3030"
        )
        password_rule_label.pack(pady=(0,5))

        # ===== ปุ่มตา show/hide password แยกแต่ละช่อง =====
        self.show_new_password = False
        self.show_confirm_password = False

        self.eye_button_new = ctk.CTkButton(
            self,
            text="👁",
            width=40, height=30,
            fg_color="#8A8989",
            hover_color="#A9A5A5",
            command=self.toggle_new_password
        )
        self.eye_button_new.place(in_=self.entry_new_password, relx=1.0, x=-5, rely=0.5, anchor="e")

        self.eye_button_confirm = ctk.CTkButton(
            self,
            text="👁",
            width=40, height=30,
            fg_color="#8A8989",
            hover_color="#A9A5A5",
            command=self.toggle_confirm_password
        )
        self.eye_button_confirm.place(in_=self.entry_confirm_password, relx=1.0, x=-5, rely=0.5, anchor="e")

        # ===== ปุ่มยืนยัน =====
        reset_btn = ctk.CTkButton(self, text="ตั้งรหัสผ่านใหม่", width=250, command=self.reset_password)
        reset_btn.pack(pady=(15,5))

        # ===== ปุ่มกลับไป login =====
        back_btn = ctk.CTkButton(self, text="กลับไปเข้าสู่ระบบ",
                                 width=250, fg_color="#888888", hover_color="#0C0A0A",
                                 command=self.switch_to_login)
        back_btn.pack(pady=5)

        # ===== Status =====
        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.pack(pady=5)

    # ===== toggle ช่อง new password =====
    def toggle_new_password(self):
        if self.show_new_password:
            self.entry_new_password.configure(show="*")
            self.show_new_password = False
        else:
            self.entry_new_password.configure(show="")
            self.show_new_password = True

    # ===== toggle ช่อง confirm password =====
    def toggle_confirm_password(self):
        if self.show_confirm_password:
            self.entry_confirm_password.configure(show="*")
            self.show_confirm_password = False
        else:
            self.entry_confirm_password.configure(show="")
            self.show_confirm_password = True

    # ===== ตรวจสอบรหัสผ่านตามเงื่อนไข =====
    def is_valid_password(self, password):
        if len(password) < 8:  # ต้องมีความยาว >= 8
            return False
        if not re.search(r"[A-Za-z]", password):  # ต้องมีตัวอักษร
            return False
        if not re.search(r"[0-9]", password):  # ต้องมีตัวเลข
            return False
        return True

    # ===== ฟังก์ชันเปลี่ยนรหัสผ่าน =====
    def reset_password(self):
        phone = self.entry_phone.get()
        new_password = self.entry_new_password.get()
        confirm_password = self.entry_confirm_password.get()

        # ตรวจสอบกรอกครบ
        if not phone or not new_password or not confirm_password:
            self.status_label.configure(text="กรุณากรอกข้อมูลให้ครบ", text_color="red")
            return

        # ตรวจสอบว่ารหัสผ่านใหม่ตรงกัน
        if new_password != confirm_password:
            self.status_label.configure(text="รหัสผ่านทั้งสองช่องไม่ตรงกัน", text_color="red")
            return

        # ตรวจสอบตามเงื่อนไขรหัสผ่าน
        if not self.is_valid_password(new_password):
            self.status_label.configure(
                text="รหัสผ่านไม่ถูกต้อง: ต้อง >=8 ตัวอักษร, มี A-Z/a-z และตัวเลข",
                text_color="red"
            )
            return

        # ตรวจสอบเบอร์โทรในฐานข้อมูล
        self.db.cursor.execute("SELECT username FROM users WHERE phone=?", (phone,))
        user = self.db.cursor.fetchone()

        if user:
            username = user[0]
            # อัพเดตรหัสผ่านใหม่
            self.db.cursor.execute("UPDATE users SET password=? WHERE username=?", (new_password, username))
            self.db.conn.commit()
            self.status_label.configure(text="ตั้งรหัสผ่านใหม่สำเร็จ!", text_color="#27AE60")
        else:
            self.status_label.configure(text="ไม่พบเบอร์โทรนี้ในระบบ", text_color="red")




