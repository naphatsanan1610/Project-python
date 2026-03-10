import customtkinter as ctk 
from tkinter import filedialog
from PIL import Image, ImageTk
from database import Database
import re
import os
import shutil
import uuid  # สำหรับตั้งชื่อไฟล์ภาพแบบไม่ซ้ำ

# 🔹 โฟลเดอร์เก็บรูป (แยกออกจาก images)
IMAGE_DIR = "profile"
os.makedirs(IMAGE_DIR, exist_ok=True)

class RegisterFrame(ctk.CTkFrame):
    def __init__(self, master, switch_to_login, db):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.switch_to_login = switch_to_login
        self.profile_image_path = None  # เก็บ path ของรูปที่เลือก

        # ===== พื้นหลัง =====
        try:
            bg_image = Image.open("images/nn.png")
            screen_width = master.winfo_screenwidth()
            screen_height = master.winfo_screenheight()
            bg_photo = ctk.CTkImage(bg_image, size=(screen_width, screen_height))
            bg_label = ctk.CTkLabel(self, image=bg_photo, text="")
            bg_label.image = bg_photo
            bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception as e:
            print("โหลดพื้นหลังไม่สำเร็จ:", e)

        # ===== ชื่อหน้า =====
        label = ctk.CTkLabel(self, text="สร้างบัญชีใหม่", font=("Arial",22,"bold"))
        label.pack(pady=(170,15))

        # ===== ช่องกรอกข้อมูล =====
        self.entry_phone = ctk.CTkEntry(self, placeholder_text="เบอร์มือถือ",  width=300, height=40)
        self.entry_phone.pack(pady=(5))
        self.entry_email = ctk.CTkEntry(self, placeholder_text="อีเมล", width=300, height=40)
        self.entry_email.pack(pady=5)
        self.entry_username = ctk.CTkEntry(self, placeholder_text="ชื่อผู้ใช้", width=300, height=40)
        self.entry_username.pack(pady=5)
        self.entry_password = ctk.CTkEntry(self, placeholder_text="รหัสผ่าน", show="*", width=300, height=40)
        self.entry_password.pack(pady=(5,2))

        # ===== ปุ่มตา show/hide password =====
        self.show_password = False
        self.eye_button = ctk.CTkButton(
            self,
            text="👁",
            width=40, height=30,
            fg_color="#FFFFFF",
            hover_color="#E0E0E0",
            command=self.toggle_password
        )
        self.eye_button.place(in_=self.entry_password, relx=1.0, x=-5, rely=0.5, anchor="e")

        # ===== ปุ่มอัพโหลดรูปโปรไฟล์ =====
        self.profile_preview = ctk.CTkLabel(self, text="ยังไม่ได้เลือกรูป", width=150, height=150, fg_color="#F0F0F0")
        self.profile_preview.pack(pady=(10,5))

        upload_btn = ctk.CTkButton(self, text="อัปโหลดรูปโปรไฟล์", width=200, height=35, command=self.upload_profile_image)
        upload_btn.pack(pady=(0,10))

        # ===== Label เงื่อนไขรหัสผ่าน =====
        password_rule_label = ctk.CTkLabel(
            self,
            text="รหัสผ่านต้องมีอย่างน้อย 8 ตัวอักษร, ตัวอักษร A-Z/a-z และตัวเลข 0-9",
            font=("Arial", 10),
            text_color="#141414"
        )
        password_rule_label.pack(pady=(0,5))

        # ===== ปุ่ม =====
        self.register_button = ctk.CTkButton(self, text="สมัครสมาชิก",
                                             fg_color="#1FA738", hover_color="#219150",
                                             width=250,height=38, command=self.register)
        self.register_button.pack(pady=(15,5))
        self.back_button = ctk.CTkButton(self, text="กลับไปเข้าสู่ระบบ",
                                         fg_color="#2185B8", hover_color="#5FB9D0",
                                         width=250,height=38, command=self.switch_to_login)
        self.back_button.pack(pady=5)

        # ===== Status =====
        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.pack(pady=5)

    # ===== ฟังก์ชัน show/hide password =====
    def toggle_password(self):
        if self.show_password:
            self.entry_password.configure(show="*")
            self.show_password = False
        else:
            self.entry_password.configure(show="")
            self.show_password = True

    # ===== ฟังก์ชันตรวจสอบรหัสผ่าน =====
    def is_valid_password(self, password):
        if len(password) < 8:
            return False
        if not re.search(r"[A-Za-z]", password):
            return False
        if not re.search(r"[0-9]", password):
            return False
        return True

    # ===== ฟังก์ชันอัปโหลดรูป =====
    def upload_profile_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")]
        )
        if file_path:
            # แสดงพรีวิว
            image = Image.open(file_path).resize((150,150))
            photo = ImageTk.PhotoImage(image)
            self.profile_preview.configure(image=photo, text="")
            self.profile_preview.image = photo

            # 🔹 คัดลอกไฟล์ไปเก็บในโฟลเดอร์ profile (อยู่นอก images)
            ext = os.path.splitext(file_path)[1]
            new_filename = f"{uuid.uuid4()}{ext}"
            dest_path = os.path.join(IMAGE_DIR, new_filename)
            shutil.copy(file_path, dest_path)
            self.profile_image_path = dest_path

    # ===== ฟังก์ชันสมัครสมาชิก =====
    def register(self):
        username = self.entry_username.get()
        email = self.entry_email.get()
        phone = self.entry_phone.get()
        password = self.entry_password.get()
        profile_image = self.profile_image_path or "images/default.png"  # ถ้าไม่ได้อัปโหลดรูป

        # ตรวจสอบข้อมูลครบถ้วน
        if not username or not email or not phone or not password:
            self.status_label.configure(text="กรุณากรอกข้อมูลให้ครบ", text_color="red")
            return

        # ตรวจสอบรหัสผ่าน
        if not self.is_valid_password(password):
            self.status_label.configure(
                text="รหัสผ่านไม่ถูกต้อง: ต้องมี 8 ตัวอักษร, ตัวอักษร A-Z/a-z และตัวเลข 0-9",
                text_color="red"
            )
            return

        # เพิ่มข้อมูลผู้ใช้ลงฐานข้อมูล
        success, message = self.db.add_user(
            username=username,
            email=email,
            phone=phone,
            password=password,
            role="customer",
            profile_image=profile_image
        )

        self.status_label.configure(text=message, text_color="#27AE60" if success else "red")

        if success:
            # รีเซ็ตฟอร์มหลังสมัครสำเร็จ
            self.entry_username.delete(0, "end")
            self.entry_email.delete(0, "end")
            self.entry_phone.delete(0, "end")
            self.entry_password.delete(0, "end")
            self.profile_preview.configure(image="", text="ยังไม่ได้เลือกรูป")
            self.profile_image_path = None