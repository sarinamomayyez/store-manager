
import customtkinter as ctk

from dashboard import Dashboard
from products import Products
from sales import Sales
from purchases import Purchases
from expenses import Expenses
from customers import Customers
from reports import Reports
from settings import Settings


# تنظیم ظاهر کلی برنامه
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# رنگ‌های اصلی برنامه
BG_COLOR = "#F3EFE5"
CARD_COLOR = "#FFFCF6"
SIDEBAR_COLOR = "#FFFCF6"
TEXT_COLOR = "#333333"
BLUE_COLOR = "#315BB5"
HOVER_COLOR = "#E8E3D9"


class StoreManager(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("سیستم مالی فروشگاه")
        self.geometry("1200x750")
        self.minsize(1000, 650)

        # رنگ پس‌زمینه اصلی
        self.configure(fg_color=BG_COLOR)

        # ساخت منوی سمت راست
        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=SIDEBAR_COLOR
        )

        self.sidebar.pack(side="right", fill="y")
        self.sidebar.pack_propagate(False)

        # عنوان منو
        ctk.CTkLabel(
            self.sidebar,
            text="مدیریت فروشگاه",
            font=("Vazirmatn", 21, "bold"),
            text_color=BLUE_COLOR
        ).pack(pady=35)

        # فضای نمایش صفحات
        self.content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        # فهرست صفحات
        pages = [
            "داشبورد",
            "محصولات",
            "خرید",
            "فروش",
            "هزینه‌ها",
            "مشتریان",
            "گزارش‌ها",
            "تنظیمات"
        ]

        # نگهداری دکمه‌های منو
        self.page_buttons = {}

        for page in pages:

            button = ctk.CTkButton(
                self.sidebar,
                text=page,
                height=45,
                anchor="e",
                fg_color="transparent",
                hover_color=HOVER_COLOR,
                text_color=TEXT_COLOR,
                font=("Vazirmatn", 14),
                corner_radius=10,
                command=lambda p=page: self.show_page(p)
            )

            button.pack(fill="x", padx=15, pady=5)

            self.page_buttons[page] = button

        # نمایش صفحه اولیه
        self.show_page("داشبورد")

    def show_page(self, page):

        # حذف صفحه قبلی
        for widget in self.content.winfo_children():
            widget.destroy()

        # تغییر رنگ دکمه انتخاب‌شده
        for name, button in self.page_buttons.items():

            if name == page:
                button.configure(
                    fg_color=BLUE_COLOR,
                    text_color="#FFFFFF",
                    hover_color="#264A98"
                )

            else:
                button.configure(
                    fg_color="transparent",
                    text_color=TEXT_COLOR,
                    hover_color=HOVER_COLOR
                )

        # نمایش صفحه انتخاب‌شده
        if page == "داشبورد":
            Dashboard(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "محصولات":
            Products(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "خرید":
            Purchases(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "فروش":
            Sales(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "هزینه‌ها":
            Expenses(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "مشتریان":
            Customers(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "گزارش‌ها":
            Reports(self.content).pack(
                fill="both",
                expand=True
            )

        elif page == "تنظیمات":
            Settings(self.content).pack(
                fill="both",
                expand=True
            )

        else:
            ctk.CTkLabel(
                self.content,
                text=page,
                font=("Vazirmatn", 28, "bold"),
                text_color=TEXT_COLOR
            ).pack(pady=30)


if __name__ == "__main__":
    app = StoreManager()
    app.mainloop()
