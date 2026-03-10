import os
import customtkinter as ctk
from tkinter import messagebox, filedialog
from PIL import Image, ImageDraw, ImageFont, ImageTk

class OrderReceipt(ctk.CTkToplevel):
    def __init__(self, master, db, order_id, customer_name=""):
        super().__init__(master)
        self.db = db
        self.order_id = order_id
        self.customer_name = customer_name

        self.title("ใบเสร็จคำสั่งซื้อ")
        self.geometry("520x850")
        self.configure(fg_color="white")

        # โฟลเดอร์ receipts และ slips
        self.receipt_folder = "receipts"
        self.slip_folder = "slips"
        os.makedirs(self.receipt_folder, exist_ok=True)
        os.makedirs(self.slip_folder, exist_ok=True)

        # ดึงข้อมูลคำสั่งซื้อ
        cursor = self.db.cursor
        cursor.execute(
            "SELECT customer_name, customer_phone, customer_address, total, order_date, slip_file FROM orders WHERE id=?",
            (order_id,),
        )
        order = cursor.fetchone()
        if not order:
            messagebox.showerror("ข้อผิดพลาด", "ไม่พบคำสั่งซื้อนี้")
            self.destroy()
            return

        self.customer_name_db = order[0]
        self.customer_phone = order[1]
        self.customer_address = order[2]
        self.total = order[3]
        self.order_date = order[4]
        self.slip_file = order[5] or ""

        # ดึงรายการสินค้า
        cursor.execute(
            "SELECT product_name, price, quantity FROM order_items WHERE order_id=?",
            (order_id,),
        )
        self.items = cursor.fetchall()

        def format_price(price):
            return "{:,} บาท".format(int(price))

        # MAIN LAYOUT
        main_frame = ctk.CTkFrame(self, fg_color="white")
        main_frame.pack(fill="both", expand=True)

        scroll_frame = ctk.CTkScrollableFrame(main_frame, fg_color="white")
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=(0, 5))

        button_frame = ctk.CTkFrame(main_frame, fg_color="white")
        button_frame.pack(fill="x", pady=(0, 10))

        # HEADER
        header = ctk.CTkLabel(
            scroll_frame,
            text=f" ใบเสร็จคำสั่งซื้อ #{order_id}",
            font=("TH Sarabun New", 24, "bold"),
            text_color="#1C1C1C",
        )
        header.pack(pady=(20, 10))

        ctk.CTkFrame(scroll_frame, height=2, fg_color="#CCCCCC").pack(fill="x", padx=30, pady=(0, 10))

        # CUSTOMER INFO
        info_text = (
            f" ชื่อ: {self.customer_name_db}\n"
            f" เบอร์โทร: {self.customer_phone}\n"
            f" ที่อยู่: {self.customer_address}\n"
            f" วันที่: {self.order_date}\n"
        )
        ctk.CTkLabel(
            scroll_frame,
            text=info_text,
            font=("TH Sarabun New", 18),
            text_color="#333333",
            justify="left",
        ).pack(anchor="w", padx=50)

        ctk.CTkFrame(scroll_frame, height=2, fg_color="#CCCCCC").pack(fill="x", padx=30, pady=10)

        # ITEM LIST
        ctk.CTkLabel(scroll_frame, text="รายการสินค้า", font=("TH Sarabun New", 20, "bold")).pack(pady=(0, 5))

        item_container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        item_container.pack(fill="x", padx=40, pady=(0, 10))
        item_container.grid_columnconfigure(0, weight=1)
        item_container.grid_columnconfigure(1, weight=0)
        item_container.grid_columnconfigure(2, weight=1)

        row_index = 0
        header_frame = ctk.CTkFrame(item_container, fg_color="#E0E0E0", corner_radius=5)
        header_frame.grid(row=row_index, column=1, sticky="ew")
        row_index += 1

        ctk.CTkLabel(header_frame, text="สินค้า", width=180, anchor='w', font=("TH Sarabun New", 16, "bold")).pack(side='left', padx=(10, 5), pady=5)
        ctk.CTkLabel(header_frame, text="จำนวน", width=60, anchor='e', font=("TH Sarabun New", 16, "bold")).pack(side='left', padx=5, pady=5)
        ctk.CTkLabel(header_frame, text="ราคา", width=70, anchor='e', font=("TH Sarabun New", 16, "bold")).pack(side='left', padx=5, pady=5)
        ctk.CTkLabel(header_frame, text="รวม", width=80, anchor='e', font=("TH Sarabun New", 16, "bold")).pack(side='left', padx=(5, 10), pady=5)

        # รายการสินค้า
        for name, price, qty in self.items:
            total = price * qty
            item_row = ctk.CTkFrame(item_container, fg_color="transparent")
            item_row.grid(row=row_index, column=1, sticky="ew", pady=1)
            row_index += 1
            ctk.CTkLabel(item_row, text=name, width=180, anchor='w', font=("TH Sarabun New", 16)).pack(side='left', padx=(10, 5))
            ctk.CTkLabel(item_row, text=str(qty), width=60, anchor='e', font=("TH Sarabun New", 16)).pack(side='left', padx=5)
            ctk.CTkLabel(item_row, text=format_price(price), width=70, anchor='e', font=("TH Sarabun New", 16)).pack(side='left', padx=5)
            ctk.CTkLabel(item_row, text=format_price(total), width=80, anchor='e', font=("TH Sarabun New", 16)).pack(side='left', padx=(5, 10))

        ctk.CTkFrame(scroll_frame, height=2, fg_color="#CCCCCC").pack(fill="x", padx=30, pady=10)

        # VAT 7%
        tax_rate = 0.07
        tax_amount = self.total * tax_rate
        grand_total = self.total + tax_amount

        ctk.CTkLabel(scroll_frame, text=f"💰 ยอดรวมสินค้า: {format_price(self.total)}", font=("TH Sarabun New", 20, "bold"), text_color="#007B00").pack(pady=(0,5))
        ctk.CTkLabel(scroll_frame, text=f"ภาษีมูลค่าเพิ่ม (7%): {format_price(tax_amount)}", font=("TH Sarabun New", 18), text_color="#333333").pack(pady=(0,5))
        ctk.CTkLabel(scroll_frame, text=f"ยอดรวมสุทธิ: {format_price(grand_total)}", font=("TH Sarabun New", 22, "bold"), text_color="#007B00").pack(pady=(5,10))

        # QR CODE
        ctk.CTkLabel(scroll_frame, text="สแกนเพื่อชำระเงิน", font=("TH Sarabun New", 20, "bold")).pack(pady=(10, 5))
        qr_path = "images/QR code.jpg"
        if os.path.exists(qr_path):
            img = Image.open(qr_path).resize((300, 300))
            self.qr_photo = ImageTk.PhotoImage(img)
            ctk.CTkLabel(scroll_frame, image=self.qr_photo, text="").pack(pady=5)

        # UPLOAD SLIP BUTTON
        ctk.CTkButton(button_frame, text=" อัพโหลดสลิป", fg_color="#FFAA00", hover_color="#E69500",
                       text_color="white", font=("TH Sarabun New", 18, "bold"), height=45, width=200,
                       command=self.upload_slip).pack(pady=5)

        # CONFIRM BUTTON
        ctk.CTkButton(button_frame, text=" ยืนยันการชำระเงิน", fg_color="#43D91A", hover_color="#36B715",
                       text_color="white", font=("TH Sarabun New", 20, "bold"), height=50, width=250,
                       corner_radius=20, command=self.confirm_and_save).pack(pady=5)

    # ===== บันทึกใบเสร็จ PNG =====
    def save_receipt_file(self):
        filename = os.path.join(self.receipt_folder, f"receipt_{self.order_id}.png")
        img = Image.new("RGB", (520, 780), "white")
        draw = ImageDraw.Draw(img)

        try:
            font_title = ImageFont.truetype("C:\\Windows\\Fonts\\tahoma.ttf", 20)
            font_normal = ImageFont.truetype("C:\\Windows\\Fonts\\tahoma.ttf", 16)
        except:
            font_title = ImageFont.load_default()
            font_normal = ImageFont.load_default()

        def format_price(price):
            return "{:,} บาท".format(int(price))

        y = 20
        margin = 20
        x_name, x_qty, x_price, x_total = margin, 320, 400, 500 - margin

        draw.text((margin, y), f"ใบเสร็จคำสั่งซื้อ #{self.order_id}", fill="black", font=font_title)
        y += 40
        draw.text((margin, y), f"ชื่อ: {self.customer_name_db}", fill="black", font=font_normal)
        y += 25
        draw.text((margin, y), f"เบอร์โทร: {self.customer_phone}", fill="black", font=font_normal)
        y += 25
        draw.text((margin, y), f"ที่อยู่: {self.customer_address}", fill="black", font=font_normal)
        y += 25
        draw.text((margin, y), f"วันที่: {self.order_date}", fill="black", font=font_normal)
        y += 35

        draw.line((margin, y, 500 - margin, y), fill="black", width=1)
        y += 10
        draw.text((x_name, y), 'สินค้า', fill="black", font=font_normal)
        draw.text((x_qty, y), 'จำนวน', fill="black", font=font_normal, anchor="ra")
        draw.text((x_price, y), 'ราคา', fill="black", font=font_normal, anchor="ra")
        draw.text((x_total, y), 'รวม', fill="black", font=font_normal, anchor="ra")
        y += 25
        draw.line((margin, y, 500 - margin, y), fill="black", width=1)
        y += 10

        for name, price, qty in self.items:
            total_price = price * qty
            draw.text((x_name, y), name, fill="black", font=font_normal)
            draw.text((x_qty, y), str(qty), fill="black", font=font_normal, anchor="ra")
            draw.text((x_price, y), format_price(price), fill="black", font=font_normal, anchor="ra")
            draw.text((x_total, y), format_price(total_price), fill="black", font=font_normal, anchor="ra")
            y += 25

        y += 10
        draw.line((margin, y, 500 - margin, y), fill="black", width=1)
        y += 10

        tax_rate = 0.07
        tax_amount = self.total * tax_rate
        grand_total = self.total + tax_amount

        draw.text((x_total, y), f"ยอดรวมสินค้า: {format_price(self.total)}", fill="black", font=font_normal, anchor="ra")
        y += 25
        draw.text((x_total, y), f"ภาษีมูลค่าเพิ่ม (7%): {format_price(tax_amount)}", fill="black", font=font_normal, anchor="ra")
        y += 25
        draw.text((x_total, y), f"ยอดรวมสุทธิ: {format_price(grand_total)}", fill="black", font=font_normal, anchor="ra")

        img.save(filename)
        return filename

    # ===== อัพโหลดสลิป =====
    def upload_slip(self):
        file_path = filedialog.askopenfilename(title="เลือกไฟล์สลิป", filetypes=[("All Files", "*.*")])
        if file_path:
            filename = f"slip_{self.order_id}_{os.path.basename(file_path)}"
            dest_path = os.path.join(self.slip_folder, filename)
            try:
                with open(file_path, "rb") as fsrc, open(dest_path, "wb") as fdst:
                    fdst.write(fsrc.read())
                self.db.cursor.execute("UPDATE orders SET slip_file=? WHERE id=?", (filename, self.order_id))
                self.db.conn.commit()
                self.slip_file = filename
                messagebox.showinfo("สำเร็จ", f"อัพโหลดสลิปเรียบร้อย: {filename}")
            except Exception as e:
                messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถบันทึกสลิปได้: {e}")

    # ===== แสดง popup ใบเสร็จ พร้อมดาวน์โหลด =====
    def show_receipt_popup(self, image_path):
        if not os.path.exists(image_path):
            messagebox.showerror("ข้อผิดพลาด", "ไม่พบไฟล์ใบเสร็จ")
            return

        popup = ctk.CTkToplevel(self)
        popup.title("ใบเสร็จการชำระเงิน")
        popup.geometry("550x850")
        popup.configure(fg_color="white")

        img = Image.open(image_path)
        photo = ImageTk.PhotoImage(img)

        label = ctk.CTkLabel(popup, image=photo, text="")
        label.image = photo
        label.pack(pady=10)

        # ปุ่มดาวน์โหลดใบเสร็จ
        def download_receipt():
            save_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png")],
                initialfile=f"receipt_{self.order_id}.png",
                title="บันทึกใบเสร็จ"
            )
            if save_path:
                try:
                    img.save(save_path)
                    messagebox.showinfo("สำเร็จ", f"บันทึกใบเสร็จเรียบร้อย: {save_path}")
                except Exception as e:
                    messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถบันทึกใบเสร็จได้: {e}")

        ctk.CTkButton(
            popup, text="ดาวน์โหลดใบเสร็จ", fg_color="#007BFF", hover_color="#0056B3", text_color="white",
            font=("TH Sarabun New", 18, "bold"), width=180, command=download_receipt
        ).pack(pady=5)

        # ปุ่มปิด
        ctk.CTkButton(
            popup, text="ปิด", fg_color="#FF6666", hover_color="#E05A5A", text_color="white",
            font=("TH Sarabun New", 18, "bold"), width=120, command=popup.destroy
        ).pack(pady=10)

    # ===== ยืนยันชำระเงิน พร้อมแสดง popup =====
    def confirm_and_save(self):
        # อัพเดตสถานะการชำระเงิน
        self.db.cursor.execute("UPDATE orders SET payment_status='ชำระแล้ว' WHERE id=?", (self.order_id,))
        self.db.conn.commit()

        # บันทึกไฟล์ PNG
        image_path = self.save_receipt_file()

        # แสดง messagebox ปกติ
        messagebox.showinfo("สำเร็จ", "ยืนยันการชำระเงินเรียบร้อยแล้ว!\nใบเสร็จถูกบันทึกในโฟลเดอร์ receipts")

        # แสดง popup ใบเสร็จทันที
        self.show_receipt_popup(image_path)
