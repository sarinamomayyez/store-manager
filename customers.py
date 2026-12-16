
import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


# ---------------- رنگ‌بندی هماهنگ با پروژه ----------------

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

FONT = "A Iranian Sans"


class Customers(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.editing_customer_id = None

        # ---------------- عنوان صفحه ----------------

        ctk.CTkLabel(
            self,
            text="مدیریت مشتریان",
            font=(FONT, 28, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e", padx=25, pady=(20, 5))

        ctk.CTkLabel(
            self,
            text="ثبت، جست‌وجو و مدیریت اطلاعات مشتریان فروشگاه",
            font=(FONT, 13),
            text_color=SECONDARY_COLOR
        ).pack(anchor="e", padx=28, pady=(0, 15))

        # ---------------- فرم اطلاعات مشتری ----------------

        self.form = ctk.CTkFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.form.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            self.form,
            text="اطلاعات مشتری",
            font=(FONT, 18, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e", padx=20, pady=(15, 10))

        self.name_entry = ctk.CTkEntry(
            self.form,
            placeholder_text="نام مشتری",
            width=300,
            height=42,
            font=(FONT, 13),
            justify="right",
            fg_color=BG_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            placeholder_text_color=SECONDARY_COLOR
        )
        self.name_entry.pack(anchor="e", padx=20, pady=7)

        self.phone_entry = ctk.CTkEntry(
            self.form,
            placeholder_text="شماره تماس",
            width=300,
            height=42,
            font=(FONT, 13),
            justify="right",
            fg_color=BG_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            placeholder_text_color=SECONDARY_COLOR
        )
        self.phone_entry.pack(anchor="e", padx=20, pady=7)

        # ---------------- دکمه‌های فرم ----------------

        self.button_frame = ctk.CTkFrame(
            self.form,
            fg_color="transparent"
        )
        self.button_frame.pack(anchor="e", padx=20, pady=(10, 18))

        self.save_button = ctk.CTkButton(
            self.button_frame,
            text="ثبت مشتری",
            width=140,
            height=40,
            corner_radius=10,
            font=(FONT, 13, "bold"),
            fg_color=GREEN_COLOR,
            hover_color=GREEN_HOVER,
            command=self.add_customer
        )
        self.save_button.pack(side="right", padx=5)

        self.cancel_button = ctk.CTkButton(
            self.button_frame,
            text="لغو ویرایش",
            width=120,
            height=40,
            corner_radius=10,
            font=(FONT, 12),
            fg_color="#E9EDF5",
            hover_color="#DCE3EF",
            text_color=TEXT_COLOR,
            command=self.cancel_edit
        )

        # ---------------- جست‌وجوی مشتری ----------------

        self.search_entry = ctk.CTkEntry(
            self,
            placeholder_text="جست‌وجو بر اساس نام یا شماره تماس...",
            height=42,
            font=(FONT, 13),
            justify="right",
            fg_color=CARD_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            placeholder_text_color=SECONDARY_COLOR
        )
        self.search_entry.pack(fill="x", padx=20, pady=(10, 5))

        self.search_entry.bind(
            "<KeyRelease>",
            self.search_customers
        )

        # ---------------- فهرست مشتریان ----------------

        self.customers_frame = ctk.CTkScrollableFrame(
            self,
            label_text="فهرست مشتریان",
            label_font=(FONT, 17, "bold"),
            fg_color=CARD_COLOR,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.customers_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        # اسکرول با چرخ موس
        self.customers_frame.bind(
            "<Enter>",
            self.enable_mousewheel
        )

        self.customers_frame.bind(
            "<Leave>",
            self.disable_mousewheel
        )

        # حرکت بین فیلدها با Enter
        self.name_entry.bind(
            "<Return>",
            lambda event: self.phone_entry.focus_set()
        )

        self.phone_entry.bind(
            "<Return>",
            lambda event: self.save_button.invoke()
        )

        self.show_customers()

    # ---------------- اسکرول با موس ----------------

    def enable_mousewheel(self, event=None):
        self.bind("<MouseWheel>", self.on_mousewheel)

    def disable_mousewheel(self, event=None):
        self.unbind("<MouseWheel>")

    def on_mousewheel(self, event):
        self.customers_frame._parent_canvas.yview_scroll(
            int(-event.delta / 120),
            "units"
        )

    # ---------------- دریافت اطلاعات فرم ----------------

    def get_customer_data(self):

        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not name or not phone:
            messagebox.showwarning(
                "هشدار",
                "لطفاً نام و شماره تماس مشتری را وارد کنید"
            )
            return None

        return name, phone

    # ---------------- ثبت مشتری ----------------

    def add_customer(self):

        data = self.get_customer_data()

        if data is None:
            return

        name, phone = data

        connection = get_connection()

        try:
            connection.execute(
                """
                INSERT INTO customers (name, phone)
                VALUES (?, ?)
                """,
                (name, phone)
            )

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("خطای دیتابیس", str(error))
            return

        finally:
            connection.close()

        self.clear_form()
        self.show_customers()

        messagebox.showinfo(
            "موفق",
            "مشتری با موفقیت ثبت شد"
        )

    # ---------------- نمایش مشتریان ----------------

    def show_customers(self, search_text=""):

        for widget in self.customers_frame.winfo_children():
            widget.destroy()

        connection = get_connection()

        try:
            customers = connection.execute(
                """
                SELECT id, name, phone
                FROM customers
                WHERE name LIKE ? OR phone LIKE ?
                ORDER BY id DESC
                """,
                (f"%{search_text}%", f"%{search_text}%")
            ).fetchall()

        except Exception as error:
            messagebox.showerror("خطای دیتابیس", str(error))
            return

        finally:
            connection.close()

        if not customers:
            ctk.CTkLabel(
                self.customers_frame,
                text="مشتری‌ای پیدا نشد",
                font=(FONT, 15),
                text_color=SECONDARY_COLOR
            ).pack(pady=35)

            return

        for customer in customers:

            customer_id, name, phone = customer

            row = ctk.CTkFrame(
                self.customers_frame,
                fg_color=BG_COLOR,
                corner_radius=12,
                border_width=1,
                border_color=BORDER_COLOR
            )
            row.pack(
                fill="x",
                padx=8,
                pady=6
            )

            # اطلاعات مشتری
            info_frame = ctk.CTkFrame(
                row,
                fg_color="transparent"
            )
            info_frame.pack(
                side="right",
                fill="x",
                expand=True,
                padx=15,
                pady=12
            )

            ctk.CTkLabel(
                info_frame,
                text=name,
                font=(FONT, 14, "bold"),
                text_color=TEXT_COLOR,
                anchor="e"
            ).pack(anchor="e")

            ctk.CTkLabel(
                info_frame,
                text=f"شماره تماس: {phone}",
                font=(FONT, 12),
                text_color=SECONDARY_COLOR,
                anchor="e"
            ).pack(anchor="e", pady=(5, 0))

            # دکمه حذف
            ctk.CTkButton(
                row,
                text="حذف",
                width=75,
                height=34,
                corner_radius=8,
                font=(FONT, 12),
                fg_color=RED_COLOR,
                hover_color=RED_HOVER,
                command=lambda cid=customer_id: self.delete_customer(cid)
            ).pack(side="left", padx=8, pady=12)

            # دکمه ویرایش
            ctk.CTkButton(
                row,
                text="ویرایش",
                width=75,
                height=34,
                corner_radius=8,
                font=(FONT, 12),
                fg_color=BLUE_COLOR,
                hover_color=BLUE_HOVER,
                command=lambda cid=customer_id: self.edit_customer(cid)
            ).pack(side="left", padx=5, pady=12)

    # ---------------- جست‌وجوی مشتری ----------------

    def search_customers(self, event=None):

        search_text = self.search_entry.get().strip()

        self.show_customers(search_text)

    # ---------------- حذف مشتری ----------------

    def delete_customer(self, customer_id):

        answer = messagebox.askyesno(
            "تأیید حذف",
            "آیا از حذف این مشتری مطمئن هستید؟"
        )

        if not answer:
            return

        connection = get_connection()

        try:
            connection.execute(
                "DELETE FROM customers WHERE id = ?",
                (customer_id,)
            )

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("خطا", str(error))
            return

        finally:
            connection.close()

        self.show_customers(self.search_entry.get().strip())

        messagebox.showinfo(
            "موفق",
            "مشتری با موفقیت حذف شد"
        )

    # ---------------- شروع ویرایش ----------------

    def edit_customer(self, customer_id):

        connection = get_connection()

        try:
            customer = connection.execute(
                """
                SELECT name, phone
                FROM customers
                WHERE id = ?
                """,
                (customer_id,)
            ).fetchone()

        except Exception as error:
            messagebox.showerror("خطا", str(error))
            return

        finally:
            connection.close()

        if customer is None:
            messagebox.showerror(
                "خطا",
                "مشتری موردنظر پیدا نشد"
            )
            return

        name, phone = customer

        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, name)

        self.phone_entry.delete(0, "end")
        self.phone_entry.insert(0, phone)

        self.editing_customer_id = customer_id

        self.save_button.configure(
            text="ذخیره تغییرات",
            command=self.update_customer
        )

        self.cancel_button.pack(side="right", padx=5)

        self.name_entry.focus_set()

    # ---------------- ذخیره ویرایش ----------------

    def update_customer(self):

        data = self.get_customer_data()

        if data is None:
            return

        if self.editing_customer_id is None:
            return

        name, phone = data

        connection = get_connection()

        try:
            connection.execute(
                """
                UPDATE customers
                SET name = ?, phone = ?
                WHERE id = ?
                """,
                (name, phone, self.editing_customer_id)
            )

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("خطا", str(error))
            return

        finally:
            connection.close()

        self.clear_form()

        self.show_customers(self.search_entry.get().strip())

        messagebox.showinfo(
            "موفق",
            "اطلاعات مشتری با موفقیت ویرایش شد"
        )

    # ---------------- لغو ویرایش ----------------

    def cancel_edit(self):
        self.clear_form()

    # ---------------- پاک کردن فرم ----------------

    def clear_form(self):

        self.name_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")

        self.editing_customer_id = None

        self.save_button.configure(
            text="ثبت مشتری",
            command=self.add_customer
        )

        self.cancel_button.pack_forget()

        self.name_entry.focus_set()
