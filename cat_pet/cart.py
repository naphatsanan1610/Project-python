import customtkinter as ctk
from tkinter import messagebox
from order_frame import OrderFrame  # import หน้า OrderFrame

class CartWindow(ctk.CTkToplevel):
    def __init__(self, master, cart, db):
        super().__init__(master)
        self.title("ตะกร้าสินค้า")
        self.cart = cart
        self.db = db
        self.geometry("500x500")
        self.resizable(False, False)

        # Frame สำหรับรายการสินค้า
        self.items_frame = ctk.CTkScrollableFrame(self)
        self.items_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Label แสดงราคารวม
        self.total_label = ctk.CTkLabel(self, text="", font=("Arial", 14, "bold"))
        self.total_label.pack(pady=10)

        # Frame สำหรับปุ่มด้านล่าง
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.pack(fill="x", padx=10, pady=10)

        # ปุ่มปิดหน้าต่าง
        self.close_btn = ctk.CTkButton(
            self.bottom_frame, text="ปิดหน้าต่าง", fg_color="#EC4F16",
            hover_color="#FF6666", command=self.destroy
        )
        self.close_btn.pack(side="left", padx=5)

        # ปุ่มสั่งซื้อสินค้า
        self.checkout_btn = ctk.CTkButton(
            self.bottom_frame, text="สั่งซื้อสินค้า", fg_color="#43D91A",
            hover_color="#55FF55", command=self.go_to_checkout
        )
        self.checkout_btn.pack(side="right", padx=5)

        self.refresh_cart()

    def go_to_checkout(self):
        if not self.cart:
            messagebox.showinfo("แจ้งเตือน", "ไม่มีสินค้าในตะกร้า")
            return
        order_window = OrderFrame(self.master, self.cart, self.db)
        order_window.grab_set()  # ทำให้หน้าต่างใหม่เป็น modal
        self.destroy()  # ปิดตะกร้า

    # ฟังก์ชันเพิ่ม/ลดสินค้า
    def increase(self, index):
        self.cart[index]["quantity"] += 1
        self.refresh_cart()

    def decrease(self, index):
        if self.cart[index]["quantity"] > 1:
            self.cart[index]["quantity"] -= 1
            self.refresh_cart()

    # ลบสินค้า
    def delete_item(self, index):
        del self.cart[index]
        self.refresh_cart()

    def refresh_cart(self):
        for widget in self.items_frame.winfo_children():
            widget.destroy()

        total = 0
        for i, item in enumerate(self.cart):
            frame = ctk.CTkFrame(self.items_frame, fg_color="#F5F5F5", corner_radius=10)
            frame.pack(fill="x", pady=5, padx=5)

            # กำหนด column weight ให้ชื่อสินค้าเต็ม
            frame.grid_columnconfigure(0, weight=1)
            frame.grid_columnconfigure(1, minsize=80)  # + - จำนวนคงที่
            frame.grid_columnconfigure(2, minsize=80)  # Remove คงที่

            # ชื่อสินค้า + จำนวน + ราคา (ไม่มีทศนิยม)
            price_total = int(item['price'] * item['quantity'])
            lbl = ctk.CTkLabel(
                frame,
                text=f"{item['name']} x {item['quantity']} = {price_total:,} บาท"
            )
            lbl.grid(row=0, column=0, sticky="w", padx=5, pady=5)

            # ปุ่ม + - จำนวนสินค้า
            qty_frame = ctk.CTkFrame(frame, fg_color="transparent")
            qty_frame.grid(row=0, column=1)
            btn_minus = ctk.CTkButton(qty_frame, text="-", width=30, command=lambda i=i: self.decrease(i))
            btn_minus.pack(side="left", padx=2)
            btn_plus = ctk.CTkButton(qty_frame, text="+", width=30, command=lambda i=i: self.increase(i))
            btn_plus.pack(side="left", padx=2)

            # ปุ่ม Remove
            btn_delete = ctk.CTkButton(
                frame, text="Remove", width=70, fg_color="red",
                hover_color="#FF6666", command=lambda i=i: self.delete_item(i)
            )
            btn_delete.grid(row=0, column=2, padx=5)

            total += price_total

        # ปรับ Label รวมราคารวม (ไม่มีทศนิยม)
        self.total_label.configure(text=f"ราคารวม: {total:,} บาท")







