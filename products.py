import customtkinter as ctk
import sqlite3

from database import get_connection
from tkinter import messagebox


# =====================================================
# رنگ‌بندی
# =====================================================

BG_COLOR = "#EEF1FF"
CARD_COLOR = "#FFFFFF"
TEXT_COLOR = "#172033"
SECONDARY_COLOR = "#667085"
BORDER_COLOR = "#E3E8F2"

BLUE_COLOR = "#5278C8"
BLUE_HOVER = "#3F62AA"

GREEN_COLOR = "#438B68"
GREEN_HOVER = "#347553"

RED_COLOR = "#D16B68"
RED_HOVER = "#B95350"

LOW_STOCK_BG = "#FFF0EF"
NORMAL_STOCK_BG = "#EDF6F0"

FONT = "A Iranian Sans"


class Products(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color=BG_COLOR,
            corner_radius=0
        )

        self.editing_product_id = None

        # هماهنگ‌سازی اطلاعات قدیمی با ساختار جدید
        self.migrate_old_products()

        # =================================================
        # عنوان صفحه
        # =================================================

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(22, 12)
        )

        ctk.CTkLabel(
            header,
            text="مدیریت محصولات",
            font=(FONT, 27, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e")

        ctk.CTkLabel(
            header,
            text="ثبت، ویرایش و مدیریت موجودی محصولات فروشگاه",
            font=(FONT, 12),
            text_color=SECONDARY_COLOR
        ).pack(
            anchor="e",
            pady=(5, 0)
        )

        # =================================================
        # فرم اطلاعات محصول
        # =================================================

        form = ctk.CTkFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=20,
            border_width=1,
            border_color=BORDER_COLOR
        )

        form.pack(
            fill="x",
            padx=22,
            pady=(8, 12)
        )

        form.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        ctk.CTkLabel(
            form,
            text="اطلاعات محصول",
            font=(FONT, 18, "bold"),
            text_color=TEXT_COLOR
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="e",
            padx=20,
            pady=(18, 10)
        )

        # تنظیمات ظاهری مشترک فیلدها
        entry_style = {
            "width": 220,
            "height": 43,
            "font": (FONT, 13),
            "fg_color": "#FAFBFF",
            "text_color": TEXT_COLOR,
            "placeholder_text_color": "#98A2B3",
            "border_color": BORDER_COLOR,
            "corner_radius": 11,
            "border_width": 1
        }

        # ---------------- ردیف اول ----------------

        self.name_entry = ctk.CTkEntry(
            form,
            placeholder_text="نام محصول",
            **entry_style
        )

        self.name_entry.grid(
            row=1,
            column=3,
            padx=10,
            pady=9
        )

        self.category_entry = ctk.CTkEntry(
            form,
            placeholder_text="دسته‌بندی",
            **entry_style
        )

        self.category_entry.grid(
            row=1,
            column=2,
            padx=10,
            pady=9
        )

        self.barcode_entry = ctk.CTkEntry(
            form,
            placeholder_text="بارکد (اختیاری)",
            **entry_style
        )

        self.barcode_entry.grid(
            row=1,
            column=1,
            padx=10,
            pady=9
        )

        # نوع اصلی محصول:
        # عددی یعنی موجودی بر اساس تعداد تکی است.
        # کیلو یعنی موجودی بر اساس کیلوگرم است.
        self.unit_menu = ctk.CTkOptionMenu(
            form,
            values=["عدد", "کیلو"],
            command=self.on_unit_change,
            width=220,
            height=43,
            font=(FONT, 13),
            dropdown_font=(FONT, 13),
            fg_color=BLUE_COLOR,
            button_color=BLUE_HOVER,
            button_hover_color=BLUE_HOVER,
            text_color="#FFFFFF",
            corner_radius=11
        )

        self.unit_menu.set("عدد")

        self.unit_menu.grid(
            row=1,
            column=0,
            padx=10,
            pady=9
        )

        # ---------------- ردیف دوم ----------------

        self.purchase_price_entry = ctk.CTkEntry(
            form,
            placeholder_text="قیمت خرید هر عدد",
            **entry_style
        )

        self.purchase_price_entry.grid(
            row=2,
            column=3,
            padx=10,
            pady=9
        )

        self.price_entry = ctk.CTkEntry(
            form,
            placeholder_text="قیمت فروش هر عدد",
            **entry_style
        )

        self.price_entry.grid(
            row=2,
            column=2,
            padx=10,
            pady=9
        )

        self.stock_entry = ctk.CTkEntry(
            form,
            placeholder_text="موجودی کل (تعداد تکی)",
            **entry_style
        )

        self.stock_entry.grid(
            row=2,
            column=1,
            padx=10,
            pady=9
        )

        self.min_stock_entry = ctk.CTkEntry(
            form,
            placeholder_text="حداقل موجودی (تعداد تکی)",
            **entry_style
        )

        self.min_stock_entry.grid(
            row=2,
            column=0,
            padx=10,
            pady=9
        )

        # ---------------- تعداد داخل باکس ----------------

        self.box_count_entry = ctk.CTkEntry(
            form,
            placeholder_text="تعداد عدد داخل هر باکس",
            **entry_style
        )

        self.box_count_entry.grid(
            row=3,
            column=2,
            padx=10,
            pady=9
        )

        # ---------------- تعداد داخل کارتن ----------------

        self.carton_count_entry = ctk.CTkEntry(
            form,
            placeholder_text="تعداد عدد داخل هر کارتن",
            **entry_style
        )

        self.carton_count_entry.grid(
            row=3,
            column=1,
            padx=10,
            pady=9
        )

        self.package_hint = ctk.CTkLabel(
            form,
            text="تعداد داخل باکس و کارتن را جداگانه وارد کنید.",
            font=(FONT, 11),
            text_color=SECONDARY_COLOR
        )

        self.package_hint.grid(
            row=4,
            column=0,
            columnspan=4,
            pady=(0, 5)
        )

        # ---------------- دکمه ثبت ----------------

        self.save_button = ctk.CTkButton(
            form,
            text="ثبت محصول",
            command=self.add_product,
            width=190,
            height=45,
            font=(FONT, 14, "bold"),
            fg_color=GREEN_COLOR,
            hover_color=GREEN_HOVER,
            text_color="#FFFFFF",
            corner_radius=12
        )

        self.save_button.grid(
            row=5,
            column=0,
            columnspan=4,
            pady=(12, 20)
        )

        self.on_unit_change("عدد")

        # =================================================
        # فهرست محصولات
        # =================================================

        self.products_frame = ctk.CTkScrollableFrame(
            self,
            label_text="فهرست محصولات",
            label_font=(FONT, 18, "bold"),
            label_text_color=TEXT_COLOR,
            fg_color=CARD_COLOR,
            corner_radius=20,
            border_width=1,
            border_color=BORDER_COLOR
        )

        self.products_frame.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(5, 18)
        )

        self.show_products()

    # =====================================================
    # سازگاری محصولات قدیمی
    # =====================================================

    def migrate_old_products(self):

        connection = get_connection()

        try:

            columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(products)"
                ).fetchall()
            }

            # اطمینان از وجود ستون‌های جدید
            if "items_per_box" not in columns:

                connection.execute("""
                    ALTER TABLE products
                    ADD COLUMN items_per_box INTEGER DEFAULT 1
                """)

            if "items_per_carton" not in columns:

                connection.execute("""
                    ALTER TABLE products
                    ADD COLUMN items_per_carton INTEGER DEFAULT 1
                """)

            # انتقال اطلاعات بسته‌بندی قدیمی
            # محصول قدیمی باکس بوده است.
            connection.execute("""
                UPDATE products
                SET
                    items_per_box = CASE
                        WHEN COALESCE(items_per_box, 1) = 1
                        THEN COALESCE(items_per_package, 1)
                        ELSE items_per_box
                    END,
                    unit = 'عدد'
                WHERE unit = 'باکس'
            """)

            # محصول قدیمی کارتنی بوده است.
            connection.execute("""
                UPDATE products
                SET
                    items_per_carton = CASE
                        WHEN COALESCE(items_per_carton, 1) = 1
                        THEN COALESCE(items_per_package, 1)
                        ELSE items_per_carton
                    END,
                    unit = 'عدد'
                WHERE unit = 'کارتن'
            """)

            connection.commit()

        except sqlite3.Error as error:

            connection.rollback()

            messagebox.showerror(
                "خطای دیتابیس",
                f"هماهنگ‌سازی محصولات قدیمی انجام نشد:\n{error}"
            )

        finally:
            connection.close()

    # =====================================================
    # تغییر فرم بر اساس نوع محصول
    # =====================================================

    def on_unit_change(self, selected_unit):

        if selected_unit == "کیلو":

            self.purchase_price_entry.configure(
                placeholder_text="قیمت خرید هر کیلوگرم"
            )

            self.price_entry.configure(
                placeholder_text="قیمت فروش هر کیلوگرم"
            )

            self.stock_entry.configure(
                placeholder_text="موجودی فعلی (کیلوگرم)"
            )

            self.min_stock_entry.configure(
                placeholder_text="حداقل موجودی (کیلوگرم)"
            )

            self.box_count_entry.grid_remove()
            self.carton_count_entry.grid_remove()
            self.package_hint.grid_remove()

        else:

            self.purchase_price_entry.configure(
                placeholder_text="قیمت خرید هر عدد"
            )

            self.price_entry.configure(
                placeholder_text="قیمت فروش هر عدد"
            )

            self.stock_entry.configure(
                placeholder_text="موجودی کل (تعداد تکی)"
            )

            self.min_stock_entry.configure(
                placeholder_text="حداقل موجودی (تعداد تکی)"
            )

            self.box_count_entry.grid()
            self.carton_count_entry.grid()
            self.package_hint.grid()

    # =====================================================
    # دریافت و اعتبارسنجی اطلاعات فرم
    # =====================================================

    def get_form_data(self):

        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        barcode = self.barcode_entry.get().strip()

        unit = self.unit_menu.get()

        purchase_text = self.purchase_price_entry.get().strip()
        price_text = self.price_entry.get().strip()
        stock_text = self.stock_entry.get().strip()
        min_stock_text = self.min_stock_entry.get().strip()

        box_text = self.box_count_entry.get().strip()
        carton_text = self.carton_count_entry.get().strip()

        if not name or not price_text or not stock_text:

            messagebox.showwarning(
                "اطلاعات ناقص",
                "نام محصول، قیمت فروش و موجودی الزامی هستند."
            )

            return None

        try:

            price = float(price_text)

            purchase_price = (
                float(purchase_text)
                if purchase_text else 0
            )

            if unit == "کیلو":

                stock = float(stock_text)

                min_stock = (
                    float(min_stock_text)
                    if min_stock_text else 0
                )

                items_per_box = 1
                items_per_carton = 1

            else:

                stock = int(stock_text)

                min_stock = (
                    int(min_stock_text)
                    if min_stock_text else 0
                )

                items_per_box = (
                    int(box_text)
                    if box_text else 1
                )

                items_per_carton = (
                    int(carton_text)
                    if carton_text else 1
                )

                if items_per_box <= 0 or items_per_carton <= 0:
                    raise ValueError

            if (
                price < 0
                or purchase_price < 0
                or stock < 0
                or min_stock < 0
            ):
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "اطلاعات نامعتبر",
                "لطفاً اطلاعات را به‌صورت عدد معتبر وارد کنید.\n\n"
                "موجودی محصولات عددی باید عدد صحیح باشد.\n"
                "موجودی محصولات وزنی می‌تواند اعشاری باشد.\n"
                "تعداد داخل باکس و کارتن باید عدد صحیح و مثبت باشد."
            )

            return None

        return (
            name,
            category,
            barcode or None,
            unit,
            purchase_price,
            price,
            stock,
            min_stock,
            items_per_box,
            items_per_carton
        )

    # =====================================================
    # ثبت محصول
    # =====================================================

    def add_product(self):

        data = self.get_form_data()

        if data is None:
            return

        if self.editing_product_id is not None:

            self.update_product(data)
            return

        connection = get_connection()

        try:

            connection.execute("""
                INSERT INTO products (
                    name,
                    category,
                    barcode,
                    unit,
                    purchase_price,
                    price,
                    stock,
                    min_stock,
                    items_per_box,
                    items_per_carton
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, data)

            connection.commit()

        except sqlite3.Error as error:

            messagebox.showerror(
                "خطای دیتابیس",
                str(error)
            )

            return

        finally:
            connection.close()

        self.clear_form()
        self.show_products()

        messagebox.showinfo(
            "ثبت موفق",
            "محصول با موفقیت ثبت شد."
        )

    # =====================================================
    # دریافت اطلاعات محصول برای ویرایش
    # =====================================================

    def edit_product(self, product_id):

        connection = get_connection()

        try:

            product = connection.execute("""
                SELECT
                    name,
                    category,
                    barcode,
                    unit,
                    purchase_price,
                    price,
                    stock,
                    min_stock,
                    items_per_box,
                    items_per_carton
                FROM products
                WHERE id = ?
            """, (product_id,)).fetchone()

        except sqlite3.Error as error:

            messagebox.showerror(
                "خطای دیتابیس",
                str(error)
            )

            return

        finally:
            connection.close()

        if product is None:
            return

        self.clear_form()

        unit = product[3] or "عدد"

        self.unit_menu.set(unit)
        self.on_unit_change(unit)

        entries = [
            self.name_entry,
            self.category_entry,
            self.barcode_entry,
            self.purchase_price_entry,
            self.price_entry,
            self.stock_entry,
            self.min_stock_entry,
            self.box_count_entry,
            self.carton_count_entry
        ]

        values = [
            product[0],
            product[1],
            product[2],
            product[4],
            product[5],
            product[6],
            product[7],
            product[8],
            product[9]
        ]

        for entry, value in zip(entries, values):

            entry.delete(0, "end")

            if value is not None:
                entry.insert(0, str(value))

        self.editing_product_id = product_id

        self.save_button.configure(
            text="ذخیره تغییرات",
            fg_color=BLUE_COLOR,
            hover_color=BLUE_HOVER
        )

    # =====================================================
    # ذخیره تغییرات محصول
    # =====================================================

    def update_product(self, data):

        connection = get_connection()

        try:

            connection.execute("""
                UPDATE products
                SET
                    name = ?,
                    category = ?,
                    barcode = ?,
                    unit = ?,
                    purchase_price = ?,
                    price = ?,
                    stock = ?,
                    min_stock = ?,
                    items_per_box = ?,
                    items_per_carton = ?
                WHERE id = ?
            """, data + (self.editing_product_id,))

            connection.commit()

        except sqlite3.Error as error:

            messagebox.showerror(
                "خطای دیتابیس",
                str(error)
            )

            return

        finally:
            connection.close()

        self.editing_product_id = None

        self.save_button.configure(
            text="ثبت محصول",
            fg_color=GREEN_COLOR,
            hover_color=GREEN_HOVER
        )

        self.clear_form()
        self.show_products()

        messagebox.showinfo(
            "ویرایش موفق",
            "اطلاعات محصول با موفقیت ویرایش شد."
        )

    # =====================================================
    # پاک کردن فرم
    # =====================================================

    def clear_form(self):

        entries = [
            self.name_entry,
            self.category_entry,
            self.barcode_entry,
            self.purchase_price_entry,
            self.price_entry,
            self.stock_entry,
            self.min_stock_entry,
            self.box_count_entry,
            self.carton_count_entry
        ]

        for entry in entries:
            entry.delete(0, "end")

        self.unit_menu.set("عدد")
        self.on_unit_change("عدد")

    # =====================================================
    # نمایش فهرست محصولات
    # =====================================================

    def show_products(self):

        for widget in self.products_frame.winfo_children():
            widget.destroy()

        connection = get_connection()

        try:

            products = connection.execute("""
                SELECT
                    id,
                    name,
                    category,
                    barcode,
                    unit,
                    purchase_price,
                    price,
                    stock,
                    min_stock,
                    items_per_box,
                    items_per_carton
                FROM products
                ORDER BY id DESC
            """).fetchall()

            if not products:

                ctk.CTkLabel(
                    self.products_frame,
                    text="هنوز محصولی ثبت نشده است.",
                    font=(FONT, 15, "bold"),
                    text_color=SECONDARY_COLOR
                ).pack(pady=35)

                return

            for product in products:

                product_id = product[0]
                name = product[1]
                category = product[2] or "بدون دسته‌بندی"
                barcode = product[3] or "ندارد"
                unit = product[4] or "عدد"

                purchase_price = product[5] or 0
                price = product[6] or 0
                stock = product[7] or 0
                min_stock = product[8] or 0

                items_per_box = product[9] or 1
                items_per_carton = product[10] or 1

                # ---------------- نمایش بسته‌بندی ----------------

                if unit == "عدد":

                    package_text = (
                        f"هر باکس: {items_per_box} عدد"
                        f"    |    "
                        f"هر کارتن: {items_per_carton} عدد"
                    )

                    stock_display = f"{int(stock)} عدد"
                    min_stock_display = f"{int(min_stock)} عدد"

                else:

                    package_text = "محصول وزنی"

                    stock_display = f"{stock:g} کیلوگرم"
                    min_stock_display = f"{min_stock:g} کیلوگرم"

                # ---------------- قیمت‌ها ----------------

                price_unit = "هر کیلوگرم" if unit == "کیلو" else "هر عدد"

                purchase_text = f"{purchase_price:,.0f}"

                # ---------------- وضعیت موجودی ----------------

                if stock <= min_stock:

                    stock_status = "موجودی کم"
                    status_color = RED_COLOR
                    row_color = LOW_STOCK_BG

                else:

                    stock_status = "موجودی مناسب"
                    status_color = GREEN_COLOR
                    row_color = NORMAL_STOCK_BG

                # =================================================
                # کارت محصول
                # =================================================

                row = ctk.CTkFrame(
                    self.products_frame,
                    fg_color=row_color,
                    corner_radius=17,
                    border_width=1,
                    border_color=BORDER_COLOR
                )

                row.pack(
                    fill="x",
                    padx=14,
                    pady=9
                )

                # عنوان محصول

                top_row = ctk.CTkFrame(
                    row,
                    fg_color="transparent"
                )

                top_row.pack(
                    fill="x",
                    padx=18,
                    pady=(13, 5)
                )

                ctk.CTkLabel(
                    top_row,
                    text=name,
                    font=(FONT, 16, "bold"),
                    text_color=TEXT_COLOR
                ).pack(side="right")

                ctk.CTkLabel(
                    top_row,
                    text=stock_status,
                    font=(FONT, 11, "bold"),
                    text_color=status_color,
                    fg_color="#FFFFFF",
                    corner_radius=8
                ).pack(
                    side="left",
                    padx=5,
                    ipadx=10,
                    ipady=5
                )

                # اطلاعات محصول

                details = (
                    f"شناسه: {product_id}    |    "
                    f"دسته‌بندی: {category}    |    "
                    f"نوع: {unit}\n"
                    f"بارکد: {barcode}\n"
                    f"{package_text}\n"
                    f"قیمت خرید {price_unit}: {purchase_text}"
                    f"    |    "
                    f"قیمت فروش {price_unit}: {price:,.0f}\n"
                    f"موجودی کل: {stock_display}\n"
                    f"حداقل موجودی: {min_stock_display}"
                )

                ctk.CTkLabel(
                    row,
                    text=details,
                    font=(FONT, 12),
                    text_color=TEXT_COLOR,
                    justify="right",
                    anchor="e",
                    wraplength=1000
                ).pack(
                    fill="x",
                    padx=20,
                    pady=(5, 12)
                )

                # دکمه‌ها

                buttons = ctk.CTkFrame(
                    row,
                    fg_color="transparent"
                )

                buttons.pack(
                    pady=(0, 13)
                )

                ctk.CTkButton(
                    buttons,
                    text="ویرایش",
                    width=110,
                    height=36,
                    font=(FONT, 12, "bold"),
                    fg_color=BLUE_COLOR,
                    hover_color=BLUE_HOVER,
                    corner_radius=10,
                    command=lambda p=product_id: self.edit_product(p)
                ).pack(
                    side="right",
                    padx=5
                )

                ctk.CTkButton(
                    buttons,
                    text="حذف",
                    width=110,
                    height=36,
                    font=(FONT, 12, "bold"),
                    fg_color=RED_COLOR,
                    hover_color=RED_HOVER,
                    corner_radius=10,
                    command=lambda p=product_id: self.delete_product(p)
                ).pack(
                    side="right",
                    padx=5
                )

        except sqlite3.Error as error:

            messagebox.showerror(
                "خطای دیتابیس",
                str(error)
            )

        finally:
            connection.close()

    # =====================================================
    # حذف محصول
    # =====================================================

    def delete_product(self, product_id):

        answer = messagebox.askyesno(
            "حذف محصول",
            "آیا مطمئنی می‌خواهی این محصول حذف شود؟"
        )

        if not answer:
            return

        connection = get_connection()

        try:

            connection.execute(
                "DELETE FROM products WHERE id = ?",
                (product_id,)
            )

            connection.commit()

        except sqlite3.Error as error:

            connection.rollback()

            messagebox.showerror(
                "خطا در حذف",
                "این محصول ممکن است در سوابق فروش یا خرید استفاده شده باشد.\n"
                "جزئیات:\n" + str(error)
            )

            return

        finally:
            connection.close()

        if self.editing_product_id == product_id:

            self.editing_product_id = None

            self.save_button.configure(
                text="ثبت محصول",
                fg_color=GREEN_COLOR,
                hover_color=GREEN_HOVER
            )

            self.clear_form()

        self.show_products()

        messagebox.showinfo(
            "حذف موفق",
            "محصول با موفقیت حذف شد."
        )
