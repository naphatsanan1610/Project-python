import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

class OrderHistoryFrame(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master, fg_color="transparent")
        self.db = db

        ctk.CTkLabel(self, text=" ประวัติคำสั่งซื้อทั้งหมด", font=("Arial", 20, "bold")).pack(pady=10)

        # พื้นที่แสดงรายการ
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=750, height=400)
        self.scroll_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.load_orders()

        ctk.CTkButton(self, text=" โหลดข้อมูลใหม่", fg_color="#2196F3",
                      command=self.refresh).pack(pady=10)

    def load_orders(self):
        cursor = self.db.cursor
        # ดึงข้อมูลคำสั่งซื้อโดยไม่ต้องดึง payment_slip
        cursor.execute("SELECT id, customer_name, total, order_date, payment_status FROM orders ORDER BY id DESC")
        orders = cursor.fetchall()

        if not orders:
            ctk.CTkLabel(self.scroll_frame, text="ยังไม่มีคำสั่งซื้อ", font=("Arial", 14)).pack(pady=20)
            return

        for order in orders:
            order_id, name, total, date, status = order

            frame = ctk.CTkFrame(self.scroll_frame, corner_radius=12)
            frame.pack(fill="x", padx=10, pady=5)

            info_text = f" ออเดอร์ #{order_id}\nชื่อ: {name}\nยอดรวม: {total} บาท\nวันที่: {date}\nสถานะ: {status}"
            ctk.CTkLabel(frame, text=info_text, anchor="w", justify="left").pack(side="left", padx=10, pady=10, expand=True)

            btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
            btn_frame.pack(side="right", padx=10)

            # ปุ่มดูใบเสร็จ
            ctk.CTkButton(btn_frame, text="ดูใบเสร็จ", width=80,
                          command=lambda oid=order_id: self.view_receipt(oid)).pack(pady=2)

    def view_receipt(self, order_id):
        """เปิดดูใบเสร็จจาก OrderReceipt"""
        from order_receipt import OrderReceipt
        OrderReceipt(self, self.db, order_id)

    def refresh(self):
        """โหลดรายการใหม่"""
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.load_orders()

