import tkinter as tk
import customtkinter as ctk
import sqlite3
import jdatetime

from database import (
    get_dashboard_stats,
    get_low_stock_products,
    get_connection
)


# =========================================================
# ۱. تنظیمات رنگ، فونت و ظاهر
# =========================================================

FONT = "A Iranian Sans"

BG_COLOR = "#EEF1FF"
CARD_COLOR = "#FFFFFF"

TEXT_COLOR = "#172033"
SECONDARY_TEXT = "#667085"

BLUE = "#315BB5"
GREEN = "#287D50"
RED = "#B83A36"
ORANGE = "#D58B24"
PURPLE = "#7650A6"
TEAL = "#287F83"

BORDER_COLOR = "#E1E6F0"

# رنگ پس‌زمینه کارت‌های آماری
CARD_COLORS = {
    "sales": "#DCEAFF",
    "expenses": "#FFEBD8",
    "profit": "#DDF2E5",
    "products": "#EAE2FA",
    "low_stock": "#FCE1E3",
    "inventory": "#DDF2F5"
}


# =========================================================
# ۲. کلاس اصلی داشبورد
# =========================================================

class Dashboard(ctk.CTkScrollableFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color=BG_COLOR,
            corner_radius=0
        )

        self.stats = get_dashboard_stats()
        self.low_stock_products = get_low_stock_products()
        self.smart_alerts = self.get_smart_alerts()

        # دریافت اطلاعات نمودارها
        self.weekly_sales = self.get_weekly_sales()
        self.category_sales = self.get_category_sales()

        # ساخت بخش‌های داشبورد
        self.create_header()
        self.create_stat_cards()
        self.create_charts()
        self.create_smart_alert_section()
        self.create_bottom_sections()


    # =====================================================
    # ۳. ابزارهای عمومی
    # =====================================================

    def money(self, value):

        try:
            return f"{float(value):,.0f} تومان"
        except (TypeError, ValueError):
            return "۰ تومان"


    def create_card(self, parent, color=CARD_COLOR, border=BORDER_COLOR):

        return ctk.CTkFrame(
            parent,
            fg_color=color,
            corner_radius=18,
            border_width=1,
            border_color=border
        )


    # =====================================================
    # ۴. عنوان بالای داشبورد
    # =====================================================

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(20, 12)
        )

        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=1)

        # عنوان اصلی
        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        title_frame.grid(
            row=0,
            column=1,
            sticky="e"
        )

        ctk.CTkLabel(
            title_frame,
            text="داشبورد مدیریتی",
            font=(FONT, 27, "bold"),
            text_color=TEXT_COLOR
        ).pack(anchor="e")

        ctk.CTkLabel(
            title_frame,
            text="خلاصه وضعیت مالی و موجودی فروشگاه",
            font=(FONT, 13),
            text_color=SECONDARY_TEXT
        ).pack(
            anchor="e",
            pady=(4, 0)
        )

        # تاریخ امروز
        date_frame = ctk.CTkFrame(
            header,
            fg_color=CARD_COLOR,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR
        )

        date_frame.grid(
            row=0,
            column=0,
            sticky="w",
            padx=5
        )

        # دریافت تاریخ شمسی امروز
        today = jdatetime.date.today()

