
import customtkinter as ctk
import sqlite3
import html
import webbrowser

from datetime import datetime
from pathlib import Path
from database import get_connection, get_store_name
from tkinter import messagebox


# =====================================================
# تنظیمات ظاهری
# =====================================================

FONT = "A Iranian Sans"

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

ENTRY_BG = "#FAFBFF"

BASE_DIR = Path(__file__).resolve().parent
RECEIPTS_DIR = BASE_DIR / "receipts"


# =====================================================
# تبدیل تاریخ میلادی به شمسی
# =====================================================

def gregorian_to_jalali(gy, gm, gd):

    g_days_in_month = [
        31, 28, 31, 30, 31, 30,
        31, 31, 30, 31, 30, 31
    ]

    j_days_in_month = [
        31, 31, 31, 31, 31, 31,
        30, 30, 30, 30, 30, 29
    ]

    gy2 = gy - 1600
    gm2 = gm - 1

    g_day_no = (
        365 * gy2
        + (gy2 + 3) // 4
        - (gy2 + 99) // 100
        + (gy2 + 399) // 400
    )

    for i in range(gm2):
        g_day_no += g_days_in_month[i]

    if gm2 > 1 and (
        gy % 4 == 0 and (
            gy % 100 != 0 or gy % 400 == 0
        )
    ):
        g_day_no += 1

    g_day_no += gd - 1

    j_day_no = g_day_no - 79

    j_np = j_day_no // 12053
    j_day_no %= 12053

    jy = 979 + 33 * j_np + 4 * (j_day_no // 1461)
    j_day_no %= 1461

    if j_day_no >= 366:
        jy += (j_day_no - 1) // 365
        j_day_no = (j_day_no - 1) % 365

    jm = 0

    for i in range(11):
        if j_day_no < j_days_in_month[i]:
            jm = i + 1
            break

        j_day_no -= j_days_in_month[i]

    if jm == 0:
        jm = 12

    jd = j_day_no + 1

    return jy, jm, jd


def format_jalali_datetime(value):

    if not value:
        return "تاریخ نامشخص"

    value = str(value).strip()

    try:
        dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        show_time = True

    except ValueError:
        try:
            dt = datetime.strptime(value[:10], "%Y-%m-%d")
            show_time = False

        except ValueError:
            return value

    jy, jm, jd = gregorian_to_jalali(
        dt.year,
        dt.month,
        dt.day
    )

    jalali_date = f"{jy:04d}/{jm:02d}/{jd:02d}"

    if show_time:
        return f"{jalali_date} - {dt.strftime('%H:%M:%S')}"

    return jalali_date


class Sales(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color=BG_COLOR, corner_radius=0)

        self.cart = {}
        self.scan_job = None
        self.scan_delay = 180

        self.page = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_COLOR,
            corner_radius=0
        )
        self.page.pack(fill="both", expand=True)

        header = ctk.CTkFrame(
            self.page,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=25, pady=(22, 12))

        ctk.CTkLabel(
            header,
            text="مدیریت فروش",
            font=(FONT, 27, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e")

        ctk.CTkLabel(
            header,
            text="صندوق فروشگاهی؛ اسکن کالا، مشاهده فاکتور و ثبت فروش",
            font=(FONT, 12),
            text_color=SECONDARY_COLOR
        ).pack(anchor="e", pady=(5, 0))

        self.create_scan_form()
        self.create_checkout_area()
        self.refresh_cart()
        self.refresh_daily_sales()

        self.product_entry.focus_set()

    # =====================================================
    # ابزار ساخت ورودی
    # =====================================================

    def create_entry(self, parent, placeholder):
        return ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=42,
            font=(FONT, 13),
            justify="right",
            fg_color=ENTRY_BG,
            text_color=TEXT_COLOR,
            placeholder_text_color="#98A2B3",
            border_color=BORDER_COLOR,
            border_width=1,
            corner_radius=10
        )

    # =====================================================
    # بخش اسکن بارکد و جست‌وجوی دستی
    # =====================================================

    def create_scan_form(self):

        self.scan_card = ctk.CTkFrame(
            self.page,
            fg_color=CARD_COLOR,
            corner_radius=18,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.scan_card.pack(fill="x", padx=22, pady=10)

        ctk.CTkLabel(
            self.scan_card,
            text="افزودن کالا به فاکتور",
            font=(FONT, 19, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e", padx=20, pady=(17, 10))

        ctk.CTkLabel(
            self.scan_card,
            text="اسکن بارکد محصول",
            font=(FONT, 12, "bold"),
            text_color=BLUE_COLOR
        ).pack(anchor="e", padx=20, pady=(3, 5))

        self.product_entry = self.create_entry(
            self.scan_card,
            "بارکد محصول را اسکن کنید..."
        )
        self.product_entry.pack(fill="x", padx=18, pady=(3, 5))
        self.product_entry.bind("<KeyRelease>", self.on_barcode_typing)
        self.product_entry.bind("<Return>", self.process_scan)

        self.scan_status = ctk.CTkLabel(
            self.scan_card,
            text="آماده دریافت بارکد",
            font=(FONT, 11),
            text_color=SECONDARY_COLOR
        )
        self.scan_status.pack(anchor="e", padx=20, pady=(3, 8))

        ctk.CTkFrame(
            self.scan_card,
            height=1,
            fg_color=BORDER_COLOR
        ).pack(fill="x", padx=18, pady=5)

        ctk.CTkLabel(
            self.scan_card,
            text="جست‌وجوی دستی محصول",
            font=(FONT, 12, "bold"),
            text_color=GREEN_COLOR
        ).pack(anchor="e", padx=20, pady=(5, 5))

        manual_row = ctk.CTkFrame(
            self.scan_card,
            fg_color="transparent"
        )
        manual_row.pack(fill="x", padx=18, pady=(3, 16))

        self.manual_entry = self.create_entry(
            manual_row,
            "نام محصول را وارد کنید..."
        )
        self.manual_entry.pack(
            side="right",
            fill="x",
            expand=True,
            padx=(8, 0)
        )
        self.manual_entry.bind("<Return>", self.manual_enter)

        ctk.CTkButton(
            manual_row,
            text="افزودن کالا",
            width=125,
            height=42,
            font=(FONT, 12, "bold"),
            fg_color=GREEN_COLOR,
            hover_color=GREEN_HOVER,
            corner_radius=10,
            command=self.add_manual_product
        ).pack(side="right")

    def manual_enter(self, event=None):
        self.add_manual_product()
        return "break"

    # =====================================================
    # تشخیص پایان اسکن بارکد
    # =====================================================

    def on_barcode_typing(self, event=None):

        if self.scan_job is not None:
            self.after_cancel(self.scan_job)
            self.scan_job = None

        self.scan_job = self.after(
            self.scan_delay,
            self.process_scan
        )

    def process_scan(self, event=None):

        if self.scan_job is not None:
            self.after_cancel(self.scan_job)
            self.scan_job = None

        search_text = self.product_entry.get().strip()

        if not search_text:
            return "break"

        self.product_entry.delete(0, "end")
        self.add_product_to_cart(search_text)
        self.product_entry.focus_set()

        return "break"

    def add_manual_product(self):

        search_text = self.manual_entry.get().strip()

        if not search_text:
            return

        success = self.add_product_to_cart(search_text)

        if success:
            self.manual_entry.delete(0, "end")

        self.manual_entry.focus_set()

    # =====================================================
    # جست‌وجوی کالا با بارکد یا نام
    # =====================================================

    def add_product_to_cart(self, search_text):

        connection = get_connection()

        try:
            matches = connection.execute(
                """
                SELECT
                    id, name, unit, stock, price,
                    purchase_price, items_per_package, barcode
                FROM products
                WHERE barcode = ? OR name = ?
                ORDER BY
                    CASE WHEN barcode = ? THEN 0 ELSE 1 END,
                    id
                LIMIT 2
                """,
                (search_text, search_text, search_text)
            ).fetchall()

            if not matches:
                matches = connection.execute(
                    """
                    SELECT
                        id, name, unit, stock, price,
                        purchase_price, items_per_package, barcode
                    FROM products
                    WHERE name LIKE ?
                    ORDER BY name
                    LIMIT 2
                    """,
                    (f"%{search_text}%",)
                ).fetchall()

        except sqlite3.Error as error:
            messagebox.showerror("خطای دیتابیس", str(error))
            return False

        finally:
            connection.close()

        if not matches:
            self.scan_status.configure(
                text=f"کالای «{search_text}» پیدا نشد.",
                text_color=RED_COLOR
            )
            messagebox.showwarning(
                "کالا پیدا نشد",
                "کالای موردنظر در فهرست محصولات وجود ندارد."
            )
            return False

        if len(matches) > 1:
            self.scan_status.configure(
                text="چند کالا پیدا شد؛ لطفاً نام دقیق‌تر یا بارکد را وارد کنید.",
                text_color=RED_COLOR
            )
            messagebox.showwarning(
                "چند کالا پیدا شد",
                "لطفاً نام دقیق‌تر یا بارکد کالا را وارد کنید."
            )
            return False

        product = matches[0]
        product_id = product[0]
        product_name = product[1]
        unit = product[2] or "عدد"

        if product_id in self.cart:

            if unit == "کیلو":
                self.scan_status.configure(
                    text=f"«{product_name}» قبلاً اضافه شده؛ مقدار را در جدول وارد کنید.",
                    text_color=BLUE_COLOR
                )
            else:
                self.cart[product_id]["quantity"] += 1
                self.scan_status.configure(
                    text=f"یک عدد دیگر از «{product_name}» اضافه شد.",
                    text_color=GREEN_COLOR
                )

        else:
            self.cart[product_id] = {
                "product": product,
                "quantity": 0 if unit == "کیلو" else 1,
                # برای کالای وزنی، واحد اولیه کیلوگرم است؛ فروشنده می‌تواند گرم را انتخاب کند.
                "sale_unit": "کیلو" if unit == "کیلو" else unit
            }
            self.scan_status.configure(
                text=f"«{product_name}» به فاکتور اضافه شد.",
                text_color=GREEN_COLOR
            )

        self.refresh_cart()
        return True

    # =====================================================
    # ساخت بخش فاکتور و پنل فروش روزانه
    # =====================================================

    def create_checkout_area(self):

        self.checkout_area = ctk.CTkFrame(
            self.page,
            fg_color="transparent"
        )
        self.checkout_area.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(2, 18)
        )

        self.checkout_area.grid_columnconfigure(0, weight=4)
        self.checkout_area.grid_columnconfigure(1, weight=1)
        self.checkout_area.grid_rowconfigure(0, weight=1)

        self.cart_card = ctk.CTkFrame(
            self.checkout_area,
            fg_color=CARD_COLOR,
            corner_radius=18,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.cart_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        self.daily_card = ctk.CTkFrame(
            self.checkout_area,
            fg_color=CARD_COLOR,
            corner_radius=18,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.daily_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        self.create_cart_contents()
        self.create_daily_sales_panel()

    # =====================================================
    # جدول فاکتور جاری
    # =====================================================

    def create_cart_contents(self):

        ctk.CTkLabel(
            self.cart_card,
            text="فاکتور جاری",
            font=(FONT, 19, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e", padx=18, pady=(17, 10))

        self.cart_items_frame = ctk.CTkFrame(
            self.cart_card,
            fg_color="transparent"
        )
        self.cart_items_frame.pack(
            fill="x",
            expand=True,
            padx=12,
            pady=4
        )

        self.total_label = ctk.CTkLabel(
            self.cart_card,
            text="جمع کل فاکتور: ۰ تومان",
            font=(FONT, 18, "bold"),
            text_color=GREEN_COLOR
        )
        self.total_label.pack(anchor="e", padx=18, pady=(12, 8))

        self.save_button = ctk.CTkButton(
            self.cart_card,
            text="ثبت فاکتور",
            height=47,
            font=(FONT, 14, "bold"),
            fg_color=GREEN_COLOR,
            hover_color=GREEN_HOVER,
            corner_radius=11,
            command=self.finish_sale
        )
        self.save_button.pack(fill="x", padx=16, pady=(4, 8))

        ctk.CTkButton(
            self.cart_card,
            text="فاکتورهای قبلی و چاپ مجدد",
            height=42,
            font=(FONT, 12, "bold"),
            fg_color=BLUE_COLOR,
            hover_color=BLUE_HOVER,
            corner_radius=10,
            command=self.show_invoice_history
        ).pack(fill="x", padx=16, pady=(0, 17))

    # =====================================================
    # نمایش اقلام سبد خرید
    # =====================================================

    def refresh_cart(self):

        for widget in self.cart_items_frame.winfo_children():
            widget.destroy()

        if not self.cart:

            ctk.CTkLabel(
                self.cart_items_frame,
                text="هنوز کالایی اسکن نشده است.",
                font=(FONT, 13),
                text_color=SECONDARY_COLOR
            ).pack(pady=25)

        else:

            table = ctk.CTkFrame(
                self.cart_items_frame,
                fg_color="transparent"
            )
            table.pack(fill="x")

            columns = [
                ("حذف", 0.7),
                ("قیمت کل", 1.2),
                ("مقدار / واحد", 1.25),
                ("قیمت واحد", 1.1),
                ("بارکد", 1.1),
                ("نام کالا", 1.8)
            ]

            for col, (heading, weight) in enumerate(columns):
                table.grid_columnconfigure(col, weight=1)

                ctk.CTkLabel(
                    table,
                    text=heading,
                    font=(FONT, 10, "bold"),
                    text_color=SECONDARY_COLOR,
                    fg_color="#F1F4FC",
                    corner_radius=6,
                    height=32
                ).grid(
                    row=0,
                    column=col,
                    sticky="ew",
                    padx=2,
                    pady=(0, 5)
                )

            for row_index, (product_id, item) in enumerate(
                self.cart.items(),
                start=1
            ):

                product = item["product"]
                name = product[1]
                unit = product[2] or "عدد"
                price = float(product[4] or 0)
                barcode = product[7] or "—"
                quantity = item["quantity"]

                if unit == "کیلو":
                    sale_unit = item.get("sale_unit", "کیلو")
                    base_quantity = (
                        float(quantity or 0) / 1000
                        if sale_unit == "گرم"
                        else float(quantity or 0)
                    )
                    row_total = price * base_quantity
                    displayed_unit_price = (
                        price / 1000 if sale_unit == "گرم" else price
                    )
                else:
                    sale_unit = unit
                    row_total = price * float(quantity or 0)
                    displayed_unit_price = price

                row = ctk.CTkFrame(
                    table,
                    fg_color="#F8F9FE",
                    corner_radius=7
                )
                row.grid(
                    row=row_index,
                    column=0,
                    columnspan=6,
                    sticky="ew",
                    pady=2
                )

                for col in range(6):
                    row.grid_columnconfigure(col, weight=1)

                ctk.CTkButton(
                    row,
                    text="×",
                    width=30,
                    height=29,
                    font=(FONT, 14, "bold"),
                    fg_color=RED_COLOR,
                    hover_color=RED_HOVER,
                    command=lambda pid=product_id: self.remove_from_cart(pid)
                ).grid(row=0, column=0, padx=3, pady=4)

                row_total_label = ctk.CTkLabel(
                    row,
                    text=f"{row_total:,.0f}",
                    font=(FONT, 10, "bold"),
                    text_color=GREEN_COLOR
                )
                row_total_label.grid(
                    row=0,
                    column=1,
                    padx=3,
                    pady=6,
                    sticky="ew"
                )

                quantity_cell = ctk.CTkFrame(
                    row,
                    fg_color="transparent"
                )
                quantity_cell.grid(
                    row=0,
                    column=2,
                    padx=2,
                    pady=3,
                    sticky="ew"
                )

                quantity_entry = self.create_entry(
                    quantity_cell,
                    "وزن" if unit == "کیلو" else "تعداد"
                )
                quantity_entry.configure(
                    width=58,
                    height=30,
                    font=(FONT, 10),
                    justify="center"
                )
                quantity_entry.insert(0, str(quantity))
                quantity_entry.pack(
                    side="right",
                    fill="x",
                    expand=True
                )

                quantity_entry.bind(
                    "<KeyRelease>",
                    lambda event,
                    pid=product_id,
                    entry=quantity_entry,
                    label=row_total_label:
                    self.update_cart_quantity(pid, entry, label)
                )

                # برای کالای وزنی، انتخاب گرم یا کیلوگرم کنار مقدار قرار می‌گیرد.
                if unit == "کیلو":
                    unit_menu = ctk.CTkOptionMenu(
                        quantity_cell,
                        values=["کیلو", "گرم"],
                        width=70,
                        height=30,
                        font=(FONT, 10),
                        fg_color=BLUE_COLOR,
                        button_color=BLUE_COLOR,
                        button_hover_color=BLUE_HOVER,
                        dropdown_font=(FONT, 10),
                        command=lambda selected_unit, pid=product_id:
                            self.update_cart_sale_unit(pid, selected_unit)
                    )
                    unit_menu.set(sale_unit)
                    unit_menu.pack(side="right", padx=(0, 3))

                ctk.CTkLabel(
                    row,
                    text=f"{displayed_unit_price:,.2f}" if unit == "کیلو" and sale_unit == "گرم" else f"{displayed_unit_price:,.0f}",
                    font=(FONT, 10),
                    text_color=TEXT_COLOR
                ).grid(
                    row=0,
                    column=3,
                    padx=3,
                    pady=6,
                    sticky="ew"
                )

                ctk.CTkLabel(
                    row,
                    text=str(barcode),
                    font=(FONT, 9),
                    text_color=SECONDARY_COLOR
                ).grid(
                    row=0,
                    column=4,
                    padx=3,
                    pady=6,
                    sticky="ew"
                )

                ctk.CTkLabel(
                    row,
                    text=name,
                    font=(FONT, 10, "bold"),
                    text_color=TEXT_COLOR,
                    anchor="e"
                ).grid(
                    row=0,
                    column=5,
                    padx=5,
                    pady=6,
                    sticky="ew"
                )

        total = self.calculate_cart_total()
        self.total_label.configure(
            text=f"جمع کل فاکتور: {total:,.0f} تومان"
        )

    # =====================================================
    # پنل فروش روزانه
    # =====================================================

    def create_daily_sales_panel(self):

        ctk.CTkLabel(
            self.daily_card,
            text="آمار صندوق",
            font=(FONT, 18, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e", padx=15, pady=(18, 12))

        ctk.CTkLabel(
            self.daily_card,
            text="مجموع فروش امروز",
            font=(FONT, 11),
            text_color=SECONDARY_COLOR
        ).pack(anchor="e", padx=15, pady=(8, 4))

        self.daily_total_label = ctk.CTkLabel(
            self.daily_card,
            text="۰",
            font=(FONT, 22, "bold"),
            text_color=GREEN_COLOR,
            wraplength=190
        )
        self.daily_total_label.pack(anchor="e", padx=15, pady=(0, 3))

        ctk.CTkLabel(
            self.daily_card,
            text="تومان",
            font=(FONT, 11),
            text_color=SECONDARY_COLOR
        ).pack(anchor="e", padx=15)

        ctk.CTkFrame(
            self.daily_card,
            height=1,
            fg_color=BORDER_COLOR
        ).pack(fill="x", padx=13, pady=15)

        self.daily_count_label = ctk.CTkLabel(
            self.daily_card,
            text="تعداد ردیف‌های فروش امروز: ۰",
            font=(FONT, 10),
            text_color=SECONDARY_COLOR,
            justify="right",
            wraplength=190
        )
        self.daily_count_label.pack(anchor="e", padx=15, pady=5)

        ctk.CTkButton(
            self.daily_card,
            text="به‌روزرسانی آمار",
            height=36,
            font=(FONT, 10),
            fg_color=BLUE_COLOR,
            hover_color=BLUE_HOVER,
            command=self.refresh_daily_sales
        ).pack(fill="x", padx=12, pady=(15, 15))

    def refresh_daily_sales(self):

        connection = get_connection()

        try:
            row = connection.execute(
                """
                SELECT
                    COALESCE(SUM(total), 0),
                    COUNT(*)
                FROM sales
                WHERE date(sale_date, 'localtime') =
                      date('now', 'localtime')
                """
            ).fetchone()

            daily_total = float(row[0] or 0)
            sales_rows = int(row[1] or 0)

            self.daily_total_label.configure(
                text=f"{daily_total:,.0f}"
            )
            self.daily_count_label.configure(
                text=f"تعداد ردیف‌های کالای فروخته‌شده امروز: {sales_rows}"
            )

        except sqlite3.Error as error:
            self.daily_total_label.configure(text="خطا")
            self.daily_count_label.configure(
                text=f"خطا در خواندن آمار: {error}"
            )

        finally:
            connection.close()

    # =====================================================
    # محاسبه جمع کل سبد
    # =====================================================

    def calculate_cart_total(self):

        total = 0

        for item in self.cart.values():
            product = item["product"]
            price = float(product[4] or 0)
            quantity = float(item["quantity"] or 0)

            if (product[2] or "عدد") == "کیلو":
                sale_unit = item.get("sale_unit", "کیلو")
                base_quantity = quantity / 1000 if sale_unit == "گرم" else quantity
                total += price * base_quantity
            else:
                total += price * quantity

        return total

    # =====================================================
    # ویرایش مقدار و واحد فروش
    # =====================================================

    def update_cart_quantity(self, product_id, entry, row_total_label):

        if product_id not in self.cart:
            return

        value = entry.get().strip().replace(",", ".")

        try:
            quantity = 0 if value == "" else float(value)
            if quantity < 0:
                return

            product = self.cart[product_id]["product"]
            unit = product[2] or "عدد"

            if unit != "کیلو" and not quantity.is_integer():
                return

            if unit != "کیلو":
                quantity = int(quantity)

            self.cart[product_id]["quantity"] = quantity

            price = float(product[4] or 0)
            if unit == "کیلو":
                sale_unit = self.cart[product_id].get("sale_unit", "کیلو")
                base_quantity = quantity / 1000 if sale_unit == "گرم" else quantity
                row_total = price * base_quantity
            else:
                row_total = price * quantity

            row_total_label.configure(text=f"{row_total:,.0f}")
            self.total_label.configure(
                text=f"جمع کل فاکتور: {self.calculate_cart_total():,.0f} تومان"
            )

        except ValueError:
            pass

    def update_cart_sale_unit(self, product_id, selected_unit):

        if product_id not in self.cart:
            return

        if selected_unit not in ("گرم", "کیلو"):
            return

        self.cart[product_id]["sale_unit"] = selected_unit
        self.refresh_cart()

    # =====================================================
    # حذف کالا از سبد
    # =====================================================

    def remove_from_cart(self, product_id):

        if product_id in self.cart:
            del self.cart[product_id]
            self.refresh_cart()

        self.product_entry.focus_set()

    # =====================================================
    # ثبت فاکتور، اقلام و کاهش موجودی
    # =====================================================

    
    def finish_sale(self):

        if not self.cart:
            messagebox.showwarning(
                "فاکتور خالی",
                "ابتدا کالاها را اسکن یا به‌صورت دستی اضافه کنید."
            )
            self.product_entry.focus_set()
            return

        connection = get_connection()
        invoice_id = None
        invoice_number = None

        try:
            connection.execute("BEGIN")

            prepared_items = []
            final_total = 0

            # بررسی موجودی و آماده‌سازی اقلام
            for product_id, item in self.cart.items():

                quantity = float(item["quantity"] or 0)

                if quantity <= 0:
                    raise ValueError(
                        f"مقدار کالای «{item['product'][1]}» را وارد کنید."
                    )

                current = connection.execute(
                    """
                    SELECT
                        name,
                        unit,
                        stock,
                        price,
                        purchase_price,
                        barcode,
                        items_per_package
                    FROM products
                    WHERE id = ?
                    """,
                    (product_id,)
                ).fetchone()

                if current is None:
                    raise ValueError(
                        f"کالای «{item['product'][1]}» دیگر در فهرست وجود ندارد."
                    )

                (
                    name,
                    unit,
                    stock,
                    price,
                    purchase_price,
                    barcode,
                    items_per_package
                ) = current

                unit = unit or "عدد"
                stock = float(stock or 0)
                price = float(price or 0)
                purchase_price = float(purchase_price or 0)

                if unit == "کیلو":
                    # مقدار واردشده می‌تواند گرم یا کیلوگرم باشد.
                    sale_unit = item.get("sale_unit", "کیلو")

                    if sale_unit == "گرم":
                        base_quantity = quantity / 1000
                        invoice_unit_price = price / 1000
                        invoice_purchase_price = purchase_price / 1000
                    else:
                        sale_unit = "کیلو"
                        base_quantity = quantity
                        invoice_unit_price = price
                        invoice_purchase_price = purchase_price

                    # برای جدول فروش، مقدار و قیمت پایه بر حسب کیلوگرم ذخیره می‌شود.
                    sales_quantity = base_quantity
                    sales_unit_price = price
                    sales_purchase_price = purchase_price

                    invoice_quantity = quantity
                    invoice_unit = sale_unit
                    invoice_price = invoice_unit_price
                    invoice_purchase = invoice_purchase_price

                else:
                    # حفظ رفتار قبلی محصولات شمارشی
                    if unit in ("کارتن", "باکس"):
                        package_size = int(items_per_package or 0)

                        if package_size <= 0:
                            raise ValueError(
                                f"تعداد داخل هر بسته برای کالای «{name}» مشخص نشده است."
                            )
                    else:
                        package_size = 1

                    base_quantity = quantity * package_size

                    if not quantity.is_integer():
                        raise ValueError(
                            f"تعداد کالای «{name}» باید عدد صحیح باشد."
                        )

                    invoice_unit = unit
                    invoice_quantity = int(quantity)
                    invoice_price = price
                    invoice_purchase = purchase_price * package_size

                    sales_quantity = quantity
                    sales_unit_price = price
                    sales_purchase_price = purchase_price * package_size

                # بررسی موجودی واقعی بر اساس کیلوگرم یا تعداد پایه
                if base_quantity > stock:
                    stock_unit = "کیلوگرم" if unit == "کیلو" else "عدد تکی"
                    raise ValueError(
                        f"موجودی «{name}» کافی نیست.\n"
                        f"موجودی فعلی: {stock:g} {stock_unit}\n"
                        f"مقدار درخواستی: {base_quantity:g} {stock_unit}"
                    )

                line_total = invoice_price * invoice_quantity

                prepared_items.append({
                    "product_id": product_id,
                    "name": name,
                    "unit": invoice_unit,
                    "barcode": barcode or "",
                    "quantity": invoice_quantity,
                    "base_quantity": base_quantity,
                    "price": invoice_price,
                    "purchase_price": invoice_purchase,
                    "sales_quantity": sales_quantity,
                    "sales_unit_price": sales_unit_price,
                    "sales_purchase_price": sales_purchase_price,
                    "line_total": line_total
                })

                final_total += line_total

            if not prepared_items:
                raise ValueError("هیچ کالایی برای ثبت وجود ندارد.")

            # خواندن تنظیم ثبت خودکار ساعت
            setting_row = connection.execute(
                "SELECT value FROM settings WHERE key = ?",
                ("auto_time",)
            ).fetchone()

            auto_time = (
                setting_row[0] == "1"
                if setting_row
                else True
            )

            current_time = datetime.now()

            if auto_time:
                invoice_datetime = current_time.strftime("%Y-%m-%d %H:%M:%S")
            else:
                invoice_datetime = current_time.strftime("%Y-%m-%d")

            # ثبت فاکتور
            cursor = connection.execute(
                """
                INSERT INTO invoices (
                    created_at,
                    total,
                    payment_method
                )
                VALUES (?, ?, NULL)
                """,
                (invoice_datetime, final_total)
            )

            invoice_id = cursor.lastrowid
            invoice_number = f"INV-{invoice_id:06d}"

            connection.execute(
                """
                UPDATE invoices
                SET invoice_number = ?
                WHERE id = ?
                """,
                (invoice_number, invoice_id)
            )

            # ثبت اقلام فاکتور، فروش و کاهش موجودی
            for item in prepared_items:

                connection.execute(
                    """
                    INSERT INTO invoice_items (
                        invoice_id,
                        product_id,
                        product_name,
                        barcode,
                        unit,
                        quantity,
                        unit_price,
                        purchase_unit_price,
                        line_total
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        invoice_id,
                        item["product_id"],
                        item["name"],
                        item["barcode"],
                        item["unit"],
                        item["quantity"],
                        item["price"],
                        item["purchase_price"],
                        item["line_total"]
                    )
                )

                connection.execute(
                    """
                    INSERT INTO sales (
                        product_id,
                        quantity,
                        unit_price,
                        total,
                        purchase_unit_price,
                        invoice_id
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["product_id"],
                        item["sales_quantity"],
                        item["sales_unit_price"],
                        item["line_total"],
                        item["sales_purchase_price"],
                        invoice_id
                    )
                )

                connection.execute(
                    """
                    UPDATE products
                    SET stock = stock - ?
                    WHERE id = ?
                    """,
                    (
                        item["base_quantity"],
                        item["product_id"]
                    )
                )

            connection.commit()

        except (sqlite3.Error, ValueError) as error:
            connection.rollback()
            messagebox.showerror(
                "ثبت فاکتور ناموفق",
                str(error)
            )
            return

        finally:
            connection.close()

        self.cart.clear()
        self.refresh_cart()
        self.refresh_daily_sales()

        self.scan_status.configure(
            text=f"فاکتور {invoice_number} ثبت شد.",
            text_color=GREEN_COLOR
        )

        self.product_entry.focus_set()
        self.open_receipt(invoice_id)

    def get_invoice_data(self, invoice_id):

        connection = get_connection()

        try:
            invoice = connection.execute(
                """
                SELECT
                    id,
                    invoice_number,
                    created_at,
                    total
                FROM invoices
                WHERE id = ?
                """,
                (invoice_id,)
            ).fetchone()

            if invoice is None:
                return None

            items = connection.execute(
                """
                SELECT
                    product_name,
                    barcode,
                    unit,
                    quantity,
                    unit_price,
                    line_total
                FROM invoice_items
                WHERE invoice_id = ?
                ORDER BY id
                """,
                (invoice_id,)
            ).fetchall()

            return {
                "id": invoice[0],
                "number": invoice[1],
                "date": invoice[2],
                "total": invoice[3],
                "items": items
            }

        finally:
            connection.close()

    # =====================================================
    # ساخت فایل HTML رسید ۸۰ میلی‌متری
    # =====================================================

    def create_receipt_html(self, invoice):

        RECEIPTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        store_name = html.escape(
            get_store_name() or "فروشگاه"
        )

        invoice_number = html.escape(
            str(invoice["number"] or invoice["id"])
        )

        invoice_date = html.escape(
            format_jalali_datetime(invoice["date"])
        )

        rows_html = ""

        for item in invoice["items"]:

            name, barcode, unit, quantity, unit_price, line_total = item

            name = html.escape(str(name))
            unit = html.escape(str(unit or "عدد"))

            quantity_text = f"{float(quantity):g}"
            price_text = f"{float(unit_price):,.0f}"
            total_text = f"{float(line_total):,.0f}"

            rows_html += f"""
                <tr>
                    <td class="product-name">{name}</td>
                    <td>{quantity_text} {unit}</td>
                    <td>{price_text}</td>
                    <td>{total_text}</td>
                </tr>
            """

        total_text = f"{float(invoice['total']):,.0f}"

        receipt_html = f"""
        <!DOCTYPE html>
        <html lang="fa" dir="rtl">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>رسید {invoice_number}</title>

            <style>
                * {{
                    box-sizing: border-box;
                }}

                body {{
                    margin: 0;
                    padding: 12px;
                    direction: rtl;
                    background: #f2f2f2;
                    color: #111;
                    font-family: "A Iranian Sans", "Vazirmatn",
                                 Tahoma, Arial, sans-serif;
                    font-size: 12px;
                }}

                .receipt {{
                    width: 80mm;
                    max-width: 100%;
                    margin: 0 auto;
                    padding: 12px 8px;
                    background: white;
                }}

                .center {{
                    text-align: center;
                }}

                .store-name {{
                    font-size: 19px;
                    font-weight: bold;
                    margin-bottom: 8px;
                }}

                .subtitle {{
                    font-size: 11px;
                    margin-bottom: 12px;
                }}

                .divider {{
                    border-top: 1px dashed #555;
                    margin: 10px 0;
                }}

                .info {{
                    margin: 5px 0;
                    font-size: 11px;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    font-size: 10px;
                    margin-top: 10px;
                }}

                th, td {{
                    padding: 6px 2px;
                    text-align: center;
                    border-bottom: 1px solid #ddd;
                    overflow-wrap: anywhere;
                }}

                th {{
                    font-weight: bold;
                    border-bottom: 1px solid #333;
                }}

                .product-name {{
                    text-align: right;
                }}

                .total {{
                    display: flex;
                    justify-content: space-between;
                    font-size: 15px;
                    font-weight: bold;
                    margin-top: 12px;
                }}

                .thanks {{
                    text-align: center;
                    margin-top: 18px;
                    font-weight: bold;
                }}

                .print-button {{
                    display: block;
                    width: 80mm;
                    max-width: 100%;
                    margin: 15px auto;
                    padding: 12px;
                    border: none;
                    border-radius: 7px;
                    background: #315BB5;
                    color: white;
                    font-size: 14px;
                    cursor: pointer;
                }}

                @page {{
                    size: 80mm auto;
                    margin: 3mm;
                }}

                @media print {{
                    body {{
                        padding: 0;
                        margin: 0;
                        background: white;
                    }}

                    .receipt {{
                        width: 100%;
                        max-width: none;
                        margin: 0;
                        padding: 0;
                    }}

                    .print-button {{
                        display: none;
                    }}
                }}
            </style>
        </head>

        <body>
            <div class="receipt">

                <div class="center store-name">
                    {store_name}
                </div>

                <div class="center subtitle">
                    رسید فروش کالا
                </div>

                <div class="divider"></div>

                <div class="info">
                    شماره فاکتور: {invoice_number}
                </div>

                <div class="info">
                    تاریخ و ساعت: {invoice_date}
                </div>

                <div class="divider"></div>

                <table>
                    <thead>
                        <tr>
                            <th>کالا</th>
                            <th>مقدار</th>
                            <th>قیمت واحد</th>
                            <th>مبلغ</th>
                        </tr>
                    </thead>

                    <tbody>
                        {rows_html}
                    </tbody>
                </table>

                <div class="divider"></div>

                <div class="total">
                    <span>جمع کل:</span>
                    <span>{total_text} تومان</span>
                </div>

                <div class="divider"></div>

                <div class="thanks">
                    از خرید شما سپاسگزاریم
                </div>

                <div class="center subtitle">
                    به امید دیدار دوباره شما
                </div>

            </div>

            <button
                class="print-button"
                onclick="window.print()"
            >
                چاپ رسید
            </button>
        </body>
        </html>
        """

        receipt_path = RECEIPTS_DIR / (
            f"receipt_{invoice['id']}.html"
        )

        receipt_path.write_text(
            receipt_html,
            encoding="utf-8"
        )

        return receipt_path

    # =====================================================
    # نمایش پیش‌نمایش رسید
    # =====================================================

    def open_receipt(self, invoice_id):

        try:
            invoice = self.get_invoice_data(invoice_id)

            if invoice is None:
                messagebox.showerror(
                    "خطا",
                    "فاکتور موردنظر پیدا نشد."
                )
                return

            receipt_path = self.create_receipt_html(invoice)

            webbrowser.open(
                receipt_path.resolve().as_uri()
            )

        except Exception as error:
            messagebox.showerror(
                "خطا در ساخت رسید",
                f"فاکتور ثبت شده است، اما نمایش رسید انجام نشد.\n\n{error}"
            )

    # =====================================================
    # نمایش فهرست فاکتورهای قبلی
    # =====================================================

    def show_invoice_history(self):

        window = ctk.CTkToplevel(self)
        window.title("فاکتورهای قبلی")
        window.geometry("650x600")
        window.minsize(500, 400)
        window.configure(fg_color=BG_COLOR)
        window.transient(self.winfo_toplevel())

        ctk.CTkLabel(
            window,
            text="فاکتورهای ثبت‌شده",
            font=(FONT, 22, "bold"),
            text_color=TEXT_COLOR
        ).pack(fill="x", padx=20, pady=(20, 10))

        scroll_frame = ctk.CTkScrollableFrame(
            window,
            fg_color="transparent"
        )
        scroll_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        connection = get_connection()

        try:
            invoices = connection.execute(
                """
                SELECT
                    id,
                    invoice_number,
                    created_at,
                    total
                FROM invoices
                ORDER BY id DESC
                """
            ).fetchall()

        except sqlite3.Error as error:
            messagebox.showerror(
                "خطای دیتابیس",
                str(error),
                parent=window
            )
            window.destroy()
            return

        finally:
            connection.close()

        if not invoices:
            ctk.CTkLabel(
                scroll_frame,
                text="هنوز فاکتوری ثبت نشده است.",
                font=(FONT, 13),
                text_color=SECONDARY_COLOR
            ).pack(pady=30)
            return

        for invoice in invoices:

            invoice_id = invoice[0]
            invoice_number = invoice[1] or f"INV-{invoice_id:06d}"
            invoice_date = format_jalali_datetime(invoice[2])
            invoice_total = float(invoice[3] or 0)

            card = ctk.CTkFrame(
                scroll_frame,
                fg_color=CARD_COLOR,
                corner_radius=12,
                border_width=1,
                border_color=BORDER_COLOR
            )
            card.pack(fill="x", padx=5, pady=6)

            details = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )
            details.pack(
                side="right",
                fill="both",
                expand=True,
                padx=12,
                pady=10
            )

            ctk.CTkLabel(
                details,
                text=f"فاکتور {invoice_number}",
                font=(FONT, 14, "bold"),
                text_color=TEXT_COLOR
            ).pack(anchor="e")

            ctk.CTkLabel(
                details,
                text=f"{invoice_date}  |  {invoice_total:,.0f} تومان",
                font=(FONT, 11),
                text_color=SECONDARY_COLOR
            ).pack(anchor="e", pady=(4, 0))

            ctk.CTkButton(
                card,
                text="مشاهده و چاپ",
                width=120,
                height=36,
                font=(FONT, 11, "bold"),
                fg_color=BLUE_COLOR,
                hover_color=BLUE_HOVER,
                command=lambda iid=invoice_id: self.open_receipt(iid)
            ).pack(side="left", padx=12, pady=12)
