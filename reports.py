
import customtkinter as ctk
from database import get_dashboard_stats, get_connection


# =========================================================
# رنگ‌بندی هماهنگ با سایر صفحات برنامه
# =========================================================

BG_COLOR = "#EEF1FF"
CARD_COLOR = "#FFFFFF"
TEXT_COLOR = "#172033"
SECONDARY_COLOR = "#667085"
BORDER_COLOR = "#E3E8F2"

BLUE_COLOR = "#5278C8"
GREEN_COLOR = "#438B68"
ORANGE_COLOR = "#D58B45"
RED_COLOR = "#D16B68"
PURPLE_COLOR = "#8976BD"


class Reports(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        # قاب اصلی اسکرول‌دار
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.scroll_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        self.scroll_frame.bind(
            "<MouseWheel>",
            self.on_mousewheel
        )

        # عنوان صفحه
        self.create_header()

        # دریافت اطلاعات دیتابیس
        self.load_report_data()

    # =====================================================
    # اسکرول با چرخ موس
    # =====================================================

    def on_mousewheel(self, event):
        self.scroll_frame._parent_canvas.yview_scroll(
            int(-event.delta / 120),
            "units"
        )

    # =====================================================
    # عنوان صفحه
    # =====================================================

    def create_header(self):

        header = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            header,
            text="گزارش‌های مالی",
            font=("A Iranian Sans", 27, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e")

        ctk.CTkLabel(
            header,
            text="بررسی عملکرد مالی، فروش، خرید و موجودی فروشگاه",
            font=("A Iranian Sans", 12),
            text_color=SECONDARY_COLOR
        ).pack(anchor="e", pady=(4, 0))

    # =====================================================
    # فرمت نمایش مبالغ
    # =====================================================

    def money(self, value):

        value = float(value or 0)

        return f"{value:,.0f} تومان"

    # =====================================================
    # ساخت کارت آماری
    # =====================================================

    def create_stat_card(
        self,
        parent,
        title,
        value,
        color,
        column
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD_COLOR,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR
        )

        card.grid(
            row=0,
            column=column,
            padx=7,
            pady=7,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("A Iranian Sans", 13),
            text_color=SECONDARY_COLOR
        ).pack(
            anchor="e",
            padx=15,
            pady=(17, 8)
        )

        ctk.CTkLabel(
            card,
            text=value,
            font=("A Iranian Sans", 17, "bold"),
            text_color=color
        ).pack(
            anchor="e",
            padx=15,
            pady=(3, 18)
        )

        return card

    # =====================================================
    # ساخت عنوان بخش‌ها
    # =====================================================

    def create_section_title(self, parent, title, subtitle=None):

        ctk.CTkLabel(
            parent,
            text=title,
            font=("A Iranian Sans", 18, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=18,
            pady=(17, 4)
        )

        if subtitle:

            ctk.CTkLabel(
                parent,
                text=subtitle,
                font=("A Iranian Sans", 11),
                text_color=SECONDARY_COLOR
            ).pack(
                anchor="e",
                padx=20,
                pady=(0, 12)
            )

    # =====================================================
    # ساخت کارت بخش گزارش
    # =====================================================

    def create_section(self, parent):

        section = ctk.CTkFrame(
            parent,
            fg_color=CARD_COLOR,
            corner_radius=17,
            border_width=1,
            border_color=BORDER_COLOR
        )

        section.pack(
            fill="x",
            padx=15,
            pady=9
        )

        return section

    # =====================================================
    # دریافت اطلاعات گزارش از دیتابیس
    # =====================================================

    def load_report_data(self):

        connection = get_connection()

        try:
            cursor = connection.cursor()

            # ---------------------------------------------
            # آمار کلی
            # ---------------------------------------------

            stats = get_dashboard_stats()

            total_sales = stats["sales"]
            total_expenses = stats["expenses"]
            net_profit = stats["profit"]
            inventory_value = stats["inventory_value"]

            # ---------------------------------------------
            # مجموع خریدها
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(total_cost), 0)
                FROM purchase_batches
            """)

            total_purchases = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # فروش امروز
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(total), 0)
                FROM sales
                WHERE date(sale_date, 'localtime')
                    = date('now', 'localtime')
            """)

            daily_sales = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # فروش ماه جاری
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(total), 0)
                FROM sales
                WHERE strftime('%Y-%m', sale_date, 'localtime')
                    = strftime('%Y-%m', 'now', 'localtime')
            """)

            monthly_sales = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # هزینه امروز
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM expenses
                WHERE date(expense_date, 'localtime')
                    = date('now', 'localtime')
            """)

            daily_expenses = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # هزینه ماه جاری
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM expenses
                WHERE strftime('%Y-%m', expense_date, 'localtime')
                    = strftime('%Y-%m', 'now', 'localtime')
            """)

            monthly_expenses = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # خرید امروز
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(total_cost), 0)
                FROM purchase_batches
                WHERE date(purchase_date, 'localtime')
                    = date('now', 'localtime')
            """)

            daily_purchases = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # خرید ماه جاری
            # ---------------------------------------------

            cursor.execute("""
                SELECT COALESCE(SUM(total_cost), 0)
                FROM purchase_batches
                WHERE strftime('%Y-%m', purchase_date, 'localtime')
                    = strftime('%Y-%m', 'now', 'localtime')
            """)

            monthly_purchases = cursor.fetchone()[0] or 0

            # ---------------------------------------------
            # سود امروز
            # ---------------------------------------------

            cursor.execute("""
                SELECT
                    COALESCE(SUM(s.total), 0),
                    COALESCE(
                        SUM(
                            s.quantity *
                            COALESCE(
                                NULLIF(s.purchase_unit_price, 0),
                                p.purchase_price,
                                0
                            )
                        ),
                        0
                    )
                FROM sales AS s
                LEFT JOIN products AS p
                    ON p.id = s.product_id
                WHERE date(s.sale_date, 'localtime')
                    = date('now', 'localtime')
            """)

            daily_revenue, daily_cost = cursor.fetchone()

            daily_profit = float(daily_revenue or 0) - float(daily_cost or 0) - float(daily_expenses)

            # ---------------------------------------------
            # سود ماه جاری
            # ---------------------------------------------

            cursor.execute("""
                SELECT
                    COALESCE(SUM(s.total), 0),
                    COALESCE(
                        SUM(
                            s.quantity *
                            COALESCE(
                                NULLIF(s.purchase_unit_price, 0),
                                p.purchase_price,
                                0
                            )
                        ),
                        0
                    )
                FROM sales AS s
                LEFT JOIN products AS p
                    ON p.id = s.product_id
                WHERE strftime('%Y-%m', s.sale_date, 'localtime')
                    = strftime('%Y-%m', 'now', 'localtime')
            """)

            monthly_revenue, monthly_cost = cursor.fetchone()

            monthly_profit = (
                float(monthly_revenue or 0)
                - float(monthly_cost or 0)
                - float(monthly_expenses)
            )

            # ---------------------------------------------
            # فروش محصولات برای نمودار
            # ---------------------------------------------

            cursor.execute("""
                SELECT
                    products.name,
                    SUM(sales.total)
                FROM sales
                JOIN products
                    ON products.id = sales.product_id
                GROUP BY products.id, products.name
                ORDER BY SUM(sales.total) DESC
                LIMIT 8
            """)

            product_sales = cursor.fetchall()

            # ---------------------------------------------
            # رتبه‌بندی محصولات
            # ---------------------------------------------

            cursor.execute("""
                SELECT
                    products.name,
                    COALESCE(SUM(sales.quantity), 0)
                FROM products
                LEFT JOIN sales
                    ON products.id = sales.product_id
                GROUP BY products.id, products.name
            """)

            product_ranking = cursor.fetchall()

            # ---------------------------------------------
            # تاریخ انقضای محموله‌ها
            # هر خرید به صورت مستقل نمایش داده می‌شود.
            # ---------------------------------------------

            cursor.execute("""
                SELECT
                    purchase_batches.id,
                    products.name,
                    purchase_batches.base_quantity,
                    purchase_batches.unit,
                    purchase_batches.expiry_date
                FROM purchase_batches
                JOIN products
                    ON products.id = purchase_batches.product_id
                WHERE purchase_batches.expiry_date IS NOT NULL
                    AND TRIM(purchase_batches.expiry_date) <> ''
                ORDER BY purchase_batches.expiry_date ASC
                LIMIT 15
            """)

            expiry_batches = cursor.fetchall()

        finally:
            connection.close()

        # بعد از دریافت اطلاعات، بخش‌های صفحه ساخته می‌شوند.
        self.create_summary_cards(
            total_sales,
            total_expenses,
            net_profit,
            inventory_value,
            total_purchases
        )

        self.create_period_reports(
            daily_sales,
            monthly_sales,
            daily_expenses,
            monthly_expenses,
            daily_purchases,
            monthly_purchases,
            daily_profit,
            monthly_profit
        )

        self.create_sales_chart(product_sales)

        self.create_product_ranking(product_ranking)

        self.create_expiry_report(expiry_batches)

    # =====================================================
    # کارت‌های آماری کلی
    # =====================================================

    def create_summary_cards(
        self,
        sales,
        expenses,
        profit,
        inventory,
        purchases
    ):

        section = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="transparent"
        )

        section.pack(fill="x", padx=10, pady=5)

        cards = [
            ("مجموع فروش", self.money(sales), GREEN_COLOR),
            ("مجموع هزینه‌ها", self.money(expenses), ORANGE_COLOR),
            ("سود خالص", self.money(profit), BLUE_COLOR),
            ("ارزش موجودی انبار", self.money(inventory), PURPLE_COLOR),
            ("مجموع خریدها", self.money(purchases), RED_COLOR)
        ]

        for i in range(5):
            section.grid_columnconfigure(i, weight=1)

        for column, (title, value, color) in enumerate(cards):

            self.create_stat_card(
                section,
                title,
                value,
                color,
                column
            )

    # =====================================================
    # گزارش روزانه و ماهانه
    # =====================================================

    def create_period_reports(
        self,
        daily_sales,
        monthly_sales,
        daily_expenses,
        monthly_expenses,
        daily_purchases,
        monthly_purchases,
        daily_profit,
        monthly_profit
    ):

        section = self.create_section(self.scroll_frame)

        self.create_section_title(
            section,
            "گزارش عملکرد روزانه و ماهانه",
            "مقایسه فروش، هزینه، خرید و سود در بازه‌های زمانی"
        )

        # عنوان ستون‌ها
        header = ctk.CTkFrame(
            section,
            fg_color="#F4F6FC",
            corner_radius=9
        )
        header.pack(fill="x", padx=15, pady=5)

        columns = [
            "عنوان",
            "امروز",
            "ماه جاری"
        ]

        for col, title in enumerate(columns):

            header.grid_columnconfigure(col, weight=1)

            ctk.CTkLabel(
                header,
                text=title,
                font=("A Iranian Sans", 12, "bold"),
                text_color=TEXT_COLOR
            ).grid(
                row=0,
                column=col,
                sticky="ew",
                padx=8,
                pady=11
            )

        rows = [
            ("مجموع فروش", daily_sales, monthly_sales, GREEN_COLOR),
            ("مجموع هزینه‌ها", daily_expenses, monthly_expenses, ORANGE_COLOR),
            ("مجموع خریدها", daily_purchases, monthly_purchases, PURPLE_COLOR),
            ("سود خالص", daily_profit, monthly_profit, BLUE_COLOR)
        ]

        for title, daily, monthly, color in rows:

            row = ctk.CTkFrame(
                section,
                fg_color="transparent"
            )

            row.pack(fill="x", padx=15, pady=4)

            for col in range(3):
                row.grid_columnconfigure(col, weight=1)

            ctk.CTkLabel(
                row,
                text=title,
                font=("A Iranian Sans", 12, "bold"),
                text_color=TEXT_COLOR,
                anchor="e"
            ).grid(
                row=0,
                column=0,
                sticky="ew",
                padx=8,
                pady=10
            )

            ctk.CTkLabel(
                row,
                text=self.money(daily),
                font=("A Iranian Sans", 11),
                text_color=color
            ).grid(
                row=0,
                column=1,
                sticky="ew",
                padx=8,
                pady=10
            )

            ctk.CTkLabel(
                row,
                text=self.money(monthly),
                font=("A Iranian Sans", 11),
                text_color=color
            ).grid(
                row=0,
                column=2,
                sticky="ew",
                padx=8,
                pady=10
            )

        ctk.CTkLabel(
            section,
            text="مبالغ سود با کسر بهای تمام‌شده کالای فروخته‌شده و هزینه‌های ثبت‌شده محاسبه شده‌اند.",
            font=("A Iranian Sans", 10),
            text_color=SECONDARY_COLOR
        ).pack(
            anchor="e",
            padx=18,
            pady=(8, 15)
        )

    # =====================================================
    # نمودار فروش محصولات
    # =====================================================

    def create_sales_chart(self, product_sales):

        section = self.create_section(self.scroll_frame)

        self.create_section_title(
            section,
            "نمودار فروش محصولات",
            "مقایسه مبلغ فروش محصولات بر اساس اطلاعات ثبت‌شده"
        )

        if not product_sales:

            ctk.CTkLabel(
                section,
                text="هنوز فروشی ثبت نشده است.",
                font=("A Iranian Sans", 13),
                text_color=SECONDARY_COLOR
            ).pack(pady=35)

            return

        max_sales = max(
            float(item[1] or 0)
            for item in product_sales
        )

        for product_name, total_sales in product_sales:

            total_sales = float(total_sales or 0)

            row = ctk.CTkFrame(
                section,
                fg_color="#F5F7FC",
                corner_radius=10
            )

            row.pack(
                fill="x",
                padx=15,
                pady=5
            )

            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row,
                text=product_name,
                font=("A Iranian Sans", 11, "bold"),
                text_color=TEXT_COLOR,
                width=130,
                anchor="e"
            ).grid(
                row=0,
                column=2,
                padx=10,
                pady=13
            )

            progress = ctk.CTkProgressBar(
                row,
                height=13,
                corner_radius=10,
                fg_color="#E8EDF7",
                progress_color=BLUE_COLOR
            )

            progress.grid(
                row=0,
                column=1,
                padx=10,
                pady=13,
                sticky="ew"
            )

            ratio = (
                total_sales / max_sales
                if max_sales > 0
                else 0
            )

            progress.set(ratio)

            ctk.CTkLabel(
                row,
                text=self.money(total_sales),
                font=("A Iranian Sans", 10, "bold"),
                text_color=BLUE_COLOR,
                width=125
            ).grid(
                row=0,
                column=0,
                padx=8,
                pady=13
            )

        ctk.CTkLabel(
            section,
            text="این نمودار ۸ محصول با بیشترین مبلغ فروش را نمایش می‌دهد.",
            font=("A Iranian Sans", 10),
            text_color=SECONDARY_COLOR
        ).pack(
            anchor="e",
            padx=18,
            pady=12
        )

    # =====================================================
    # محصولات پرفروش و کم‌فروش
    # =====================================================

    def create_product_ranking(self, product_ranking):

        section = self.create_section(self.scroll_frame)

        self.create_section_title(
            section,
            "رتبه‌بندی محصولات",
            "بر اساس تعداد واحدهای فروخته‌شده"
        )

        top_products = sorted(
            product_ranking,
            key=lambda item: float(item[1] or 0),
            reverse=True
        )[:5]

        least_products = sorted(
            product_ranking,
            key=lambda item: float(item[1] or 0)
        )[:5]

        ranking_frame = ctk.CTkFrame(
            section,
            fg_color="transparent"
        )

        ranking_frame.pack(
            fill="x",
            padx=12,
            pady=(5, 15)
        )

        ranking_frame.grid_columnconfigure((0, 1), weight=1)

        ranking_lists = [
            ("پرفروش‌ترین محصولات", top_products, GREEN_COLOR),
            ("کم‌فروش‌ترین محصولات", least_products, ORANGE_COLOR)
        ]

        for column, (heading, items, color) in enumerate(ranking_lists):

            rank_card = ctk.CTkFrame(
                ranking_frame,
                fg_color="#F5F7FC",
                corner_radius=12
            )

            rank_card.grid(
                row=0,
                column=column,
                padx=6,
                pady=5,
                sticky="nsew"
            )

            ctk.CTkLabel(
                rank_card,
                text=heading,
                font=("A Iranian Sans", 13, "bold"),
                text_color=color
            ).pack(pady=12)

            if not items:

                ctk.CTkLabel(
                    rank_card,
                    text="محصولی ثبت نشده است.",
                    font=("A Iranian Sans", 11),
                    text_color=SECONDARY_COLOR
                ).pack(pady=15)

                continue

            for product_name, quantity in items:

                ctk.CTkLabel(
                    rank_card,
                    text=f"{product_name}  |  {quantity:g} عدد",
                    font=("A Iranian Sans", 11),
                    text_color=TEXT_COLOR
                ).pack(
                    anchor="e",
                    padx=12,
                    pady=6
                )

    # =====================================================
    # گزارش تاریخ انقضای محموله‌ها
    # =====================================================

    def create_expiry_report(self, expiry_batches):

        section = self.create_section(self.scroll_frame)

        self.create_section_title(
            section,
            "تاریخ انقضای محموله‌های خرید",
            "هر خرید به‌صورت جداگانه نمایش داده می‌شود؛ حتی اگر محصول یکسان باشد."
        )

        if not expiry_batches:

            ctk.CTkLabel(
                section,
                text="هنوز تاریخ انقضایی برای محموله‌ها ثبت نشده است.",
                font=("A Iranian Sans", 12),
                text_color=SECONDARY_COLOR
            ).pack(pady=25)

            return

        header = ctk.CTkFrame(
            section,
            fg_color="#F4F6FC",
            corner_radius=9
        )

        header.pack(fill="x", padx=12, pady=5)

        headers = [
            "شماره محموله",
            "نام محصول",
            "تعداد",
            "واحد خرید",
            "تاریخ انقضا"
        ]

        for col, title in enumerate(headers):

            header.grid_columnconfigure(col, weight=1)

            ctk.CTkLabel(
                header,
                text=title,
                font=("A Iranian Sans", 10, "bold"),
                text_color=TEXT_COLOR
            ).grid(
                row=0,
                column=col,
                sticky="ew",
                padx=3,
                pady=10
            )

        for batch_id, name, quantity, unit, expiry_date in expiry_batches:

            row = ctk.CTkFrame(
                section,
                fg_color="#F9FAFD",
                corner_radius=8
            )

            row.pack(fill="x", padx=12, pady=3)

            values = [
                str(batch_id),
                str(name),
                f"{float(quantity or 0):g}",
                str(unit or "عدد"),
                str(expiry_date)
            ]

            for col, value in enumerate(values):

                row.grid_columnconfigure(col, weight=1)

                ctk.CTkLabel(
                    row,
                    text=value,
                    font=("A Iranian Sans", 10),
                    text_color=TEXT_COLOR
                ).grid(
                    row=0,
                    column=col,
                    sticky="ew",
                    padx=3,
                    pady=9
                )

        ctk.CTkLabel(
            section,
            text="نمایش حداکثر ۱۵ محموله دارای تاریخ انقضا.",
            font=("A Iranian Sans", 10),
            text_color=SECONDARY_COLOR
        ).pack(
            anchor="e",
            padx=18,
            pady=12
        )
