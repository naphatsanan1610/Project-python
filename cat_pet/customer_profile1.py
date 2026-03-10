import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os

class CustomerProfile(ctk.CTkFrame):
    def __init__(self, master, db, username, switch_to_category, bg_image_path="images/profile.png"):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.username = username
        self.switch_to_category = switch_to_category
        self.profile_image_path = None

        # ===== โหลดภาพพื้นหลัง =====
        try:
            bg_image = Image.open(bg_image_path)
            bg_image = bg_image.resize((master.winfo_width(), master.winfo_height()))
            self.tk_bg_image = ImageTk.PhotoImage(bg_image)
            self.bg_label = ctk.CTkLabel(self, image=self.tk_bg_image, text="")
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception as e:
            print("โหลดภาพพื้นหลังไม่สำเร็จ:", e)

        # ===== โหลดข้อมูลผู้ใช้จากฐานข้อมูล =====
        user = self.db.get_user(username)
        if not user:
            messagebox.showerror("Error", "ไม่พบข้อมูลผู้ใช้")
            switch_to_category()
            return

        self.user_id = user[0]
        self.member_username = user[1] or ""
        self.email = user[2] or ""
        self.phone = user[3] or ""
        self.profile_image_path = user[6] or "images/default.png"

        # ===== แสดงรูปโปรไฟล์ =====
        self.load_profile_image(self.profile_image_path)
        self.image_label = ctk.CTkLabel(self, image=self.tk_profile_image, text="", fg_color="transparent")
        self.image_label.place(x=730, y=190)

        upload_btn = ctk.CTkButton(self, text="เปลี่ยนรูปโปรไฟล์", command=self.upload_image, width=150, height=30)
        upload_btn.place(x=720, y=340)

        # ===== ป้ายกำกับ + กล่องกรอก =====
        username_label = ctk.CTkLabel(self, text="ชื่อผู้ใช้ :", fg_color="transparent", anchor="w")
        username_label.place(x=580, y=400)
        self.entry_username = ctk.CTkEntry(self, width=300)
        self.entry_username.insert(0, self.member_username)
        self.entry_username.configure(state="readonly")  # แก้ไม่ได้
        self.entry_username.place(x=650, y=400)

        # ===== ข้อความแจ้งใต้ช่องชื่อผู้ใช้ =====
        username_note = ctk.CTkLabel(
            self, 
            text="🔒 ชื่อผู้ใช้ไม่สามารถแก้ไขได้", 
            text_color="red", 
            font=ctk.CTkFont(size=12)
        )
        username_note.place(x=820, y=440)

        email_label = ctk.CTkLabel(self, text="อีเมล:", fg_color="transparent", anchor="w")
        email_label.place(x=580, y=480)
        self.entry_email = ctk.CTkEntry(self, width=300)
        self.entry_email.insert(0, self.email)
        self.entry_email.place(x=650, y=480)

        phone_label = ctk.CTkLabel(self, text="เบอร์โทร:", fg_color="transparent", anchor="w")
        phone_label.place(x=580, y=520)
        self.entry_phone = ctk.CTkEntry(self, width=300)
        self.entry_phone.insert(0, self.phone)
        self.entry_phone.place(x=650, y=520)

        # ===== ข้อความแจ้งเตือนใต้ช่องเบอร์โทร =====
        phone_note = ctk.CTkLabel(
            self,
            text="* กรุณากรอกเบอร์โทร 10 หลักเท่านั้น",
            text_color="gray60",
            font=ctk.CTkFont(size=12)
        )
        phone_note.place(x=780, y=560)

        # ===== ปุ่มบันทึกข้อมูล =====
        save_btn = ctk.CTkButton(
            self,
            text="บันทึกข้อมูลโปรไฟล์",
            width=200,
            height=35,
            command=self.save_profile,
            fg_color="#41D259",        
            hover_color="#1E874B",     
            text_color="white"
        )
        save_btn.place(x=700, y=600)

        # ===== ป้ายข้อความแจ้งสถานะ =====
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            text_color="gray70",
            font=ctk.CTkFont(size=13)
        )
        self.status_label.place(x=700, y=640)

        # ===== ปุ่มกลับไปหมวดหมู่ =====
        back_btn = ctk.CTkButton(
            self,
            text="กลับไปหมวดหมู่",
            width=200,
            height=35,
            command=self.switch_to_category,
            fg_color="#217DBB",        
            hover_color="#217DBB",     
            text_color="white"
        )
        back_btn.place(x=700, y=680)

    # ===== โหลดรูปโปรไฟล์ =====
    def load_profile_image(self, path):
        try:
            img = Image.open(path)
            img = img.resize((150, 150))
            self.tk_profile_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print("โหลดรูปไม่สำเร็จ:", e)
            self.tk_profile_image = None

    # ===== อัปโหลดรูปใหม่ =====
    def upload_image(self):
        file_path = filedialog.askopenfilename(
            title="เลือกภาพ",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif")]
        )
        if file_path:
            profile_folder = "profile"
            os.makedirs(profile_folder, exist_ok=True)
            ext = os.path.splitext(file_path)[1]
            dest_path = os.path.join(profile_folder, f"profile_{self.username}{ext}")
            try:
                img = Image.open(file_path)
                img.save(dest_path)
                self.profile_image_path = dest_path
                self.load_profile_image(dest_path)
                self.image_label.configure(image=self.tk_profile_image)
            except Exception as e:
                messagebox.showerror("Error", f"อัปโหลดรูปไม่สำเร็จ: {e}")

    # ===== บันทึกข้อมูลที่แก้ไข =====
    def save_profile(self):
        username = self.username
        email = self.entry_email.get().strip()
        phone = self.entry_phone.get().strip()
        profile_image = self.profile_image_path

        # ตรวจสอบเบอร์โทร
        if not phone.isdigit() or len(phone) != 10:
            messagebox.showerror("Error", "กรุณากรอกเบอร์โทรให้ถูกต้อง (ต้องมี 10 หลัก)")
            return

        # อัปเดตข้อมูลในฐานข้อมูล
        success, msg = self.db.update_user(
            username,
            email=email,
            phone=phone,
            profile_image=profile_image
        )

        # แสดงข้อความบนหน้าจอ
        self.status_label.configure(
            text=msg,
            text_color="#27AE60" if success else "red"
        )

        # ถ้าอัปเดตสำเร็จ เด้งกล่องแจ้งเตือนด้วย
        if success:
            messagebox.showinfo("สำเร็จ", "บันทึกข้อมูลโปรไฟล์เรียบร้อยแล้ว")
















