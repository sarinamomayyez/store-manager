import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


# رنگ‌های پوسته روشن
LIGHT_THEME = {
    "background": "#F3EFE5",
    "card": "#FFFCF6",
    "text": "#333333",
    "secondary": "#777777",
    "border": "#E5DED0",
    "input": "#FAFBFF",
    "blue": "#315BB5",
    "blue_hover": "#264A98",
    "scrollbar": "#C5C9D2",
}

# رنگ‌های پوسته تیره
DARK_THEME = {
    "background": "#171D2B",
    "card": "#222B3D",
    "text": "#F1F3F7",
    "secondary": "#B0B8C8",
    "border": "#354158",
    "input": "#293449",
    "blue": "#5278C8",
    "blue_hover": "#3F62AA",
    "scrollbar": "#536079",
}

FONT = "Vazirmatn"


class Settings(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        # متغیرهای نگهداری تنظیمات
        self.theme_var = ctk.StringVar(value="روشن")
        self.auto_time_var = ctk.BooleanVar(value=True)
        self.store_name_value = ""

        # ابتدا تنظیمات قبلی از دیتابیس خوانده می‌شوند
        self.load_settings_from_database()

        # پوسته انتخاب‌شده اعمال می‌شود
        self.apply_theme(update_widgets=False)

        # ساخت ظاهر صفحه
        self.create_widgets()

        # قرار دادن اطلاعات ذخیره‌شده در ورودی‌ها
        self.store_name_entry.insert(0, self.store_name_value)

    # -------------------------------------------------
    # انتخاب رنگ‌های پوسته
    # -------------------------------------------------

    def get_colors(self):
        if self.theme_var.get() == "تیره":
            return DARK_THEME
        return LIGHT_THEME

    # -------------------------------------------------
    # اعمال پوسته
    # -------------------------------------------------

    def apply_theme(self, update_widgets=True):
        is_dark = self.theme_var.get() == "تیره"
        colors = DARK_THEME if is_dark else LIGHT_THEME

        # تغییر حالت کلی CustomTkinter
        ctk.set_appearance_mode("dark" if is_dark else "light")

        # تغییر رنگ پس‌زمینه پنجره اصلی
        try:
            self.winfo_toplevel().configure(
                fg_color=colors["background"]
            )
        except Exception:
            pass

        # در صورت وجود رابط کاربری، رنگ اجزای همین صفحه هم عوض می‌شود
        if update_widgets and hasattr(self, "settings_card"):
            self.configure(fg_color="transparent")
            self.scroll_frame.configure(
                fg_color="transparent",
                scrollbar_button_color=colors["scrollbar"],
                scrollbar_button_hover_color=colors["blue"]
            )
            self.settings_card.configure(
                fg_color=colors["card"],
                border_color=colors["border"]
            )

            for label in self.labels:
                label.configure(text_color=colors["text"])

            for label in self.secondary_labels:
                label.configure(text_color=colors["secondary"])

            self.store_name_entry.configure(
                fg_color=colors["input"],
                border_color=colors["border"],
                text_color=colors["text"],
                placeholder_text_color=colors["secondary"]
            )

            self.auto_time_checkbox.configure(
                text_color=colors["text"],
                fg_color=colors["blue"],
                hover_color=colors["blue_hover"],
                border_color=colors["border"]
            )

            self.save_button.configure(
                fg_color=colors["blue"],
                hover_color=colors["blue_hover"],
                text_color="#FFFFFF"
            )

    # -------------------------------------------------
    # ساخت اجزای صفحه تنظیمات
    # -------------------------------------------------

    def create_widgets(self):
        colors = self.get_colors()

        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=colors["scrollbar"],
            scrollbar_button_hover_color=colors["blue"]
        )
        self.scroll_frame.pack(fill="both", expand=True)

        self.labels = []
        self.secondary_labels = []

        # عنوان صفحه
        title = ctk.CTkLabel(
            self.scroll_frame,
            text="تنظیمات برنامه",
            font=(FONT, 28, "bold"),
            text_color=colors["text"],
            anchor="e"
        )
        title.pack(fill="x", pady=(10, 25))
        self.labels.append(title)

        self.settings_card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=colors["card"],
            corner_radius=18,
            border_width=1,
            border_color=colors["border"]
        )
        self.settings_card.pack(fill="x", padx=5, pady=5)

        # بخش ظاهر برنامه
        appearance_title = ctk.CTkLabel(
            self.settings_card,
            text="ظاهر برنامه",
            font=(FONT, 19, "bold"),
            text_color=colors["text"],
            anchor="e"
        )
        appearance_title.pack(fill="x", padx=25, pady=(25, 8))
        self.labels.append(appearance_title)

        appearance_description = ctk.CTkLabel(
            self.settings_card,
            text="پوسته دلخواه خود را برای برنامه انتخاب کنید.",
            font=(FONT, 12),
            text_color=colors["secondary"],
            anchor="e"
        )
        appearance_description.pack(fill="x", padx=25, pady=(0, 12))
        self.secondary_labels.append(appearance_description)

        self.theme_selector = ctk.CTkSegmentedButton(
            self.settings_card,
            values=["روشن", "تیره"],
            variable=self.theme_var,
            command=self.on_theme_change,
            height=40,
            font=(FONT, 13),
            selected_color=colors["blue"],
            selected_hover_color=colors["blue_hover"],
            unselected_color=colors["input"],
            unselected_hover_color=colors["border"],
            text_color=colors["text"]
        )
        self.theme_selector.pack(
            anchor="e",
            padx=25,
            pady=(0, 25)
        )

        # جداکننده ظاهری
        divider = ctk.CTkFrame(
            self.settings_card,
            height=1,
            fg_color=colors["border"]
        )
        divider.pack(fill="x", padx=25, pady=(0, 20))

        # بخش اطلاعات فروشگاه
        store_title = ctk.CTkLabel(
            self.settings_card,
            text="اطلاعات عمومی فروشگاه",
            font=(FONT, 19, "bold"),
            text_color=colors["text"],
            anchor="e"
        )
        store_title.pack(fill="x", padx=25, pady=(0, 8))
        self.labels.append(store_title)

        store_description = ctk.CTkLabel(
            self.settings_card,
            text="نام فروشگاه در سربرگ رسیدهای فروش نمایش داده می‌شود.",
            font=(FONT, 12),
            text_color=colors["secondary"],
            anchor="e"
        )
        store_description.pack(fill="x", padx=25, pady=(0, 15))
        self.secondary_labels.append(store_description)

        store_name_label = ctk.CTkLabel(
            self.settings_card,
            text="نام فروشگاه",
            font=(FONT, 14, "bold"),
            text_color=colors["text"],
            anchor="e"
        )
        store_name_label.pack(fill="x", padx=25, pady=(0, 8))
        self.labels.append(store_name_label)

        self.store_name_entry = ctk.CTkEntry(
            self.settings_card,
            placeholder_text="نام فروشگاه را وارد کنید",
            height=45,
            font=(FONT, 14),
            justify="right",
            fg_color=colors["input"],
            border_color=colors["border"],
            text_color=colors["text"],
            placeholder_text_color=colors["secondary"],
            corner_radius=10
        )
        self.store_name_entry.pack(fill="x", padx=25, pady=(0, 22))
        self.store_name_entry.bind(
            "<Return>",
            lambda event: self.save_settings()
        )

        # بخش تاریخ و ساعت فاکتور
        time_title = ctk.CTkLabel(
            self.settings_card,
            text="تنظیم تاریخ و ساعت فاکتور",
            font=(FONT, 16, "bold"),
            text_color=colors["text"],
            anchor="e"
        )
        time_title.pack(fill="x", padx=25, pady=(0, 10))
        self.labels.append(time_title)

        self.auto_time_checkbox = ctk.CTkCheckBox(
            self.settings_card,
            text="ثبت خودکار ساعت سیستم روی فاکتور",
            variable=self.auto_time_var,
            font=(FONT, 13),
            text_color=colors["text"],
            fg_color=colors["blue"],
            hover_color=colors["blue_hover"],
            border_color=colors["border"],
            corner_radius=5
        )
        self.auto_time_checkbox.pack(
            anchor="e",
            padx=25,
            pady=(5, 8)
        )

        time_description = ctk.CTkLabel(
            self.settings_card,
            text="در صورت غیرفعال بودن، فقط تاریخ روی فاکتور نمایش داده می‌شود.",
            font=(FONT, 11),
            text_color=colors["secondary"],
            anchor="e"
        )
        time_description.pack(fill="x", padx=25, pady=(0, 22))
        self.secondary_labels.append(time_description)

        # دکمه ذخیره
        self.save_button = ctk.CTkButton(
            self.settings_card,
            text="ذخیره تنظیمات",
            height=45,
            font=(FONT, 14, "bold"),
            fg_color=colors["blue"],
            hover_color=colors["blue_hover"],
            text_color="#FFFFFF",
            corner_radius=10,
            command=self.save_settings
        )
        self.save_button.pack(
            anchor="e",
            padx=25,
            pady=(0, 25)
        )

    # -------------------------------------------------
    # تغییر فوری پیش‌نمایش پوسته
    # -------------------------------------------------

    def on_theme_change(self, selected_theme):
        self.theme_var.set(selected_theme)
        self.apply_theme(update_widgets=True)

    # -------------------------------------------------
    # خواندن تنظیمات از دیتابیس
    # -------------------------------------------------

    def load_settings_from_database(self):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)

            cursor.execute(
                "SELECT value FROM settings WHERE key = ?",
                ("store_name",)
            )
            store_result = cursor.fetchone()

            if store_result and store_result[0]:
                self.store_name_value = store_result[0]

            cursor.execute(
                "SELECT value FROM settings WHERE key = ?",
                ("auto_time",)
            )
            time_result = cursor.fetchone()

            self.auto_time_var.set(
                time_result[0] == "1" if time_result else True
            )

            # خواندن پوسته ذخیره‌شده
            cursor.execute(
                "SELECT value FROM settings WHERE key = ?",
                ("appearance_mode",)
            )
            theme_result = cursor.fetchone()

            if theme_result and theme_result[0] in ("روشن", "تیره"):
                self.theme_var.set(theme_result[0])
            else:
                self.theme_var.set("روشن")

            connection.commit()

        except Exception as error:
            messagebox.showerror(
                "خطا",
                f"خطا در بارگذاری تنظیمات:\n{error}"
            )

        finally:
            connection.close()

    # -------------------------------------------------
    # ذخیره همه تنظیمات
    # -------------------------------------------------

    def save_settings(self):
        store_name = self.store_name_entry.get().strip()
        auto_time = "1" if self.auto_time_var.get() else "0"
        appearance_mode = self.theme_var.get()

        if not store_name:
            messagebox.showwarning(
                "توجه",
                "لطفاً نام فروشگاه را وارد کنید."
            )
            self.store_name_entry.focus_set()
            return

        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)

            settings_to_save = {
                "store_name": store_name,
                "auto_time": auto_time,
                "appearance_mode": appearance_mode
            }

            for key, value in settings_to_save.items():
                cursor.execute("""
                    INSERT INTO settings (key, value)
                    VALUES (?, ?)
                    ON CONFLICT(key)
                    DO UPDATE SET value = excluded.value
                """, (key, value))

            connection.commit()

            messagebox.showinfo(
                "موفقیت",
                "تنظیمات با موفقیت ذخیره شد."
            )

        except Exception as error:
            connection.rollback()
            messagebox.showerror(
                "خطا",
                f"ذخیره تنظیمات انجام نشد:\n{error}"
            )

        finally:
            connection.close()
