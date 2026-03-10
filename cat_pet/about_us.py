# about_us.py
import customtkinter as ctk
from PIL import Image

class AboutUsFrame(ctk.CTkToplevel):
    def __init__(self, master, switch_to_product=None):
        super().__init__(master)
        self.switch_to_product = switch_to_product
        self.title("About Us")
        self.geometry("800x600")  
        self.minsize(400, 300)

        # ===== พื้นหลัง =====
        try:
            bg_image = Image.open("images/about as.png")  # เปลี่ยน path ให้ถูกต้อง
            screen_width = self.winfo_screenwidth()
            screen_height = self.winfo_screenheight()
            bg_photo = ctk.CTkImage(bg_image, size=(screen_width, screen_height))
            
            # Label แสดงพื้นหลัง
            self.bg_label = ctk.CTkLabel(self, image=bg_photo, text="", fg_color="transparent")
            self.bg_label.image = bg_photo  # เก็บ reference
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception as e:
            print("โหลดพื้นหลังไม่สำเร็จ:", e)

        # ===== ปุ่มกลับไปหน้าสินค้า =====
        if self.switch_to_product:
            back_btn = ctk.CTkButton(
                self,
                text="กลับหน้าสินค้า",
                width=140,
                fg_color="#B54D32",
                hover_color="#CEDBCA",
                command=self.back_to_product
            )
            back_btn.place(x=20, y=20)  # วางบนซ้าย
            back_btn.lift()  # สำคัญ! ให้ปุ่มอยู่บนสุดเสมอ

        # ===== โฟกัสหน้าต่างนี้ =====
        self.grab_set()
        self.focus_set()

    def back_to_product(self):
        self.destroy()
        if self.switch_to_product:
            self.switch_to_product()










