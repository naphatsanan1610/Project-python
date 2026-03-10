import os
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from PIL import Image, ImageTk
from order_receipt import OrderReceipt  # ต้องมีไฟล์ order_receipt.py อยู่ในโปรเจค

class OrderFrame(ctk.CTkToplevel):
    def __init__(self, master, cart, db, bg_image_path="images/naphat.png"):
        super().__init__(master)
        self.master = master
        self.cart = cart
        self.db = db

        self.title("กรอกข้อมูลสำหรับการสั่งซื้อ")
        self.state("zoomed")  # เต็มจอ
        self.resizable(True, True)

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # --- พื้นหลังเต็มจอ ---
        if bg_image_path and os.path.exists(bg_image_path):
            img = Image.open(bg_image_path)
            img = img.resize((screen_width, screen_height))
            self.bg_image_tk = ctk.CTkImage(img, size=(screen_width, screen_height))
            bg_label = ctk.CTkLabel(self, image=self.bg_image_tk, text="", fg_color="transparent")
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # --- ปุ่มย้อนกลับ ---
        self.back_btn = ctk.CTkButton(
            self, text="ย้อนกลับ", width=120,
            fg_color="#43D91A", hover_color="#8FDA78",
            command=self.go_back_to_cart
        )
        self.back_btn.place(x=20, y=20)

        # --- ช่องกรอกข้อมูล ---
        self.name_entry = ctk.CTkEntry(self, placeholder_text="กรอกชื่อ-นามสกุล",
                                       width=300, height=40, fg_color="white")
        self.name_entry.place(x=620, y=320)

        self.phone_entry = ctk.CTkEntry(self, placeholder_text="กรอกเบอร์โทรศัพท์",
                                        width=300, height=40, fg_color="white")
        self.phone_entry.place(x=620, y=440)

        self.address_entry = ctk.CTkEntry(self, placeholder_text="กรอกที่อยู่จัดส่ง",
                                          width=300, height=40, fg_color="white")
        self.address_entry.place(x=620, y=560)

        # --- ปุ่มบันทึก ---
        self.save_btn = ctk.CTkButton(self, text="บันทึกและไปชำระเงิน",
                                      width=250, height=45,
                                      fg_color="#31B40C", hover_color="#76E07C",
                                      command=self.save_order)
        self.save_btn.place(x=650, y=630)

        bg_label.lower()

    # --- ฟังก์ชันย้อนกลับไปหน้าตะกร้า ---
    def go_back_to_cart(self):
        from cart import CartWindow  # import ที่นี่เพื่อป้องกัน circular import
        cart_window = CartWindow(self.master, self.cart, self.db)
        cart_window.grab_set()
        self.destroy()

    # --- เมธอดบันทึกคำสั่งซื้อ ---
    def save_order(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        address = self.address_entry.get().strip()

        if not name or not phone or not address:
            messagebox.showerror("ผิดพลาด", "กรุณากรอกข้อมูลให้ครบ")
            return

        total = sum(item['price']*item['quantity'] for item in self.cart)
        order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor = self.db.cursor
        cursor.execute(
            "INSERT INTO orders (customer_name, customer_phone, customer_address, total, order_date) VALUES (?, ?, ?, ?, ?)",
            (name, phone, address, total, order_date)
        )
        order_id = cursor.lastrowid

        for item in self.cart:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_name, price, quantity) VALUES (?, ?, ?, ?)",
                (order_id, item['name'], item['price'], item['quantity'])
            )

        self.db.conn.commit()

        receipt_window = OrderReceipt(self.master, self.db, order_id, customer_name=name)
        receipt_window.grab_set()
        self.destroy()


















