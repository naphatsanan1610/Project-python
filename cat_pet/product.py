import customtkinter as ctk
from PIL import Image
import os
from tkinter import messagebox
from about_us import AboutUsFrame  # ต้องมีไฟล์ about_us.py

DEFAULT_IMAGE = "images/default.png"

class ProductFrame(ctk.CTkFrame):
    def __init__(self, master, db, category, cart, switch_to_category, switch_to_login):
        super().__init__(master, fg_color="#FEDCE2")
        self.db = db
        self.category = category
        self.cart = cart
        self.switch_to_category = switch_to_category
        self.switch_to_login = switch_to_login
        self.cart_window = None

        # ===== Header Frame =====
        self.header_frame = ctk.CTkFrame(self, fg_color="#FFE3E8") 
        self.header_frame.pack(fill="x", pady=10, padx=10)

        back_btn = ctk.CTkButton(
            self.header_frame, text="ย้อนกลับ", width=120,
            fg_color="#43D91A", hover_color="#8FDA78",
            command=self.switch_to_category
        )
        back_btn.pack(side="left")

        logout_btn = ctk.CTkButton(
            self.header_frame, text="ออกจากระบบ", width=120,
            fg_color="red", hover_color="#FF7F7F",
            command=self.switch_to_login
        )
        logout_btn.pack(side="left", padx=(5,10))

        category_label = ctk.CTkLabel(
            self.header_frame, text=self.category,
            font=("Arial", 16, "bold")
        )
        category_label.pack(side="left", expand=True)

        about_btn = ctk.CTkButton(
            self.header_frame, text="About Us", fg_color="#FFA500",
            hover_color="#FFC966", command=self.open_about
        )
        about_btn.pack(side="right", padx=(0,10))

        cart_btn = ctk.CTkButton(
            self.header_frame, text="ตะกร้ารถเข็น🛒", fg_color="#0E42AB",
            hover_color="#D7D6D4", command=self.open_cart
        )
        cart_btn.pack(side="right", padx=(0,10))

        # ===== Scrollable Frame สำหรับสินค้า =====
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="#FFE3E8")
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.refresh_products()

    # ===== ฟังก์ชัน About Us =====
    def open_about(self):
        about_window = AboutUsFrame(self.master, self.db)
        about_window.grab_set()

    # ===== โหลดสินค้า =====
    def load_products(self):
        rows = self.db.cursor.execute(
            "SELECT id, name, price, stock, image, description FROM products WHERE category=?",
            (self.category,)
        ).fetchall()

        self.products = []
        for r in rows:
            self.products.append({
                "id": r[0],
                "name": r[1],
                "price": r[2],
                "stock": r[3],
                "image": r[4],
                "description": r[5] or ""
            })

    # ===== รีเฟรชสินค้า =====
    def refresh_products(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.load_products()
        self.display_products()

    # ===== แสดงสินค้า =====
    def display_products(self):
        per_row = 4
        card_width = 300
        card_height = 400

        for col in range(per_row):
            self.scroll_frame.grid_columnconfigure(col, weight=1)

        for i, product in enumerate(self.products):
            card = ctk.CTkFrame(
                self.scroll_frame, width=card_width, height=card_height,
                corner_radius=15, fg_color="#F5F5F5"
            )
            card.grid(row=i // per_row, column=i % per_row, padx=10, pady=10, sticky="n")
            card.pack_propagate(False)

            # รูปสินค้า
            image_path = product["image"] if product["image"] and os.path.exists(product["image"]) else DEFAULT_IMAGE
            try:
                img = Image.open(image_path).resize((150,150))
                photo = ctk.CTkImage(img, size=(150,150))
            except:
                photo = None

            lbl_img = ctk.CTkLabel(card, image=photo, text="")
            lbl_img.image = photo
            lbl_img.pack(pady=10)

            # ชื่อ ราคา
            lbl_name = ctk.CTkLabel(card, text=product["name"], font=("Arial", 14, "bold"),
                                    wraplength=card_width-20, justify="center")
            lbl_name.pack()
            lbl_price = ctk.CTkLabel(card, text=f"{int(product['price']):,} บาท", text_color="green")
            lbl_price.pack(pady=(0,5))

            # Description
            if product["description"]:
                lbl_desc = ctk.CTkLabel(card, text=product["description"],
                                        font=("Arial", 12), wraplength=card_width-20, justify="center")
                lbl_desc.pack(pady=(0,5))

            # Stock
            lbl_stock = ctk.CTkLabel(card, text=f"คงเหลือ: {product['stock']} ชิ้น", font=("Arial", 12))
            lbl_stock.pack(pady=(0,5))

            # จำนวนที่จะเพิ่มเข้าตะกร้า
            quantity = ctk.IntVar(value=1)
            qty_frame = ctk.CTkFrame(card, fg_color="transparent")
            qty_frame.pack(pady=5)

            btn_minus = ctk.CTkButton(qty_frame, text="-", width=30,
                                      command=lambda q=quantity: q.set(max(1, q.get()-1)))
            btn_minus.pack(side="left", padx=2)

            lbl_qty = ctk.CTkLabel(qty_frame, textvariable=quantity)
            lbl_qty.pack(side="left", padx=5)

            btn_plus = ctk.CTkButton(qty_frame, text="+", width=30,
                                     command=lambda q=quantity: q.set(q.get()+1))
            btn_plus.pack(side="left", padx=2)

            # เพิ่มเข้าตะกร้า
            btn_cart = ctk.CTkButton(
                card, text="เพิ่มเข้าตะกร้า", fg_color="#43D91A",
                command=lambda p=product, q=quantity: self.add_to_cart(p, q.get())
            )
            btn_cart.pack(pady=10)

    # ===== เพิ่มเข้าตะกร้า พร้อม popup =====
    def add_to_cart(self, product, qty):
        if qty > product["stock"]:
            messagebox.showwarning("สินค้าไม่พอ", "จำนวนที่เลือกเกินสต็อก")
            return

        for item in self.cart:
            if item["id"] == product["id"]:
                item["quantity"] += qty
                break
        else:
            self.cart.append({
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": qty
            })

        # --- popup CTkToplevel ---
        popup = ctk.CTkToplevel(self.master)
        popup.title("เพิ่มสำเร็จ")
        popup.geometry("350x150")
        popup.resizable(False, False)
        popup.grab_set()

        total_price = product['price'] * qty
        msg = ctk.CTkLabel(
            popup,
            text=f"คุณได้เพิ่ม {product['name']} x {qty} ลงในตะกร้าเรียบร้อยแล้ว!\nราคารวม {int(total_price):,} บาท",
            font=("Arial", 13, "bold"),
            justify="center",
            wraplength=300
        )
        msg.pack(expand=True, pady=20)

        ok_btn = ctk.CTkButton(popup, text="OK", width=80, command=popup.destroy)
        ok_btn.pack(pady=10)

        if self.cart_window and self.cart_window.winfo_exists():
            self.cart_window.refresh_cart()

    # ===== เปิดตะกร้า =====
    def open_cart(self):
        from cart import CartWindow  # import ที่นี่เพื่อป้องกัน circular import
        if self.cart_window is None or not self.cart_window.winfo_exists():
            self.cart_window = CartWindow(self, self.cart, self.db)
        else:
            self.cart_window.lift()

