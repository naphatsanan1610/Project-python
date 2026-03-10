import customtkinter as ctk
from PIL import Image
from customer_profile import CustomerProfile  # import หน้าโปรไฟล์

class CategoryFrame(ctk.CTkFrame):
    def __init__(self, master, switch_to_login, switch_to_product, current_user, db):
        super().__init__(master, fg_color="transparent")
        self.master = master
        self.switch_to_login = switch_to_login
        self.switch_to_product = switch_to_product
        self.current_user = current_user
        self.db = db

        # พื้นหลัง
        try:
            bg_image = Image.open("images/kk.png")
            screen_width = master.winfo_screenwidth()
            screen_height = master.winfo_screenheight()
            bg_photo = ctk.CTkImage(bg_image, size=(screen_width, screen_height))
            bg_label = ctk.CTkLabel(self, image=bg_photo, text="", fg_color="transparent")
            bg_label.image = bg_photo
            bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception as e:
            print("โหลดพื้นหลังไม่สำเร็จ:", e)

        # ปุ่มดูสินค้า
        btn1 = ctk.CTkButton(self, text="ดูสินค้า 1", width=150,
                             command=lambda: self.switch_to_product("อาหารเม็ดแมว"))
        btn1.place(x=170, y=600)

        btn2 = ctk.CTkButton(self, text="ดูสินค้า 2", width=150,
                             command=lambda: self.switch_to_product("อาหารเปียกแมว"))
        btn2.place(x=500, y=600)

        btn3 = ctk.CTkButton(self, text="ดูสินค้า 3", width=150,
                             command=lambda: self.switch_to_product("ขนมแมวเลีย"))
        btn3.place(x=840, y=600)
        
        btn4 = ctk.CTkButton(self, text="ดูสินค้า 4", width=150,
                             command=lambda: self.switch_to_product("ทรายแมว"))
        btn4.place(x=1200, y=600)

        # ปุ่มโปรไฟล์ลูกค้า
        profile_btn = ctk.CTkButton(self, text="โปรไฟล์", width=120, fg_color="#F887EF", hover_color="#FFB733",
                                    command=self.go_to_profile)
        profile_btn.place(x=1300, y=20)  # ปรับตำแหน่งตามต้องการ

        # ปุ่มย้อนกลับ
        back_btn = ctk.CTkButton(self, text="ย้อนกลับ", width=120,
                                 fg_color="#1BA1C6", hover_color="#A9A2A2",
                                 command=self.switch_to_login)
        back_btn.place(x=20, y=20)

    # ===== ฟังก์ชันเรียกหน้าโปรไฟล์ =====
    def go_to_profile(self):
        if not self.current_user:
            ctk.CTkMessagebox.show_info("แจ้งเตือน", "กรุณาล็อกอินก่อนเข้าโปรไฟล์")
            return
        self.master.show_frame(
            CustomerProfile,
            db=self.db,
            username=self.current_user,
            switch_to_category=lambda: self.master.show_category()
        )

