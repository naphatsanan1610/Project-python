import customtkinter as ctk 
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import os, shutil, uuid, re

DEFAULT_IMAGE = "images/default.png"
if not os.path.exists("images"):
    os.makedirs("images")


class AdminPanel(ctk.CTkFrame):
    def __init__(self, master, switch_to_login, db):
        super().__init__(master, fg_color="#ffa9d0")
        self.db = db
        self.switch_to_login = switch_to_login
        self.image_path = None

        # ===== Title =====
        title_label = ctk.CTkLabel(self, text="Admin Panel", font=("Arial", 24, "bold"))
        title_label.pack(pady=20)

        # ===== ปุ่มสลับหน้า =====
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=5)
        ctk.CTkButton(btn_frame, text="จัดการสินค้า", fg_color="#27ae60",
                      command=self.show_products).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="ดูประวัติคำสั่งซื้อ", fg_color="#3498db",
                      command=self.show_orders).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="รายงานยอดขาย", fg_color="#8859aa",
                      command=self.show_reports).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="ออกจากระบบ", fg_color="#f9432f",
                      command=self.switch_to_login).pack(side="left", padx=5)

        # ===== Frame สินค้า =====
        self.product_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.product_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.build_product_frame()

        # ===== Frame ประวัติคำสั่งซื้อ =====
        self.orders_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.orders_frame.pack_forget()
        self.build_orders_frame()

        # ===== Frame รายงานยอดขาย =====
        self.report_frame = None

    # ===================== สลับหน้า =====================
    def show_products(self):
        self.hide_all_frames()
        self.product_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.refresh_products()

    def show_orders(self):
        self.hide_all_frames()
        self.orders_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.load_orders()

    def show_reports(self):
        self.hide_all_frames()
        if not self.report_frame:
            self.report_frame = ctk.CTkFrame(self, fg_color="transparent")
            self.report_frame.pack(fill="both", expand=True, padx=20, pady=10)
            self.build_report_frame()
        else:
            self.report_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def hide_all_frames(self):
        self.product_frame.pack_forget()
        self.orders_frame.pack_forget()
        if self.report_frame:
            self.report_frame.pack_forget()

    # ===================== จัดการสินค้า =====================
    def build_product_frame(self):
        self.name_entry = ctk.CTkEntry(self.product_frame, placeholder_text="ชื่อสินค้า", width=300)
        self.name_entry.pack(pady=5)
        self.price_entry = ctk.CTkEntry(self.product_frame, placeholder_text="ราคา", width=300)
        self.price_entry.pack(pady=5)
        self.stock_entry = ctk.CTkEntry(self.product_frame, placeholder_text="จำนวนสต็อก", width=300)
        self.stock_entry.pack(pady=5)
        self.category_entry = ctk.CTkEntry(self.product_frame, placeholder_text="หมวดหมู่", width=300)
        self.category_entry.pack(pady=5)
        self.desc_entry = ctk.CTkEntry(self.product_frame, placeholder_text="คำอธิบายสินค้า", width=300)
        self.desc_entry.pack(pady=5)

        ctk.CTkButton(self.product_frame, text="เลือกรูปสินค้า", command=self.browse_image).pack(pady=5)
        ctk.CTkButton(self.product_frame, text="เพิ่มสินค้า", fg_color="green", command=self.add_product).pack(pady=10)

        self.scroll_frame = ctk.CTkScrollableFrame(self.product_frame, width=600, height=300, fg_color="transparent")
        self.scroll_frame.pack(pady=10, fill="both", expand=True)

    def browse_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg")])
        if file_path:
            self.image_path = file_path
            messagebox.showinfo("เลือกรูปสำเร็จ", f"เลือกรูป: {os.path.basename(file_path)}")

    def add_product(self):
        name = self.name_entry.get()
        price = self.price_entry.get()
        stock = self.stock_entry.get()
        category = self.category_entry.get()
        desc = self.desc_entry.get()

        if not name or not price or not stock or not category:
            messagebox.showerror("ผิดพลาด", "กรุณากรอกข้อมูลให้ครบ")
            return

        try:
            price = float(price)
            stock = int(stock)
        except ValueError:
            messagebox.showerror("ผิดพลาด", "กรุณากรอกตัวเลขในราคาและสต็อก")
            return

        image_to_save = self.save_image(self.image_path)
        success, msg = self.db.add_product(name, price, stock, image_to_save, category, desc)
        if success:
            messagebox.showinfo("สำเร็จ", msg)
            self.clear_form()
            self.refresh_products()
        else:
            messagebox.showerror("ผิดพลาด", msg)

    def save_image(self, path):
        if path:
            if os.path.dirname(os.path.abspath(path)) == os.path.abspath("images"):
                return path
            ext = os.path.splitext(path)[1]
            new_filename = f"{uuid.uuid4()}{ext}"
            dest_path = os.path.join("images", new_filename)
            shutil.copy2(path, dest_path)
            return dest_path
        return ""

    def clear_form(self):
        self.name_entry.delete(0, "end")
        self.price_entry.delete(0, "end")
        self.stock_entry.delete(0, "end")
        self.category_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.image_path = None

    def refresh_products(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        products = self.db.get_all_products()
        for p in products:
            card = ctk.CTkFrame(
                self.scroll_frame,
                width=550,
                height=100,
                corner_radius=15,
                fg_color="white",
                border_width=1,
                border_color="#dddddd"
            )
            card.pack(pady=8, padx=20, fill="x")
            card.pack_propagate(False)

            info_text = f"ID:{p[0]} | {p[1]} | ราคา {int(p[2]):,} บาท | สต็อก {int(p[3]):,} | หมวด:{p[5]} | {p[6]}"
            lbl = ctk.CTkLabel(card, text=info_text, anchor="w", justify="left", text_color="black")
            lbl.pack(side="left", padx=10, fill="both", expand=True)

            btn_edit = ctk.CTkButton(card, text="แก้ไข", fg_color="blue",
                                     command=lambda prod=p: self.open_edit_form(prod))
            btn_edit.pack(side="right", padx=5)

            btn_delete = ctk.CTkButton(card, text="ลบสินค้า", fg_color="red",
                                       hover_color="#FF7F7F",
                                       command=lambda pid=p[0]: self.delete_product(pid))
            btn_delete.pack(side="right", padx=5)

    def delete_product(self, product_id):
        try:
            self.db.delete_product(product_id)
            messagebox.showinfo("สำเร็จ", f"ลบสินค้า ID {product_id} สำเร็จ")
            self.refresh_products()
        except Exception as e:
            messagebox.showerror("ผิดพลาด", f"เกิดข้อผิดพลาด: {e}")

    def open_edit_form(self, product):
        EditProductForm(self, self.db, product, on_save=self.refresh_products)

    # ===================== ประวัติคำสั่งซื้อ =====================
    def build_orders_frame(self):
        self.tree = ttk.Treeview(self.orders_frame, columns=("id", "name", "phone", "date", "total", "payment", "items"), show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="ลูกค้า")
        self.tree.heading("phone", text="เบอร์")
        self.tree.heading("date", text="วันที่สั่ง")
        self.tree.heading("total", text="รวม")
        self.tree.heading("payment", text="สถานะ")
        self.tree.heading("items", text="สินค้า")
        self.tree.pack(fill="both", expand=True)

        self.tree.column("items", width=200)
        self.tree.bind("<Double-1>", self.show_order_details)

    def load_orders(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        orders = self.db.get_all_orders_with_items()
        for o in orders:
            #  ลบ .0 ในชื่อสินค้า เช่น "฿120.0" → "฿120"
            items_text = re.sub(r"\.0(?!\d)", "", o[7]) if len(o) > 7 and o[7] else ""
            short_items = (items_text[:20] + "...") if len(items_text) > 20 else items_text
            total_int = int(float(o[5])) if o[5] else 0
            self.tree.insert("", "end", values=(o[0], o[1], o[2], o[4], f"{total_int:,} บาท", o[6], short_items))

    def show_order_details(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        order_id = values[0]
        items = self.db.get_order_items(order_id)
        #  ไม่มีทศนิยม
        details = "\n".join([f"{name} ฿{int(price):,} x{qty} = {int(price*qty):,} บาท" for name, price, qty in items])

        popup = ctk.CTkToplevel(self)
        popup.title(f"Order ID {order_id} รายละเอียดสินค้า")
        popup.geometry("400x300")
        lbl = ctk.CTkLabel(popup, text=details, justify="left", anchor="nw")
        lbl.pack(fill="both", expand=True, padx=10, pady=10)

    # ===================== รายงานยอดขาย =====================
    def build_report_frame(self):
        mode_frame = ctk.CTkFrame(self.report_frame, fg_color="transparent")
        mode_frame.pack(pady=10)

        ctk.CTkLabel(mode_frame, text="เลือกโหมดรายงาน:", font=("Arial", 14, "bold")).pack(side="left", padx=5)
        self.mode_option = ctk.CTkOptionMenu(mode_frame, values=["รายวัน", "รายเดือน", "รายปี"],
                                             command=lambda _: self.update_date_selectors())
        self.mode_option.pack(side="left", padx=5)
        self.mode_option.set("รายวัน")

        self.filter_frame = ctk.CTkFrame(self.report_frame, fg_color="transparent")
        self.filter_frame.pack(pady=5)

        self.day_label = ctk.CTkLabel(self.filter_frame, text="วัน")
        self.day_box = ctk.CTkOptionMenu(self.filter_frame, values=[f"{i:02d}" for i in range(1, 32)])
        self.month_label = ctk.CTkLabel(self.filter_frame, text="เดือน")
        self.month_box = ctk.CTkOptionMenu(self.filter_frame, values=[f"{i:02d}" for i in range(1, 13)])
        self.year_label = ctk.CTkLabel(self.filter_frame, text="ปี")
        self.year_box = ctk.CTkOptionMenu(self.filter_frame, values=["2023", "2024", "2025"])

        ctk.CTkButton(self.report_frame, text="ดูรายงาน", fg_color="#2980b9",
                      command=self.load_report).pack(pady=10)

        self.report_tree = ttk.Treeview(self.report_frame,
                                        columns=("date", "customers", "products", "total_sales"),
                                        show="headings")
        self.report_tree.heading("date", text="วันที่/เดือน/ปี")
        self.report_tree.heading("customers", text="ลูกค้า")
        self.report_tree.heading("products", text="สินค้า")
        self.report_tree.heading("total_sales", text="ยอดรวม (บาท)")
        self.report_tree.pack(fill="both", expand=True, pady=10)

        self.report_tree.column("customers", width=150)
        self.report_tree.column("products", width=300)

        self.summary_label = ctk.CTkLabel(self.report_frame, text="ยอดรวมทั้งหมด: 0 บาท", font=("Arial", 14, "bold"))
        self.summary_label.pack(pady=5)

        self.update_date_selectors()

    def update_date_selectors(self):
        mode = self.mode_option.get()
        for widget in self.filter_frame.winfo_children():
            widget.pack_forget()

        if mode == "รายวัน":
            self.day_label.pack(side="left", padx=2)
            self.day_box.pack(side="left", padx=5)
            self.month_label.pack(side="left", padx=2)
            self.month_box.pack(side="left", padx=5)
            self.year_label.pack(side="left", padx=2)
            self.year_box.pack(side="left", padx=5)
        elif mode == "รายเดือน":
            self.month_label.pack(side="left", padx=2)
            self.month_box.pack(side="left", padx=5)
            self.year_label.pack(side="left", padx=2)
            self.year_box.pack(side="left", padx=5)
        elif mode == "รายปี":
            self.year_label.pack(side="left", padx=2)
            self.year_box.pack(side="left", padx=5)

    def load_report(self):
        mode = self.mode_option.get()
        year = self.year_box.get()
        month = self.month_box.get() if mode in ["รายวัน", "รายเดือน"] else None
        day = self.day_box.get() if mode == "รายวัน" else None

        for row in self.report_tree.get_children():
            self.report_tree.delete(row)

        if mode == "รายวัน":
            results = self.db.get_sales_report_with_names("daily", day=day, month=month, year=year)
        elif mode == "รายเดือน":
            results = self.db.get_sales_report_with_names("monthly", month=month, year=year)
        elif mode == "รายปี":
            results = self.db.get_sales_report_with_names("yearly", year=year)
        else:
            results = []

        total_sales_sum = 0
        for r in results:
            date_str = r[0]
            customers = r[1] if r[1] else ""
            # ตัด .0 ออกตรงสินค้า
            products = re.sub(r"\.0(?!\d)", "", r[2]) if len(r) > 2 and r[2] else ""
            total_sales = int(float(r[3])) if len(r) > 3 else 0
            total_sales_sum += total_sales
            self.report_tree.insert("", "end", values=(date_str, customers, products, f"{total_sales:,} บาท"))

        self.summary_label.configure(text=f"ยอดรวมทั้งหมด: {total_sales_sum:,} บาท")


# ===================== ฟอร์มแก้ไขสินค้า =====================
class EditProductForm(ctk.CTkToplevel):
    def __init__(self, master, db, product, on_save=None):
        super().__init__(master)
        self.db = db
        self.product = product
        self.on_save = on_save
        self.image_path = product[4]

        self.title(f"แก้ไขสินค้า ID:{product[0]}")
        self.geometry("400x600")
        self.grab_set()

        self.name_entry = ctk.CTkEntry(self, width=300)
        self.name_entry.pack(pady=5)
        self.name_entry.insert(0, product[1])

        self.price_entry = ctk.CTkEntry(self, width=300)
        self.price_entry.pack(pady=5)
        self.price_entry.insert(0, str(int(product[2])))

        self.stock_entry = ctk.CTkEntry(self, width=300)
        self.stock_entry.pack(pady=5)
        self.stock_entry.insert(0, str(int(product[3])))

        self.category_entry = ctk.CTkEntry(self, width=300)
        self.category_entry.pack(pady=5)
        self.category_entry.insert(0, product[5])

        self.desc_entry = ctk.CTkEntry(self, width=300)
        self.desc_entry.pack(pady=5)
        self.desc_entry.insert(0, product[6])

        self.img_label = ctk.CTkLabel(self)
        self.img_label.pack(pady=10)
        self.load_image(self.image_path)

        ctk.CTkButton(self, text="เลือกรูปใหม่", command=self.browse_image).pack(pady=5)
        ctk.CTkButton(self, text="บันทึกการแก้ไข", fg_color="green", command=self.save).pack(pady=10)

    def load_image(self, path):
        if path and os.path.exists(path):
            img = Image.open(path).resize((150, 150))
            self.photo = ImageTk.PhotoImage(img)
            self.img_label.configure(image=self.photo, text="")
        else:
            self.img_label.configure(image="", text="ไม่มีรูป")

    def browse_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg")])
        if path:
            self.image_path = path
            self.load_image(path)

    def save(self):
        name = self.name_entry.get()
        price = self.price_entry.get()
        stock = self.stock_entry.get()
        category = self.category_entry.get()
        desc = self.desc_entry.get()

        if not name or not price or not stock or not category:
            messagebox.showerror("ผิดพลาด", "กรุณากรอกข้อมูลให้ครบ")
            return
        try:
            price = float(price)
            stock = int(stock)
        except ValueError:
            messagebox.showerror("ผิดพลาด", "กรุณากรอกตัวเลขในราคาและสต็อก")
            return

        if self.image_path != self.product[4]:
            if os.path.dirname(os.path.abspath(self.image_path)) == os.path.abspath("images"):
                image_to_save = self.image_path
            else:
                ext = os.path.splitext(self.image_path)[1]
                new_filename = f"{uuid.uuid4()}{ext}"
                dest_path = os.path.join("images", new_filename)
                shutil.copy2(self.image_path, dest_path)
                image_to_save = dest_path
        else:
            image_to_save = self.product[4]

        self.db.update_product(
            self.product[0], name, price, stock, image_to_save, category, desc
        )
        messagebox.showinfo("สำเร็จ", f"แก้ไขสินค้า ID {self.product[0]} สำเร็จ")
        if self.on_save:
            self.on_save()
        self.destroy()

