
import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


# ---------------- رنگ‌بندی هماهنگ با داشبورد ----------------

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


class Expenses(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.editing_expense_id = None

        # ---------------- عنوان صفحه ----------------

        title = ctk.CTkLabel(
            self,
            text="مدیریت هزینه‌ها",
            font=(FONT, 28, "bold"),
            text_color=TEXT_COLOR
        )
        title.pack(anchor="e", padx=25, pady=(20, 10))

        description = ctk.CTkLabel(
            self,
            text="ثبت، مدیریت و پیگیری هزینه‌های فروشگاه",
            font=(FONT, 13),
            text_color=SECONDARY_COLOR
        )
        description.pack(anchor="e", padx=28, pady=(0, 15))

        # ---------------- فرم ثبت هزینه ----------------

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
            text="اطلاعات هزینه",
            font=(FONT, 18, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e", padx=20, pady=(15, 10))

        self.title_entry = ctk.CTkEntry(
            self.form,
            placeholder_text="عنوان هزینه",
            width=300,
            height=42,
            font=(FONT, 13),
            justify="right",
            fg_color=BG_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            placeholder_text_color=SECONDARY_COLOR
        )
        self.title_entry.pack(anchor="e", padx=20, pady=7)

        self.amount_entry = ctk.CTkEntry(
            self.form,
            placeholder_text="مبلغ هزینه (تومان)",
            width=300,
            height=42,
            font=(FONT, 13),
            justify="right",
            fg_color=BG_COLOR,
            border_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            placeholder_text_color=SECONDARY_COLOR
        )
        self.amount_entry.pack(anchor="e", padx=20, pady=7)

        # ---------------- دکمه‌ها ----------------

        self.button_frame = ctk.CTkFrame(
            self.form,
            fg_color="transparent"
        )
        self.button_frame.pack(anchor="e", padx=20, pady=(10, 18))

        self.save_button = ctk.CTkButton(
            self.button_frame,
            text="ثبت هزینه",
            width=140,
            height=40,
            corner_radius=10,
            font=(FONT, 13, "bold"),
            fg_color=GREEN_COLOR,
            hover_color=GREEN_HOVER,
            command=self.add_expense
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

        # ---------------- فهرست هزینه‌ها ----------------

        self.expenses_frame = ctk.CTkScrollableFrame(
            self,
            label_text="فهرست هزینه‌ها",
            label_font=(FONT, 17, "bold"),
            fg_color=CARD_COLOR,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.expenses_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        # اسکرول با چرخ موس در ویندوز
        self.expenses_frame.bind(
            "<Enter>",
            self.enable_mousewheel
        )

        self.expenses_frame.bind(
            "<Leave>",
            self.disable_mousewheel
        )

        # حرکت بین فیلدها با Enter
        self.title_entry.bind(
            "<Return>",
            lambda event: self.amount_entry.focus_set()
        )

        self.amount_entry.bind(
            "<Return>",
            lambda event: self.save_button.invoke()
        )

        self.show_expenses()

    # ---------------- اسکرول با موس ----------------

    def enable_mousewheel(self, event=None):
        self.bind("<MouseWheel>", self.on_mousewheel)


    def disable_mousewheel(self, event=None):   
        self.unbind("<MouseWheel>")

    def on_mousewheel(self, event):
        self.expenses_frame._parent_canvas.yview_scroll(
            int(-event.delta / 120),
            "units"
        )

    # ---------------- بررسی مبلغ ----------------

    def get_valid_data(self):
        title = self.title_entry.get().strip()
        amount_text = self.amount_entry.get().strip().replace(",", "")

        if not title or not amount_text:
            messagebox.showwarning(
                "هشدار",
                "لطفاً عنوان و مبلغ هزینه را وارد کنید"
            )
            return None

        try:
            amount = float(amount_text)

            if amount <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "خطا",
                "مبلغ باید یک عدد مثبت و معتبر باشد"
            )
            return None

        return title, amount

    # ---------------- ثبت هزینه ----------------

    def add_expense(self):

        data = self.get_valid_data()

        if data is None:
            return

        title, amount = data

        connection = get_connection()

        try:
            connection.execute(
                """
                INSERT INTO expenses (title, amount)
                VALUES (?, ?)
                """,
                (title, amount)
            )

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("خطای دیتابیس", str(error))
            return

        finally:
            connection.close()

        self.clear_form()
        self.show_expenses()

        messagebox.showinfo(
            "موفق",
            "هزینه با موفقیت ثبت شد"
        )

    # ---------------- نمایش هزینه‌ها ----------------

    def show_expenses(self):

        for widget in self.expenses_frame.winfo_children():
            widget.destroy()

        connection = get_connection()

        try:
            expenses = connection.execute(
                """
                SELECT id, title, amount
                FROM expenses
                ORDER BY id DESC
                """
            ).fetchall()

        except Exception as error:
            messagebox.showerror("خطای دیتابیس", str(error))
            return

        finally:
            connection.close()

        if not expenses:
            ctk.CTkLabel(
                self.expenses_frame,
                text="هنوز هزینه‌ای ثبت نشده است",
                font=(FONT, 15),
                text_color=SECONDARY_COLOR
            ).pack(pady=35)

            return

        for expense in expenses:

            expense_id, title, amount = expense

            row = ctk.CTkFrame(
                self.expenses_frame,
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

            # اطلاعات هزینه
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
                text=title,
                font=(FONT, 14, "bold"),
                text_color=TEXT_COLOR,
                anchor="e"
            ).pack(anchor="e")

            ctk.CTkLabel(
                info_frame,
                text=f"{amount:,.0f} تومان",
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
                command=lambda eid=expense_id: self.delete_expense(eid)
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
                command=lambda eid=expense_id: self.edit_expense(eid)
            ).pack(side="left", padx=5, pady=12)

    # ---------------- حذف هزینه ----------------

    def delete_expense(self, expense_id):

        answer = messagebox.askyesno(
            "تأیید حذف",
            "آیا از حذف این هزینه مطمئن هستید؟"
        )

        if not answer:
            return

        connection = get_connection()

        try:
            connection.execute(
                "DELETE FROM expenses WHERE id = ?",
                (expense_id,)
            )

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("خطا", str(error))
            return

        finally:
            connection.close()

        self.show_expenses()

        messagebox.showinfo(
            "موفق",
            "هزینه با موفقیت حذف شد"
        )

    # ---------------- شروع ویرایش ----------------

    def edit_expense(self, expense_id):

        connection = get_connection()

        try:
            expense = connection.execute(
                """
                SELECT title, amount
                FROM expenses
                WHERE id = ?
                """,
                (expense_id,)
            ).fetchone()

        except Exception as error:
            messagebox.showerror("خطا", str(error))
            return

        finally:
            connection.close()

        if expense is None:
            messagebox.showerror(
                "خطا",
                "هزینه موردنظر پیدا نشد"
            )
            return

        title, amount = expense

        self.title_entry.delete(0, "end")
        self.title_entry.insert(0, title)

        self.amount_entry.delete(0, "end")
        self.amount_entry.insert(0, str(amount))

        self.editing_expense_id = expense_id

        self.save_button.configure(
            text="ذخیره تغییرات",
            command=self.update_expense
        )

        self.cancel_button.pack(side="right", padx=5)

        self.title_entry.focus_set()

    # ---------------- ذخیره ویرایش ----------------

    def update_expense(self):

        data = self.get_valid_data()

        if data is None:
            return

        if self.editing_expense_id is None:
            return

        title, amount = data

        connection = get_connection()

        try:
            connection.execute(
                """
                UPDATE expenses
                SET title = ?, amount = ?
                WHERE id = ?
                """,
                (title, amount, self.editing_expense_id)
            )

            connection.commit()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("خطا", str(error))
            return

        finally:
            connection.close()

        self.clear_form()
        self.show_expenses()

        messagebox.showinfo(
            "موفق",
            "هزینه با موفقیت ویرایش شد"
        )

    # ---------------- لغو ویرایش ----------------

    def cancel_edit(self):

        self.clear_form()

    # ---------------- پاک کردن فرم ----------------

    def clear_form(self):

        self.title_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")

        self.editing_expense_id = None

        self.save_button.configure(
            text="ثبت هزینه",
            command=self.add_expense
        )

        self.cancel_button.pack_forget()

        self.title_entry.focus_set()
