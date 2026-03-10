import customtkinter as ctk 
from PIL import Image, ImageTk

class AdminLoginFrame(ctk.CTkFrame):
    def __init__(self, master, switch_to_admin_panel, switch_to_login, db):
        super().__init__(master, fg_color="transparent")  # ทำให้พื้นหลังโปร่งใส
        self.db = db
        self.switch_to_admin_panel = switch_to_admin_panel
        self.switch_to_login = switch_to_login

        # โหลดภาพพื้นหลัง
        self.original_bg = Image.open("images/admin3.png")  # เปลี่ยนชื่อไฟล์ได้
        self.bg_image = ImageTk.PhotoImage(self.original_bg)
        self.bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # ปรับภาพพื้นหลังอัตโนมัติเมื่อย่อ/ขยาย
        self.bind("<Configure>", self._resize_bg)

        # ===== ไม่มีกรอบ content_frame แล้ว =====
        title_label = ctk.CTkLabel(self, text="Admin Login", font=("Arial", 24, "bold"), fg_color="transparent")
        title_label.place(x=800, y=200)  # ← กำหนดตำแหน่งแบบพิกัดจริง

        self.entry_username = ctk.CTkEntry(self, placeholder_text="ชื่อผู้ใช้", width=250, height=40)
        self.entry_username.place(x=750, y=270)

        self.entry_password = ctk.CTkEntry(self, placeholder_text="รหัสผ่าน", width=250, height=40, show="*")
        self.entry_password.place(x=750, y=320)
        
        #แจ้งเตือนข้อความ
        self.status_label = ctk.CTkLabel(self, text="", fg_color="transparent")
        self.status_label.place(x=800, y=370) 

        login_btn = ctk.CTkButton(self, text="เข้าสู่ระบบ", width=200, height=30, command=self.login)
        login_btn.place(x=770, y=420)

        back_btn = ctk.CTkButton(self, text="ย้อนกลับ", width=200,height=30, fg_color="red", command=self.switch_to_login)
        back_btn.place(x=770, y=460)

    def _resize_bg(self, event):
        """ ปรับขนาดภาพพื้นหลังให้เต็มหน้าต่าง """
        new_width = event.width
        new_height = event.height
        resized = self.original_bg.resize((new_width, new_height))
        self.bg_image = ImageTk.PhotoImage(resized)
        self.bg_label.configure(image=self.bg_image)

    def login(self):
        username = self.entry_username.get()
        password = self.entry_password.get()
        self.db.cursor.execute(
            "SELECT role FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = self.db.cursor.fetchone()
        if user and user[0] == "admin":
            
            self.status_label.configure(text="เข้าสู่ระบบสำเร็จ!", text_color="#27AE60")
            self.switch_to_admin_panel()
        else:
            
            self.status_label.configure(text="ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง", text_color="red")


