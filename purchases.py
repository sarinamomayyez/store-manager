
import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


# =====================================================
# تنظیمات رنگ و ظاهر هماهنگ با داشبورد
# =====================================================

FONT = "A Iranian Sans"

BG_COLOR = "#EEF1FF"
CARD_COLOR = "#FFFFFF"
TEXT_COLOR = "#172033"
SECONDARY_COLOR = "#667085"
BORDER = "#E3E8F2"

BLUE = "#5278C8"
BLUE_HOVER = "#3F62AA"

GREEN = "#438B68"
GREEN_HOVER = "#347553"

RED = "#D16B68"
RED_HOVER = "#B95350"

PURPLE = "#7650A6"

ENTRY_BG = "#FAFBFF"
CHECK_BG = "#F2F0FA"
HISTORY_BG = "#F5F7FC"


class Purchases(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color=BG_COLOR,
            corner_radius=0
        )

        self.selected_product = None

        # =================================================
        # صفحه اصلی اسکرول‌پذیر
        # =================================================

        self.page = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_COLOR,
            corner_radius=0
        )

        self.page.pack(
            fill="both",
            expand=True,
            padx=0,
            pady=0
        )

        # عنوان صفحه
        header = ctk.CTkFrame(
            self.page,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(22, 12)
        )

        ctk.CTkLabel(
            header,
            text="مدیریت خرید کالا",
            font=(FONT, 27, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e")

        ctk.CTkLabel(
            header,
            text="ثبت خرید، افزایش موجودی و مشاهده سوابق خرید",
            font=(FONT, 12),
            text_color=SECONDARY_COLOR
        ).pack(
            anchor="e",
            pady=(5, 0)
        )

        # ساخت فرم
        self.create_purchase_form()

        # ساخت سوابق خرید
        self.create_history_section()

        # بارگذاری اطلاعات قبلی
        self.load_purchase_history()

    # =====================================================
    # ساخت ورودی با ظاهر یکسان
    # =====================================================

    def create_entry(self, parent, placeholder, height=42):

        return ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=height,
            font=(FONT, 12),
            justify="right",
            fg_color=ENTRY_BG,
            text_color=TEXT_COLOR,
            placeholder_text_color="#98A2B3",
            border_color=BORDER,
            border_width=1,
            corner_radius=11
        )

    # =====================================================
    # حرکت با Enter
    # =====================================================

    def bind_enter(self, widget, callback):

        widget.bind(
            "<Return>",
            lambda event: self.run_enter_action(callback)
        )

    def run_enter_action(self, callback):

        callback()

        return "break"

    def focus_widget(self, widget):

        widget.focus_set()

    # =====================================================
    # ساخت فرم ثبت خرید
    # =====================================================

    def create_purchase_form(self):

        self.form = ctk.CTkFrame(
            self.page,
            fg_color=CARD_COLOR,
            corner_radius=20,
            border_width=1,
            border_color=BORDER
        )

        self.form.pack(
            fill="x",
            padx=22,
            pady=(8, 12)
        )

        ctk.CTkLabel(
            self.form,
            text="ثبت خرید جدید",
            font=(FONT, 19, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=22,
            pady=(18, 12)
        )

        # ---------------- انتخاب محصول ----------------

        product_row = ctk.CTkFrame(
            self.form,
            fg_color="transparent"
        )

        product_row.pack(
            fill="x",
            padx=20,
            pady=5
        )

        self.product_entry = self.create_entry(
            product_row,
            "نام محصول یا بارکد را وارد کنید"
        )

        self.product_entry.pack(
            side="right",
            fill="x",
            expand=True,
            padx=(10, 0)
        )

        self.bind_enter(
            self.product_entry,
            self.search_product
        )

        ctk.CTkButton(
            product_row,
            text="جست‌وجوی محصول",
            width=150,
            height=42,
            font=(FONT, 12, "bold"),
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            corner_radius=10,
            command=self.search_product
        ).pack(side="right")

        # ---------------- اطلاعات محصول انتخاب‌شده ----------------

        self.product_info = ctk.CTkLabel(
            self.form,
            text="هنوز محصولی انتخاب نشده است",
            font=(FONT, 12, "bold"),
            text_color=PURPLE
        )

        self.product_info.pack(
            anchor="e",
            padx=22,
            pady=(5, 10)
        )

        # ---------------- فیلدهای خرید ----------------

        fields_frame = ctk.CTkFrame(
            self.form,
            fg_color="transparent"
        )

        fields_frame.pack(
            fill="x",
            padx=15,
            pady=5
        )

        for column in range(3):
            fields_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # تعداد خرید
        self.quantity_entry = self.create_entry(
            fields_frame,
            "تعداد خرید"
        )

        self.quantity_entry.grid(
            row=0,
            column=2,
            sticky="ew",
            padx=8,
            pady=7
        )

        # قیمت خرید
        self.price_entry = self.create_entry(
            fields_frame,
            "قیمت خرید هر عدد / کیلو"
        )

        self.price_entry.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=8,
            pady=7
        )

        # تاریخ انقضا
        self.expiry_entry = self.create_entry(
            fields_frame,
            "تاریخ انقضا (مثلاً ۱۴۰۵/۱۲/۲۰)"
        )

        self.expiry_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=8,
            pady=7
        )

        # محاسبه مبلغ هنگام تایپ
        self.quantity_entry.bind(
            "<KeyRelease>",
            self.calculate_total
        )

        self.price_entry.bind(
            "<KeyRelease>",
            self.calculate_total
        )

        # حرکت بین فیلدها با Enter
        self.bind_enter(
            self.quantity_entry,
            lambda: self.focus_widget(self.price_entry)
        )

        self.bind_enter(
            self.price_entry,
            lambda: self.focus_widget(self.expiry_entry)
        )

        self.bind_enter(
            self.expiry_entry,
            lambda: self.focus_widget(self.payment_menu)
        )

        # ---------------- روش پرداخت ----------------

        ctk.CTkLabel(
            fields_frame,
            text="روش پرداخت",
            font=(FONT, 12, "bold"),
            text_color=TEXT_COLOR
        ).grid(
            row=1,
            column=2,
            sticky="e",
            padx=8,
            pady=(12, 3)
        )

        self.payment_menu = ctk.CTkOptionMenu(
            fields_frame,
            values=["کارت", "چک"],
            height=42,
            font=(FONT, 13),
            dropdown_font=(FONT, 12),
            fg_color=BLUE,
            button_color=BLUE_HOVER,
            button_hover_color=BLUE_HOVER,
            corner_radius=10,
            command=self.payment_changed
        )

        self.payment_menu.set("کارت")

        self.payment_menu.grid(
            row=2,
            column=2,
            sticky="ew",
            padx=8,
            pady=(0, 8)
        )

        self.bind_enter(
            self.payment_menu,
            self.after_payment_enter
        )

        # ---------------- مبلغ کل ----------------

        self.total_label = ctk.CTkLabel(
            fields_frame,
            text="مبلغ کل: ۰",
            font=(FONT, 15, "bold"),
            text_color=GREEN
        )

        self.total_label.grid(
            row=2,
            column=1,
            sticky="e",
            padx=8,
            pady=8
        )

        # =================================================
        # اطلاعات چک
        # =================================================

        self.check_frame = ctk.CTkFrame(
            self.form,
            fg_color=CHECK_BG,
            corner_radius=15,
            border_width=1,
            border_color="#E4DDF1"
        )

        ctk.CTkLabel(
            self.check_frame,
            text="اطلاعات چک",
            font=(FONT, 14, "bold"),
            text_color=PURPLE
        ).grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="e",
            padx=12,
            pady=(12, 5)
        )

        self.check_entries = {}

        self.check_fields = [
            ("شماره چک", "check_number"),
            ("نام گیرنده چک", "check_payee"),
            ("بابت", "check_description"),
            ("تاریخ صدور", "check_issue_date"),
            ("تاریخ سررسید", "check_due_date")
        ]

        for index, (placeholder, key) in enumerate(
            self.check_fields
        ):

            row = (index // 3) + 1
            column = index % 3

            entry = self.create_entry(
                self.check_frame,
                placeholder,
                height=40
            )

            entry.grid(
                row=row,
                column=column,
                sticky="ew",
                padx=8,
                pady=7
            )

            self.check_entries[key] = entry

        for column in range(3):
            self.check_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # اتصال Enter بین فیلدهای چک
        check_keys = [
            key for _, key in self.check_fields
        ]

        for index, key in enumerate(check_keys):

            if index < len(check_keys) - 1:

                next_key = check_keys[index + 1]

                self.bind_enter(
                    self.check_entries[key],
                    lambda k=next_key: self.focus_widget(
                        self.check_entries[k]
                    )
                )

            else:

                self.bind_enter(
                    self.check_entries[key],
                    self.save_purchase
                )

        # در شروع فرم، اطلاعات چک مخفی است
        self.check_frame.pack_forget()

        # ---------------- دکمه ثبت خرید ----------------

        self.save_button = ctk.CTkButton(
            self.form,
            text="ثبت خرید و افزایش موجودی",
            height=47,
            font=(FONT, 14, "bold"),
            fg_color=GREEN,
            hover_color=GREEN_HOVER,
            corner_radius=12,
            command=self.save_purchase
        )

        self.save_button.pack(
            fill="x",
            padx=20,
            pady=(12, 20)
        )

    # =====================================================
    # حرکت بعد از انتخاب روش پرداخت
    # =====================================================

    def after_payment_enter(self):

        if self.payment_menu.get() == "چک":

            self.check_entries["check_number"].focus_set()

        else:

            self.save_purchase()

    # =====================================================
    # نمایش یا مخفی کردن اطلاعات چک
    # =====================================================

    def payment_changed(self, value):

        if value == "چک":

            self.check_frame.pack(
                fill="x",
                padx=20,
                pady=7,
                before=self.save_button
            )

        else:

            self.check_frame.pack_forget()

    # =====================================================
    # جست‌وجوی محصول با نام یا بارکد
    # =====================================================

    def search_product(self):

        search_text = self.product_entry.get().strip()

        if not search_text:

            messagebox.showwarning(
                "توجه",
                "نام محصول یا بارکد را وارد کنید."
            )

            self.product_entry.focus_set()
            return

        connection = get_connection()

        try:

            rows = connection.execute(
                """
                SELECT
                    id,
                    name,
                    barcode,
                    unit,
                    stock,
                    items_per_package,
                    purchase_price
                FROM products
                WHERE barcode = ?
                   OR name = ?
                ORDER BY id
                """,
                (
                    search_text,
                    search_text
                )
            ).fetchall()

            if not rows:

                rows = connection.execute(
                    """
                    SELECT
                        id,
                        name,
                        barcode,
                        unit,
                        stock,
                        items_per_package,
                        purchase_price
                    FROM products
                    WHERE name LIKE ?
                    ORDER BY name
                    """,
                    (f"%{search_text}%",)
                ).fetchall()

        except Exception as error:

            messagebox.showerror(
                "خطا",
                f"خطا در جست‌وجوی محصول:\n{error}"
            )

            return

        finally:
            connection.close()

        if not rows:

            self.selected_product = None

            self.product_info.configure(
                text="محصولی پیدا نشد",
                text_color=RED
            )

            messagebox.showwarning(
                "محصول پیدا نشد",
                "محصول موردنظر در فهرست محصولات وجود ندارد."
            )

            self.product_entry.focus_set()
            return

        if len(rows) > 1:

            self.selected_product = None

            messagebox.showwarning(
                "چند محصول پیدا شد",
                "نام واردشده برای چند محصول مشابه است. نام دقیق یا بارکد را وارد کنید."
            )

            self.product_entry.focus_set()
            return

        product = rows[0]

        self.selected_product = {
            "id": product[0],
            "name": product[1],
            "barcode": product[2],
            "unit": product[3] or "عدد",
            "stock": product[4],
            "items_per_package": product[5],
            "purchase_price": product[6]
        }

        stock = float(product[4] or 0)

        self.product_info.configure(
            text=(
                f"محصول انتخاب‌شده: {product[1]}    |    "
                f"واحد: {product[3] or 'عدد'}    |    "
                f"موجودی فعلی: {stock:g}"
            ),
            text_color=GREEN
        )

        # پیشنهاد قیمت خرید قبلی
        self.price_entry.delete(0, "end")

        if product[6] is not None:

            self.price_entry.insert(
                0,
                str(product[6])
            )

        # بعد از جست‌وجو، تمرکز روی تعداد خرید قرار می‌گیرد
        self.quantity_entry.focus_set()

    # =====================================================
    # محاسبه مبلغ کل خرید
    # =====================================================

    def calculate_total(self, event=None):

        try:

            quantity = float(
                self.quantity_entry.get().strip()
            )

            price = float(
                self.price_entry.get().strip()
            )

            if quantity <= 0 or price < 0:
                raise ValueError

            base_quantity = self.get_base_quantity(quantity)

            total = base_quantity * price

            self.total_label.configure(
                text=f"مبلغ کل: {total:,.0f}"
            )

        except (ValueError, TypeError):

            self.total_label.configure(
                text="مبلغ کل: ۰"
            )

    # =====================================================
    # تبدیل تعداد بسته به تعداد پایه
    # =====================================================

    def get_base_quantity(self, quantity):

        if not self.selected_product:

            raise ValueError(
                "ابتدا محصول را انتخاب کنید."
            )

        unit = self.selected_product["unit"]

        if unit in ("کارتن", "باکس"):

            items_per_package = (
                self.selected_product["items_per_package"]
            )

            if not items_per_package or items_per_package <= 0:

                raise ValueError(
                    "تعداد محصول داخل کارتن یا باکس مشخص نشده است."
                )

            return quantity * items_per_package

        return quantity

    # =====================================================
    # ثبت خرید و افزایش موجودی
    # =====================================================

    def save_purchase(self):

        if not self.selected_product:

            messagebox.showwarning(
                "توجه",
                "ابتدا یک محصول انتخاب کنید."
            )

            self.product_entry.focus_set()
            return

        try:

            quantity = float(
                self.quantity_entry.get().strip()
            )

            purchase_price = float(
                self.price_entry.get().strip()
            )

            if quantity <= 0:

                raise ValueError(
                    "تعداد خرید باید بیشتر از صفر باشد."
                )

            if purchase_price < 0:

                raise ValueError(
                    "قیمت خرید نمی‌تواند منفی باشد."
                )

            base_quantity = self.get_base_quantity(quantity)

            total_cost = base_quantity * purchase_price

            expiry_date = (
                self.expiry_entry.get().strip() or None
            )

            payment_method = self.payment_menu.get()

            # ---------------- اطلاعات چک ----------------

            check_data = {
                "check_number": None,
                "check_payee": None,
                "check_description": None,
                "check_issue_date": None,
                "check_due_date": None
            }

            if payment_method == "چک":

                for key, entry in self.check_entries.items():

                    value = entry.get().strip()

                    if not value:

                        raise ValueError(
                            "لطفاً تمام اطلاعات چک را تکمیل کنید."
                        )

                    check_data[key] = value

            product_id = self.selected_product["id"]

            unit = self.selected_product["unit"]

            connection = get_connection()

            try:

                # شروع تراکنش
                connection.execute("BEGIN")

                # ثبت سری خرید
                connection.execute(
                    """
                    INSERT INTO purchase_batches (
                        product_id,
                        quantity,
                        base_quantity,
                        unit,
                        purchase_unit_price,
                        total_cost,
                        expiry_date,
                        payment_method,
                        check_number,
                        check_payee,
                        check_description,
                        check_issue_date,
                        check_due_date,
                        check_status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        product_id,
                        quantity,
                        base_quantity,
                        unit,
                        purchase_price,
                        total_cost,
                        expiry_date,
                        payment_method,
                        check_data["check_number"],
                        check_data["check_payee"],
                        check_data["check_description"],
                        check_data["check_issue_date"],
                        check_data["check_due_date"],
                        "در انتظار"
                    )
                )

                # افزایش موجودی محصول
                connection.execute(
                    """
                    UPDATE products
                    SET
                        stock = stock + ?,
                        purchase_price = ?
                    WHERE id = ?
                    """,
                    (
                        base_quantity,
                        purchase_price,
                        product_id
                    )
                )

                connection.commit()

            except Exception:

                connection.rollback()
                raise

            finally:

                connection.close()

            product_name = self.selected_product["name"]

            messagebox.showinfo(
                "ثبت موفق",
                f"خرید محصول «{product_name}» ثبت شد."
                f"\nموجودی به اندازه {base_quantity:g} واحد افزایش یافت."
                f"\nمبلغ کل: {total_cost:,.0f}"
            )

            self.clear_form()
            self.load_purchase_history()

        except ValueError as error:

            messagebox.showwarning(
                "اطلاعات نامعتبر",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "خطا",
                f"ثبت خرید انجام نشد:\n{error}"
            )

    # =====================================================
    # پاک کردن فرم
    # =====================================================

    def clear_form(self):

        self.selected_product = None

        self.product_entry.delete(0, "end")
        self.quantity_entry.delete(0, "end")
        self.price_entry.delete(0, "end")
        self.expiry_entry.delete(0, "end")

        for entry in self.check_entries.values():

            entry.delete(0, "end")

        self.payment_menu.set("کارت")

        self.check_frame.pack_forget()

        self.product_info.configure(
            text="هنوز محصولی انتخاب نشده است",
            text_color=PURPLE
        )

        self.total_label.configure(
            text="مبلغ کل: ۰"
        )

        self.product_entry.focus_set()

    # =====================================================
    # بخش سوابق خرید
    # =====================================================

    def create_history_section(self):

        self.history_container = ctk.CTkFrame(
            self.page,
            fg_color=CARD_COLOR,
            corner_radius=20,
            border_width=1,
            border_color=BORDER
        )

        self.history_container.pack(
            fill="x",
            padx=22,
            pady=(8, 20)
        )

        ctk.CTkLabel(
            self.history_container,
            text="فهرست خریدهای قبلی",
            font=(FONT, 18, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=20,
            pady=(16, 12)
        )

        # ---------------- سرستون‌ها ----------------

        header = ctk.CTkFrame(
            self.history_container,
            fg_color="#EAF0FC",
            corner_radius=11
        )

        header.pack(
            fill="x",
            padx=12,
            pady=(0, 7)
        )

        headers = [
            ("محصول", 2),
            ("تعداد خرید", 1),
            ("قیمت کل", 1),
            ("تاریخ خرید", 1),
            ("انقضا", 1),
            ("پرداخت", 1)
        ]

        for index, (title, weight) in enumerate(headers):

            header.grid_columnconfigure(
                index,
                weight=weight
            )

            ctk.CTkLabel(
                header,
                text=title,
                font=(FONT, 11, "bold"),
                text_color=TEXT_COLOR
            ).grid(
                row=0,
                column=index,
                sticky="ew",
                padx=3,
                pady=12
            )

        # ---------------- محل نمایش سوابق ----------------

        # این قاب همراه صفحه اصلی اسکرول می‌شود.
        self.history_list = ctk.CTkFrame(
            self.history_container,
            fg_color="transparent"
        )

        self.history_list.pack(
            fill="x",
            padx=10,
            pady=(0, 12)
        )

    # =====================================================
    # دریافت و نمایش سوابق خرید
    # =====================================================

    def load_purchase_history(self):

        for widget in self.history_list.winfo_children():

            widget.destroy()

        connection = get_connection()

        try:

            rows = connection.execute(
                """
                SELECT
                    purchase_batches.id,
                    products.name,
                    purchase_batches.quantity,
                    purchase_batches.unit,
                    purchase_batches.total_cost,
                    purchase_batches.purchase_date,
                    purchase_batches.expiry_date,
                    purchase_batches.payment_method
                FROM purchase_batches
                INNER JOIN products
                    ON products.id = purchase_batches.product_id
                ORDER BY purchase_batches.id DESC
                """
            ).fetchall()

        except Exception as error:

            messagebox.showerror(
                "خطا",
                f"دریافت فهرست خریدها ناموفق بود:\n{error}"
            )

            return

        finally:

            connection.close()

        if not rows:

            ctk.CTkLabel(
                self.history_list,
                text="هنوز خریدی ثبت نشده است.",
                font=(FONT, 13),
                text_color=SECONDARY_COLOR
            ).pack(pady=25)

            return

        # ---------------- ساخت کارت برای هر خرید ----------------

        for row in rows:

            (
                batch_id,
                product_name,
                quantity,
                unit,
                total_cost,
                purchase_date,
                expiry_date,
                payment_method
            ) = row

            card = ctk.CTkFrame(
                self.history_list,
                fg_color=HISTORY_BG,
                corner_radius=12,
                border_width=1,
                border_color=BORDER
            )

            card.pack(
                fill="x",
                pady=5
            )

            values = [
                product_name,
                f"{quantity:g} {unit}",
                f"{total_cost:,.0f}",
                str(purchase_date or "نامشخص"),
                str(expiry_date or "ثبت نشده"),
                str(payment_method or "نامشخص")
            ]

            for index, value in enumerate(values):

                card.grid_columnconfigure(
                    index,
                    weight=2 if index == 0 else 1
                )

                ctk.CTkLabel(
                    card,
                    text=value,
                    font=(FONT, 11),
                    text_color=TEXT_COLOR,
                    wraplength=150
                ).grid(
                    row=0,
                    column=index,
                    sticky="ew",
                    padx=4,
                    pady=13
                )