# نام ماه‌های شمسی
        months = [
            "فروردین", "اردیبهشت", "خرداد",
            "تیر", "مرداد", "شهریور",
            "مهر", "آبان", "آذر",
            "دی", "بهمن", "اسفند"
        ]

        # تبدیل اعداد انگلیسی به فارسی
        persian_digits = str.maketrans(
            "0123456789",
            "۰۱۲۳۴۵۶۷۸۹"
        )

        date_text = (
            f"{today.day} {months[today.month - 1]} {today.year}"
        )

        date_text = date_text.translate(persian_digits)

        # نمایش تاریخ کنار عبارت امروز
        ctk.CTkLabel(
            date_frame,
            text=f"📅  امروز | {date_text}",
            font=(FONT, 13, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            padx=18,
            pady=12
        )


    # =====================================================
    # ۵. کارت‌های آماری
    # =====================================================

    def create_stat_cards(self):

        cards_container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        cards_container.pack(
            fill="x",
            padx=18,
            pady=(5, 12)
        )

        # شش ستون با عرض برابر
        for column in range(6):
            cards_container.grid_columnconfigure(
                column,
                weight=1
            )

        cards = [
            {
                "title": "مجموع فروش",
                "value": self.money(self.stats["sales"]),
                "icon": "🛒",
                "color": BLUE,
                "bg": CARD_COLORS["sales"]
            },
            {
                "title": "مجموع هزینه‌ها",
                "value": self.money(self.stats["expenses"]),
                "icon": "🪙",
                "color": ORANGE,
                "bg": CARD_COLORS["expenses"]
            },
            {
                "title": "سود خالص",
                "value": self.money(self.stats["profit"]),
                "icon": "📈",
                "color": GREEN,
                "bg": CARD_COLORS["profit"]
            },
            {
                "title": "تعداد محصولات",
                "value": f'{self.stats["products"]:,}',
                "icon": "📦",
                "color": PURPLE,
                "bg": CARD_COLORS["products"]
            },
            {
                "title": "محصولات کم‌موجودی",
                "value": f"{len(self.low_stock_products):,}",
                "icon": "⚠️",
                "color": RED,
                "bg": CARD_COLORS["low_stock"]
            },
            {
                "title": "ارزش موجودی انبار",
                "value": self.money(self.stats["inventory_value"]),
                "icon": "🏬",
                "color": TEAL,
                "bg": CARD_COLORS["inventory"]
            }
        ]

        # کارت‌ها از راست به چپ چیده می‌شوند.
        for index, item in enumerate(cards):

            column = 5 - index

            self.create_stat_card(
                cards_container,
                item,
                column
            )


    def create_stat_card(self, parent, item, column):

        card = ctk.CTkFrame(
            parent,
            fg_color=item["bg"],
            corner_radius=17,
            border_width=1,
            border_color="#D8DFEA",
            height=150
        )

        card.grid(
            row=0,
            column=column,
            padx=5,
            pady=5,
            sticky="nsew"
        )

        card.grid_propagate(False)

        # آیکون
        ctk.CTkLabel(
            card,
            text=item["icon"],
            font=(FONT, 25),
            text_color=item["color"]
        ).pack(pady=(13, 2))

        # عنوان کارت
        ctk.CTkLabel(
            card,
            text=item["title"],
            font=(FONT, 13, "bold"),
            text_color=TEXT_COLOR
        ).pack(pady=(2, 5))

        # مقدار کارت
        ctk.CTkLabel(
            card,
            text=item["value"],
            font=(FONT, 17, "bold"),
            text_color=item["color"]
        ).pack(pady=(2, 10))


    # =====================================================
    # ۶. دریافت فروش هفت روز اخیر
    # =====================================================

    def get_weekly_sales(self):

        connection = get_connection()

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    date(sale_date) AS sale_day,
                    COALESCE(SUM(total), 0)
                FROM sales
                WHERE date(sale_date) >= date('now', '-6 days')
                GROUP BY date(sale_date)
                ORDER BY sale_day
            """)

            rows = cursor.fetchall()

            sales_by_date = {
                row[0]: row[1]
                for row in rows
                if row[0]
            }

            from datetime import date, timedelta

            today = date.today()

            result = []

            # نام روزهای هفته
            day_names = [
                "دوشنبه",
                "سه‌شنبه",
                "چهارشنبه",
                "پنجشنبه",
                "جمعه",
                "شنبه",
                "یکشنبه"
            ]

            for index in range(6, -1, -1):

                current_day = today - timedelta(days=index)

                date_key = current_day.isoformat()

                result.append({
                    "day": day_names[current_day.weekday()],
                    "value": sales_by_date.get(date_key, 0)
                })

            return result

        except Exception as error:

            print("خطا در دریافت فروش هفتگی:", error)
            return []

        finally:
            connection.close()


    # =====================================================
    # ۷. دریافت فروش بر اساس دسته‌بندی
    # =====================================================

    def get_category_sales(self):

        connection = get_connection()

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    COALESCE(p.category, 'بدون دسته‌بندی'),
                    COALESCE(SUM(s.total), 0)
                FROM sales AS s
                LEFT JOIN products AS p
                    ON p.id = s.product_id
                GROUP BY p.category
                HAVING SUM(s.total) > 0
                ORDER BY SUM(s.total) DESC
                LIMIT 5
            """)

            return cursor.fetchall()

        except Exception as error:

            print("خطا در دریافت دسته‌بندی فروش:", error)
            return []

        finally:
            connection.close()


    # =====================================================
    # ۸. بخش نمودارها
    # =====================================================

    def create_charts(self):

        charts_container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        charts_container.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(5, 10)
        )

        charts_container.grid_columnconfigure(
            0,
            weight=3
        )

        charts_container.grid_columnconfigure(
            1,
            weight=2
        )

        charts_container.grid_rowconfigure(
            0,
            weight=1
        )

        # نمودار خطی سمت چپ
        self.create_sales_chart(charts_container)

        # نمودار دایره‌ای سمت راست
        self.create_category_chart(charts_container)


    # =====================================================
    # ۹. نمودار خطی فروش
    # =====================================================

    def create_sales_chart(self, parent):

        card = self.create_card(parent)

        card.grid(
            row=0,
            column=0,
            padx=(0, 8),
            pady=5,
            sticky="nsew"
        )

        # عنوان نمودار
        ctk.CTkLabel(
            card,
            text="نمودار فروش ۷ روز اخیر",
            font=(FONT, 17, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=20,
            pady=(15, 5)
        )

        self.sales_canvas = tk.Canvas(
            card,
            bg=CARD_COLOR,
            highlightthickness=0,
            height=235
        )

        self.sales_canvas.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self.draw_sales_chart()


    def draw_sales_chart(self):

        canvas = self.sales_canvas

        canvas.delete("all")

        width = 650
        height = 240

        values = [
            item["value"]
            for item in self.weekly_sales
        ]

        if not values:
            values = [0] * 7

        max_value = max(values) if max(values) > 0 else 1

        left = 55
        right = width - 25
        top = 25
        bottom = height - 40

        # خطوط افقی نمودار
        for index in range(5):

            y = top + index * (bottom - top) / 4

            canvas.create_line(
                left,
                y,
                right,
                y,
                fill="#E7EBF3",
                width=1
            )

            label_value = max_value * (4 - index) / 4

            canvas.create_text(
                30,
                y,
                text=f"{label_value / 1000000:.0f}M",
                fill=SECONDARY_TEXT,
                font=(FONT, 9)
            )

        # محاسبه نقاط نمودار
        points = []

        for index, value in enumerate(values):

            x = left + index * (right - left) / 6

            y = bottom - (
                value / max_value
            ) * (bottom - top)

            points.append((x, y))

        # رسم خطوط بین نقاط
        for index in range(len(points) - 1):

            x1, y1 = points[index]
            x2, y2 = points[index + 1]

            canvas.create_line(
                x1,
                y1,
                x2,
                y2,
                fill=BLUE,
                width=3,
                smooth=True
            )

        # رسم نقطه‌های نمودار و نام روزها
        for index, point in enumerate(points):

            x, y = point

            canvas.create_oval(
                x - 5,
                y - 5,
                x + 5,
                y + 5,
                fill=BLUE,
                outline="white",
                width=2
            )

            if index < len(self.weekly_sales):

                day_name = self.weekly_sales[index]["day"]

                canvas.create_text(
                    x,
                    bottom + 22,
                    text=day_name,
                    fill=TEXT_COLOR,
                    font=(FONT, 9)
                )


    # =====================================================
    # ۱۰. نمودار دایره‌ای دسته‌بندی
    # =====================================================

    def create_category_chart(self, parent):

        card = self.create_card(parent)

        card.grid(
            row=0,
            column=1,
            padx=(8, 0),
            pady=5,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text="توزیع فروش بر اساس دسته‌بندی",
            font=(FONT, 17, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=20,
            pady=(15, 5)
        )

        self.category_canvas = tk.Canvas(
            card,
            bg=CARD_COLOR,
            highlightthickness=0,
            height=235
        )

        self.category_canvas.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

        self.draw_category_chart()


    def draw_category_chart(self):

        canvas = self.category_canvas

        canvas.delete("all")

        colors = [
            BLUE,
            GREEN,
            ORANGE,
            PURPLE,
            TEAL
        ]

        total = sum(
            float(row[1] or 0)
            for row in self.category_sales
        )

        center_x = 150
        center_y = 120
        radius = 85

        if total <= 0:

            canvas.create_oval(
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
                fill="#E7EBF3",
                outline=""
            )

            canvas.create_text(
                center_x,
                center_y,
                text="بدون فروش",
                fill=SECONDARY_TEXT,
                font=(FONT, 12, "bold")
            )

            return

        start_angle = 90

        for index, row in enumerate(self.category_sales):

            category_name = str(row[0])
            value = float(row[1] or 0)

            extent = value / total * 360

            color = colors[index % len(colors)]

            canvas.create_arc(
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
                start=start_angle,
                extent=-extent,
                fill=color,
                outline=CARD_COLOR,
                width=2
            )

            # راهنمای دسته‌بندی
            legend_y = 55 + index * 32

            canvas.create_oval(
                300,
                legend_y - 6,
                313,
                legend_y + 7,
                fill=color,
                outline=""
            )

            percentage = value / total * 100

            canvas.create_text(
                320,
                legend_y,
                text=f"{category_name}  {percentage:.0f}٪",
                anchor="w",
                fill=TEXT_COLOR,
                font=(FONT, 10, "bold")
            )

            start_angle += extent

        # دایره سفید وسط نمودار
        canvas.create_oval(
            center_x - 48,
            center_y - 48,
            center_x + 48,
            center_y + 48,
            fill=CARD_COLOR,
            outline=""
        )

        canvas.create_text(
            center_x,
            center_y - 7,
            text=f"{total / 1000000:.1f}M",
            fill=TEXT_COLOR,
            font=(FONT, 15, "bold")
        )

        canvas.create_text(
            center_x,
            center_y + 17,
            text="تومان",
            fill=SECONDARY_TEXT,
            font=(FONT, 10)
        )


    # =====================================================
    # ۱۱. تبدیل و بررسی تاریخ‌های شمسی و دریافت هشدارها
    # =====================================================

    @staticmethod
    def normalize_persian_digits(value):
        """تبدیل ارقام فارسی و عربی به ارقام انگلیسی."""
        value = str(value or "").strip()
        translation = str.maketrans(
            "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
            "01234567890123456789"
        )
        return value.translate(translation)


    @classmethod
    def parse_jalali_date(cls, value):
        """تبدیل متن تاریخ شمسی مثل ۱۴۰۵/۱۲/۲۰ به تاریخ میلادی."""
        if not value:
            return None

        normalized = cls.normalize_persian_digits(value)
        normalized = normalized.replace("-", "/").replace(".", "/")
        parts = normalized.split("/")

        if len(parts) != 3:
            return None

        try:
            year, month, day = (int(part.strip()) for part in parts)
            jalali_date = jdatetime.date(year, month, day)
            return jalali_date.togregorian()
        except (TypeError, ValueError):
            return None


    @staticmethod
    def to_persian_digits(value):
        return str(value).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


    def get_smart_alerts(self):
        """دریافت هشدار محموله‌های منقضی/نزدیک انقضا و چک‌های سررسید."""
        from datetime import date

        connection = get_connection()
        alerts = []
        today = date.today()

        try:
            cursor = connection.cursor()

            # تاریخ انقضای هر محموله جداگانه بررسی می‌شود؛
            # چون ممکن است یک محصول چند سری خرید با تاریخ متفاوت داشته باشد.
            cursor.execute("""
                SELECT
                    pb.id,
                    p.name,
                    pb.expiry_date
                FROM purchase_batches AS pb
                INNER JOIN products AS p ON p.id = pb.product_id
                WHERE pb.expiry_date IS NOT NULL
                  AND TRIM(pb.expiry_date) <> ''
                ORDER BY pb.id DESC
            """)

            for batch_id, product_name, expiry_text in cursor.fetchall():
                expiry_date = self.parse_jalali_date(expiry_text)

                # تاریخ نامعتبر یا ناقص نباید باعث توقف داشبورد شود.
                if expiry_date is None:
                    continue

                days_left = (expiry_date - today).days

                if days_left < 0:
                    alerts.append({
                        "kind": "expired",
                        "title": f"{product_name} — محموله {batch_id}",
                        "detail": f"{self.to_persian_digits(abs(days_left))} روز از انقضا گذشته | {expiry_text}",
                        "color": RED,
                        "priority": 0
                    })
                elif days_left <= 10:
                    remaining = "امروز منقضی می‌شود" if days_left == 0 else f"{self.to_persian_digits(days_left)} روز تا انقضا"
                    alerts.append({
                        "kind": "expiry",
                        "title": f"{product_name} — محموله {batch_id}",
                        "detail": f"{remaining} | {expiry_text}",
                        "color": ORANGE if days_left <= 5 else BLUE,
                        "priority": 1 if days_left <= 5 else 2
                    })

            # فقط چک‌هایی که هنوز در وضعیت «در انتظار» هستند هشدار داده می‌شوند.
            cursor.execute("""
                SELECT
                    id,
                    check_number,
                    check_payee,
                    check_due_date
                FROM purchase_batches
                WHERE payment_method = 'چک'
                  AND check_due_date IS NOT NULL
                  AND TRIM(check_due_date) <> ''
                  AND COALESCE(check_status, 'در انتظار') = 'در انتظار'
                ORDER BY id DESC
            """)

            for batch_id, check_number, payee, due_text in cursor.fetchall():
                due_date = self.parse_jalali_date(due_text)

                if due_date is None:
                    continue

                days_left = (due_date - today).days
                check_label = f"چک {check_number or batch_id}"
                if payee:
                    check_label += f" — {payee}"

                if days_left < 0:
                    alerts.append({
                        "kind": "overdue_check",
                        "title": check_label,
                        "detail": f"{self.to_persian_digits(abs(days_left))} روز از سررسید گذشته | {due_text}",
                        "color": RED,
                        "priority": 0
                    })
                elif days_left <= 10:
                    if days_left == 0:
                        detail = f"امروز سررسید چک است | {due_text}"
                    else:
                        detail = f"{self.to_persian_digits(days_left)} روز تا سررسید | {due_text}"

                    alerts.append({
                        "kind": "check",
                        "title": check_label,
                        "detail": detail,
                        "color": ORANGE if days_left <= 5 else BLUE,
                        "priority": 1 if days_left <= 5 else 2
                    })

            alerts.sort(key=lambda item: item["priority"])
            return alerts

        except Exception as error:
            print("خطا در دریافت هشدارهای هوشمند:", error)
            return []

        finally:
            connection.close()


    # =====================================================
    # ۱۲. نمایش هشدارهای هوشمند
    # =====================================================

    def create_smart_alert_section(self):

        card = self.create_card(
            self,
            color="#FFF9F0",
            border="#F0DFC6"
        )

        card.pack(
            fill="x",
            padx=22,
            pady=(0, 8)
        )

        title_row = ctk.CTkFrame(card, fg_color="transparent")
        title_row.pack(fill="x", padx=18, pady=(10, 4))

        ctk.CTkLabel(
            title_row,
            text="🔔  هشدارهای هوشمند فروشگاه",
            font=(FONT, 15, "bold"),
            text_color="#8A4B13"
        ).pack(anchor="e")

        scroll = ctk.CTkScrollableFrame(
            card,
            fg_color="transparent",
            height=105
        )
        scroll.pack(fill="x", padx=9, pady=(0, 8))

        if not self.smart_alerts:
            ctk.CTkLabel(
                scroll,
                text="در حال حاضر محموله نزدیک انقضا یا چک نزدیک سررسید وجود ندارد.",
                font=(FONT, 12),
                text_color=GREEN
            ).pack(anchor="e", padx=10, pady=12)
            return

        for alert in self.smart_alerts:
            row = ctk.CTkFrame(
                scroll,
                fg_color=CARD_COLOR,
                corner_radius=10,
                border_width=1,
                border_color=BORDER_COLOR
            )
            row.pack(fill="x", padx=3, pady=3)

            ctk.CTkLabel(
                row,
                text=alert["title"],
                font=(FONT, 12, "bold"),
                text_color=TEXT_COLOR
            ).pack(anchor="e", padx=11, pady=(6, 1))

            ctk.CTkLabel(
                row,
                text=alert["detail"],
                font=(FONT, 11),
                text_color=alert["color"]
            ).pack(anchor="e", padx=11, pady=(1, 6))


    # =====================================================
    # ۱۱. بخش پایین داشبورد
    # =====================================================

    def create_bottom_sections(self):

        bottom = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        bottom.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(5, 20)
        )

        bottom.grid_columnconfigure(0, weight=1)
        bottom.grid_columnconfigure(1, weight=1)

        # هشدار موجودی در سمت چپ
        self.create_low_stock_section(bottom)

        # آخرین فعالیت‌ها در سمت راست
        self.create_recent_activity_section(bottom)


    # =====================================================
    # ۱۳. هشدار محصولات کم‌موجودی
    # =====================================================

    
    def create_low_stock_section(self, parent):

        # ساخت کارت هشدار موجودی
        card = self.create_card(
            parent,
            color="#FFF5E8",
            border="#F5D39F"
        )

        card.grid(
            row=0,
            column=0,
            padx=(0, 8),
            pady=5,
            sticky="nsew"
        )

        # عنوان بخش
        ctk.CTkLabel(
            card,
            text="🔔  هشدار موجودی محصولات",
            font=(FONT, 17, "bold"),
            text_color="#8A4B13"
        ).pack(
            anchor="e",
            padx=18,
            pady=(14, 10)
        )

        # قاب اسکرول محصولات کم‌موجودی
        scroll = ctk.CTkScrollableFrame(
            card,
            fg_color="transparent",
            height=150
        )

        scroll.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 10)
        )

        # اگر محصول کم‌موجودی وجود نداشت
        if not self.low_stock_products:

            ctk.CTkLabel(
                scroll,
                text="محصول کم‌موجودی وجود ندارد.",
                font=(FONT, 13),
                text_color=GREEN
            ).pack(
                anchor="e",
                padx=10,
                pady=15
            )

            return

        # نمایش محصولات کم‌موجودی
        for product in self.low_stock_products:

            (
                product_id,
                name,
                stock,
                min_stock,
                unit,
                items_per_box,
                items_per_carton
            ) = product

            # مقادیر پیش‌فرض برای جلوگیری از خطا
            stock = stock or 0
            min_stock = min_stock or 0
            items_per_box = items_per_box or 1
            items_per_carton = items_per_carton or 1

            # محصولات شمارشی
        if unit == "عدد":

            stock_parts = [f"{stock:g} عدد"]
            min_parts = [f"{min_stock:g} عدد"]

            # معادل موجودی به باکس
        if items_per_box > 1:
            stock_parts.append(
            f"{stock / items_per_box:g} باکس"
            )

            min_parts.append(
            f"{min_stock / items_per_box:g} باکس"
            )

            # معادل موجودی به کارتن
        if items_per_carton > 1:
            stock_parts.append(
            f"{stock / items_per_carton:g} کارتن"
            )

            min_parts.append(
            f"{min_stock / items_per_carton:g} کارتن"
            )

            stock_text = " | ".join(stock_parts)
            min_text = " | ".join(min_parts)

        # محصولات وزنی
        elif unit == "کیلو":

            stock_text = f"{stock:g} کیلو"
            min_text = f"{min_stock:g} کیلو"

        # سایر واحدها
        else:

            stock_text = f"{stock:g} {unit}"
            min_text = f"{min_stock:g} {unit}"

        # ساخت ردیف محصول در داشبورد
            self.create_low_stock_row(
                scroll,
                name,
                stock_text,
                min_text
            )



    def create_low_stock_row(
        self,
        parent,
        name,
        stock_text,
        min_text
    ):

        row = ctk.CTkFrame(
            parent,
            fg_color="#FFFCF7",
            corner_radius=12,
            border_width=1,
            border_color="#F2E1C9"
        )

        row.pack(
            fill="x",
            padx=4,
            pady=4
        )

        ctk.CTkLabel(
            row,
            text=f"⚠️  {name}",
            font=(FONT, 13, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=12,
            pady=(8, 2)
        )

        ctk.CTkLabel(
            row,
            text=(
                f"موجودی: {stock_text}  |  "
                f"حداقل: {min_text}"
            ),
            font=(FONT, 11),
            text_color=RED
        ).pack(
            anchor="e",
            padx=12,
            pady=(2, 8)
        )


    # =====================================================
    # ۱۴. دریافت آخرین فعالیت‌های فروشگاه
    # =====================================================

    def get_recent_activities(self):

        connection = get_connection()

        activities = []

        try:

            cursor = connection.cursor()

            # دریافت آخرین فروش‌ها
            cursor.execute("""
                SELECT
                    s.sale_date,
                    p.name,
                    s.total
                FROM sales AS s
                LEFT JOIN products AS p
                    ON p.id = s.product_id
                ORDER BY s.id DESC
                LIMIT 5
            """)

            for row in cursor.fetchall():

                activities.append({
                    "date": row[0] or "",
                    "title": f"فروش جدید - {row[1] or 'محصول'}",
                    "amount": row[2] or 0,
                    "kind": "sale"
                })

            # دریافت آخرین خریدها
            cursor.execute("""
                SELECT
                    purchase_date,
                    product_id,
                    total_cost
                FROM purchase_batches
                ORDER BY id DESC
                LIMIT 5
            """)

            for row in cursor.fetchall():

                product_cursor = connection.cursor()

                product_cursor.execute(
                    "SELECT name FROM products WHERE id = ?",
                    (row[1],)
                )

                product = product_cursor.fetchone()

                product_name = (
                    product[0] if product else "محصول"
                )

                activities.append({
                    "date": row[0] or "",
                    "title": f"خرید جدید - {product_name}",
                    "amount": row[2] or 0,
                    "kind": "purchase"
                })

            # دریافت آخرین هزینه‌ها
            cursor.execute("""
                SELECT
                    expense_date,
                    title,
                    amount
                FROM expenses
                ORDER BY id DESC
                LIMIT 5
            """)

            for row in cursor.fetchall():

                activities.append({
                    "date": row[0] or "",
                    "title": f"پرداخت هزینه - {row[1] or 'هزینه'}",
                    "amount": row[2] or 0,
                    "kind": "expense"
                })

            # مرتب‌سازی بر اساس تاریخ
            activities.sort(
                key=lambda item: item["date"],
                reverse=True
            )

            return activities[:8]

        except Exception as error:

            print("خطا در دریافت فعالیت‌ها:", error)
            return []

        finally:
            connection.close()


    # =====================================================
    # ۱۵. نمایش آخرین فعالیت‌ها
    # =====================================================

    def create_recent_activity_section(self, parent):

        card = self.create_card(
            parent,
            color="#EDF8F1",
            border="#B8DEC5"
        )

        card.grid(
            row=0,
            column=1,
            padx=(8, 0),
            pady=5,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text="🕒  آخرین فعالیت‌ها",
            font=(FONT, 17, "bold"),
            text_color=GREEN
        ).pack(
            anchor="e",
            padx=18,
            pady=(14, 10)
        )

        scroll = ctk.CTkScrollableFrame(
            card,
            fg_color="transparent",
            height=150
        )

        scroll.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 10)
        )

        activities = self.get_recent_activities()

        if not activities:

            ctk.CTkLabel(
                scroll,
                text="هنوز فعالیتی ثبت نشده است.",
                font=(FONT, 13),
                text_color=SECONDARY_TEXT
            ).pack(
                anchor="e",
                padx=10,
                pady=15
            )

            return

        for activity in activities:

            self.create_activity_row(
                scroll,
                activity
            )


    def create_activity_row(self, parent, activity):

        kind = activity["kind"]

        if kind == "sale":
            icon = "🛒"
            color = BLUE

        elif kind == "purchase":
            icon = "📦"
            color = PURPLE

        else:
            icon = "🧾"
            color = ORANGE

        row = ctk.CTkFrame(
            parent,
            fg_color="#FFFFFF",
            corner_radius=10
        )

        row.pack(
            fill="x",
            padx=4,
            pady=3
        )

        ctk.CTkLabel(
            row,
            text=f"{icon}  {activity['title']}",
            font=(FONT, 12, "bold"),
            text_color=TEXT_COLOR
        ).pack(
            anchor="e",
            padx=12,
            pady=(7, 2)
        )

        ctk.CTkLabel(
            row,
            text=self.money(activity["amount"]),
            font=(FONT, 11, "bold"),
            text_color=color
        ).pack(
            anchor="e",
            padx=12,
            pady=(1, 7)
        )