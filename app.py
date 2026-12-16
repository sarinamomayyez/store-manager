
from flask import Flask, render_template, request, redirect, url_for
from web_database import initialize_database, get_connection
import json
from datetime import datetime
import math

app = Flask(__name__)

# آماده‌سازی دیتابیس نسخه وب
initialize_database()


# =====================================================
# توابع کمکی
# =====================================================

def is_whole_number(value):
    return math.isclose(value, round(value), abs_tol=1e-9)


def validate_quantity(quantity, unit):
    if quantity <= 0:
        return False

    if unit != "کیلو" and not is_whole_number(quantity):
        return False

    return True


def convert_to_base_quantity(quantity, unit, product):

    if unit == "کارتن":
        return quantity * (product["items_per_carton"] or 1)

    elif unit == "باکس":
        return quantity * (product["items_per_box"] or 1)

    return quantity


# =====================================================
# داشبورد
# =====================================================

@app.route("/")
def dashboard():

    connection = get_connection()

    try:
        stats = {}

        stats["sales"] = connection.execute("""
            SELECT COALESCE(SUM(total), 0)
            FROM sales
        """).fetchone()[0]

        stats["expenses"] = connection.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
        """).fetchone()[0]

        stats["products"] = connection.execute("""
            SELECT COUNT(*)
            FROM products
        """).fetchone()[0]

        stats["inventory_value"] = connection.execute("""
            SELECT COALESCE(SUM(stock * purchase_price), 0)
            FROM products
        """).fetchone()[0]

        return render_template("dashboard.html", stats=stats)

    finally:
        connection.close()


# =====================================================
# محصولات
# =====================================================

@app.route("/products", methods=["GET", "POST"])
def products():

    connection = get_connection()

    try:

        if request.method == "POST":

            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            barcode = request.form.get("barcode", "").strip()
            unit = request.form.get("unit", "عدد")

            try:
                purchase_price = float(request.form.get("purchase_price") or 0)
                price = float(request.form.get("price") or 0)
                entered_stock = float(request.form.get("stock") or 0)
                min_stock = float(request.form.get("min_stock") or 0)

                items_per_carton = int(request.form.get("items_per_carton") or 1)
                items_per_box = int(request.form.get("items_per_box") or 1)

                if not name:
                    return "نام محصول الزامی است.", 400

                if unit not in ("عدد", "کارتن", "باکس", "کیلو"):
                    return "واحد محصول معتبر نیست.", 400

                if min(purchase_price, price, entered_stock, min_stock) < 0:
                    return "مقادیر منفی مجاز نیستند.", 400

                if items_per_carton < 1 or items_per_box < 1:
                    return "تعداد داخل بسته باید حداقل ۱ باشد.", 400

                if unit != "کیلو":
                    if not is_whole_number(entered_stock):
                        return "موجودی باید عدد صحیح باشد.", 400

                    if not is_whole_number(min_stock):
                        return "حداقل موجودی باید عدد صحیح باشد.", 400

                if unit == "کارتن":
                    base_stock = entered_stock * items_per_carton
                    base_min_stock = min_stock * items_per_carton
                    items_per_package = items_per_carton

                elif unit == "باکس":
                    base_stock = entered_stock * items_per_box
                    base_min_stock = min_stock * items_per_box
                    items_per_package = items_per_box

                else:
                    base_stock = entered_stock
                    base_min_stock = min_stock
                    items_per_package = 1

                if unit != "کیلو":
                    base_stock = int(round(base_stock))
                    base_min_stock = int(round(base_min_stock))

                connection.execute("""
                    INSERT INTO products (
                        name, category, barcode,
                        purchase_price, price, stock,
                        min_stock, unit, items_per_package,
                        items_per_box, items_per_carton
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    name, category, barcode,
                    purchase_price, price, base_stock,
                    base_min_stock, unit, items_per_package,
                    items_per_box, items_per_carton
                ))

                connection.commit()

            except ValueError:
                connection.rollback()
                return "لطفاً مقادیر عددی معتبر وارد کن.", 400

            return redirect(url_for("products"))

        search = request.args.get("search", "").strip()

        query = """
            SELECT
                *,
                stock AS display_stock,

                CASE
                    WHEN unit = 'کارتن'
                    THEN CAST(stock / MAX(items_per_carton, 1) AS INTEGER)

                    WHEN unit = 'باکس'
                    THEN CAST(stock / MAX(items_per_box, 1) AS INTEGER)

                    ELSE NULL
                END AS complete_packages,

                CASE
                    WHEN unit = 'کارتن' THEN 'کارتن'
                    WHEN unit = 'باکس' THEN 'باکس'
                    ELSE NULL
                END AS package_unit

            FROM products
        """

        if search:
            product_list = connection.execute(
                query + """
                    WHERE name LIKE ? OR barcode LIKE ?
                    ORDER BY id DESC
                """,
                (f"%{search}%", f"%{search}%")
            ).fetchall()

        else:
            product_list = connection.execute(
                query + " ORDER BY id DESC"
            ).fetchall()

        return render_template(
            "products.html",
            products=product_list,
            search=search
        )

    finally:
        connection.close()


# =====================================================
# خریدها
# =====================================================

@app.route("/purchases", methods=["GET", "POST"])
def purchases():

    connection = get_connection()

    try:

        if request.method == "POST":

            try:
                product_id = int(request.form.get("product_id") or 0)
                quantity = float(request.form.get("quantity") or 0)
                unit = request.form.get("unit", "عدد")

                purchase_unit_price = float(
                    request.form.get("purchase_unit_price") or 0
                )

                expiry_date = request.form.get("expiry_date", "").strip()
                payment_method = request.form.get("payment_method", "کارت")

                check_number = request.form.get("check_number", "").strip()
                check_payee = request.form.get("check_payee", "").strip()
                check_description = request.form.get("check_description", "").strip()
                check_issue_date = request.form.get("check_issue_date", "").strip()
                check_due_date = request.form.get("check_due_date", "").strip()

                if product_id <= 0:
                    return "لطفاً محصول را انتخاب کن.", 400

                if payment_method not in ("کارت", "چک"):
                    return "روش پرداخت معتبر نیست.", 400

                if purchase_unit_price < 0:
                    return "قیمت خرید نمی‌تواند منفی باشد.", 400

                product = connection.execute("""
                    SELECT *
                    FROM products
                    WHERE id = ?
                """, (product_id,)).fetchone()

                if product is None:
                    return "محصول پیدا نشد.", 404

                if unit != product["unit"]:
                    return "واحد خرید با واحد محصول یکسان نیست.", 400

                if not validate_quantity(quantity, unit):
                    return "تعداد خرید معتبر نیست.", 400

                base_quantity = convert_to_base_quantity(
                    quantity, unit, product
                )

                if unit != "کیلو":
                    base_quantity = int(round(base_quantity))

                if payment_method == "چک":

                    if not check_number or not check_payee or not check_due_date:
                        return "اطلاعات شماره، دریافت‌کننده و سررسید چک الزامی است.", 400

                else:
                    check_number = None
                    check_payee = None
                    check_description = None
                    check_issue_date = None
                    check_due_date = None

                total_cost = base_quantity * purchase_unit_price

                connection.execute("BEGIN IMMEDIATE")

                connection.execute("""
                    UPDATE products
                    SET stock = stock + ?, purchase_price = ?
                    WHERE id = ?
                """, (
                    base_quantity,
                    purchase_unit_price,
                    product_id
                ))

                connection.execute("""
                    INSERT INTO purchase_batches (
                        product_id, quantity, base_quantity,
                        unit, purchase_unit_price, total_cost,
                        expiry_date, payment_method,
                        check_number, check_payee,
                        check_description, check_issue_date,
                        check_due_date, check_status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    product_id, quantity, base_quantity,
                    unit, purchase_unit_price, total_cost,
                    expiry_date or None, payment_method,
                    check_number, check_payee,
                    check_description, check_issue_date,
                    check_due_date,
                    "در انتظار" if payment_method == "چک" else "پرداخت شده"
                ))

                connection.commit()
                return redirect(url_for("purchases"))

            except ValueError:
                connection.rollback()
                return "مقادیر واردشده معتبر نیستند.", 400

            except Exception:
                connection.rollback()
                raise

        product_list = connection.execute("""
            SELECT *
            FROM products
            ORDER BY name
        """).fetchall()

        purchase_list = connection.execute("""
            SELECT
                purchase_batches.*,
                products.name AS product_name
            FROM purchase_batches
            JOIN products ON products.id = purchase_batches.product_id
            ORDER BY purchase_batches.id DESC
        """).fetchall()

        return render_template(
            "purchases.html",
            products=product_list,
            purchases=purchase_list
        )

    finally:
        connection.close()


# =====================================================
# فروش و فاکتور
# =====================================================

@app.route("/sales", methods=["GET", "POST"])
def sales():

    connection = get_connection()

    try:

        if request.method == "POST":

            try:
                items = json.loads(request.form.get("items", "[]"))
                payment_method = request.form.get("payment_method", "کارت")

                if payment_method not in ("کارت", "چک"):
                    return "روش پرداخت معتبر نیست.", 400

                if not isinstance(items, list) or not items:
                    return "فاکتور خالی است.", 400

                cart = {}

                for item in items:

                    if not isinstance(item, dict):
                        return "اطلاعات فاکتور معتبر نیست.", 400

                    product_id = int(item.get("product_id", 0))
                    quantity = float(item.get("quantity", 0))

                    if product_id <= 0 or quantity <= 0:
                        return "اطلاعات محصول یا تعداد معتبر نیست.", 400

                    cart[product_id] = cart.get(product_id, 0) + quantity

                connection.execute("BEGIN IMMEDIATE")

                invoice_number = datetime.now().strftime("%Y%m%d%H%M%S%f")

                invoice_items = []
                invoice_total = 0

                for product_id, quantity in cart.items():

                    product = connection.execute("""
                        SELECT *
                        FROM products
                        WHERE id = ?
                    """, (product_id,)).fetchone()

                    if product is None:
                        raise ValueError("محصول پیدا نشد.")

                    if not validate_quantity(quantity, product["unit"]):
                        raise ValueError("تعداد فروش محصول معتبر نیست.")

                    if product["stock"] < quantity:
                        raise ValueError(
                            f"موجودی محصول {product['name']} کافی نیست."
                        )

                    unit_price = float(product["price"] or 0)
                    purchase_price = float(product["purchase_price"] or 0)

                    line_total = quantity * unit_price
                    invoice_total += line_total

                    invoice_items.append({
                        "product": product,
                        "quantity": quantity,
                        "unit_price": unit_price,
                        "purchase_price": purchase_price,
                        "line_total": line_total
                    })

                cursor = connection.execute("""
                    INSERT INTO invoices (
                        invoice_number, total, payment_method
                    )
                    VALUES (?, ?, ?)
                """, (
                    invoice_number, invoice_total, payment_method
                ))

                invoice_id = cursor.lastrowid

                for item in invoice_items:

                    product = item["product"]
                    quantity = item["quantity"]

                    sale_unit = (
                        "کیلو" if product["unit"] == "کیلو"
                        else "عدد"
                    )

                    connection.execute("""
                        INSERT INTO invoice_items (
                            invoice_id, product_id, product_name,
                            barcode, unit, quantity, unit_price,
                            purchase_unit_price, line_total
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        invoice_id,
                        product["id"],
                        product["name"],
                        product["barcode"],
                        sale_unit,
                        quantity,
                        item["unit_price"],
                        item["purchase_price"],
                        item["line_total"]
                    ))

                    connection.execute("""
                        INSERT INTO sales (
                            product_id, quantity, unit_price,
                            total, purchase_unit_price,
                            payment_method, invoice_id
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        product["id"],
                        quantity,
                        item["unit_price"],
                        item["line_total"],
                        item["purchase_price"],
                        payment_method,
                        invoice_id
                    ))

                    connection.execute("""
                        UPDATE products
                        SET stock = stock - ?
                        WHERE id = ?
                    """, (quantity, product["id"]))

                connection.commit()
                return redirect(url_for("sales"))

            except (ValueError, TypeError, json.JSONDecodeError) as error:
                connection.rollback()
                return str(error), 400

            except Exception:
                connection.rollback()
                raise

        product_list = connection.execute("""
            SELECT
                id, name, barcode, price,
                purchase_price, stock,
                CASE
                    WHEN unit = 'کیلو' THEN 'کیلو'
                    ELSE 'عدد'
                END AS unit
            FROM products
            ORDER BY name
        """).fetchall()

        invoice_list = connection.execute("""
            SELECT *
            FROM invoices
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()

        return render_template(
            "sales.html",
            products=product_list,
            invoices=invoice_list
        )

    finally:
        connection.close()


# =====================================================
# حذف خرید
# =====================================================

@app.route("/purchases/delete/<int:purchase_id>", methods=["POST"])
def delete_purchase(purchase_id):

    connection = get_connection()

    try:
        purchase = connection.execute("""
            SELECT
                purchase_batches.*,
                products.stock AS current_stock,
                products.id AS product_id
            FROM purchase_batches
            JOIN products ON products.id = purchase_batches.product_id
            WHERE purchase_batches.id = ?
        """, (purchase_id,)).fetchone()

        if purchase is None:
            return "خرید پیدا نشد.", 404

        product_id = purchase["product_id"]
        base_quantity = purchase["base_quantity"]

        has_sales = connection.execute("""
            SELECT COUNT(*)
            FROM sales
            WHERE product_id = ?
        """, (product_id,)).fetchone()[0]

        if has_sales > 0:
            return "این محصول سابقه فروش دارد و حذف این خرید فعلاً مجاز نیست.", 400

        if purchase["current_stock"] < base_quantity:
            return "موجودی برای حذف این خرید کافی نیست.", 400

        connection.execute("BEGIN")

        connection.execute("""
            UPDATE products
            SET stock = stock - ?
            WHERE id = ?
        """, (base_quantity, product_id))

        connection.execute("""
            DELETE FROM purchase_batches
            WHERE id = ?
        """, (purchase_id,))

        latest_purchase = connection.execute("""
            SELECT purchase_unit_price
            FROM purchase_batches
            WHERE product_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (product_id,)).fetchone()

        if latest_purchase is not None:
            connection.execute("""
                UPDATE products
                SET purchase_price = ?
                WHERE id = ?
            """, (
                latest_purchase["purchase_unit_price"],
                product_id
            ))

        connection.commit()
        return redirect(url_for("purchases"))

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# =====================================================
# هزینه‌ها
# =====================================================

@app.route("/expenses", methods=["GET", "POST"])
def expenses():

    connection = get_connection()

    try:

        if request.method == "POST":

            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()

            try:
                amount = float(request.form.get("amount") or 0)

                if not title:
                    return "عنوان هزینه الزامی است.", 400

                if amount <= 0:
                    return "مبلغ هزینه باید بیشتر از صفر باشد.", 400

                connection.execute("""
                    INSERT INTO expenses (
                        title, amount, description
                    )
                    VALUES (?, ?, ?)
                """, (
                    title,
                    amount,
                    description
                ))

                connection.commit()
                return redirect(url_for("expenses"))

            except ValueError:
                connection.rollback()
                return "مبلغ واردشده معتبر نیست.", 400

        expense_list = connection.execute("""
            SELECT *
            FROM expenses
            ORDER BY id DESC
        """).fetchall()

        total_expenses = connection.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
        """).fetchone()[0]

        return render_template(
            "expenses.html",
            expenses=expense_list,
            total_expenses=total_expenses
        )

    finally:
        connection.close()


# =====================================================
# حذف هزینه
# =====================================================

@app.route("/expenses/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):

    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM expenses
            WHERE id = ?
        """, (expense_id,))

        connection.commit()
        return redirect(url_for("expenses"))

    finally:
        connection.close()


# =====================================================
# مشتریان
# =====================================================

@app.route("/customers", methods=["GET", "POST"])
def customers():

    connection = get_connection()

    try:

        if request.method == "POST":

            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()

            if not name:
                return "نام مشتری الزامی است.", 400

            connection.execute("""
                INSERT INTO customers (name, phone)
                VALUES (?, ?)
            """, (name, phone))

            connection.commit()
            return redirect(url_for("customers"))

        customer_list = connection.execute("""
            SELECT *
            FROM customers
            ORDER BY id DESC
        """).fetchall()

        return render_template(
            "customers.html",
            customers=customer_list
        )

    finally:
        connection.close()


# =====================================================
# حذف مشتری
# =====================================================

@app.route("/customers/delete/<int:customer_id>", methods=["POST"])
def delete_customer(customer_id):

    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM customers
            WHERE id = ?
        """, (customer_id,))

        connection.commit()
        return redirect(url_for("customers"))

    finally:
        connection.close()


# =====================================================
# گزارش‌ها
# =====================================================

@app.route("/reports")
def reports():

    connection = get_connection()

    try:

        stats = {}

        # مجموع فروش
        stats["sales"] = connection.execute("""
            SELECT COALESCE(SUM(total), 0)
            FROM sales
        """).fetchone()[0]

        # مجموع هزینه‌ها
        stats["expenses"] = connection.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
        """).fetchone()[0]

        # سود ناخالص از اختلاف قیمت فروش و خرید
        stats["gross_profit"] = connection.execute("""
            SELECT COALESCE(
                SUM((unit_price - purchase_unit_price) * quantity),
                0
            )
            FROM sales
        """).fetchone()[0]

        # سود پس از کسر هزینه‌ها
        stats["net_profit"] = (
            stats["gross_profit"] - stats["expenses"]
        )

        # پرفروش‌ترین محصولات
        top_products = connection.execute("""
            SELECT
                products.name AS product_name,
                COALESCE(SUM(sales.quantity), 0) AS total_quantity,
                COALESCE(SUM(sales.total), 0) AS total_sales
            FROM sales
            JOIN products ON products.id = sales.product_id
            GROUP BY products.id, products.name
            ORDER BY total_quantity DESC
            LIMIT 10
        """).fetchall()

        # آخرین فاکتورها
        invoice_list = connection.execute("""
            SELECT *
            FROM invoices
            ORDER BY id DESC
            LIMIT 20
        """).fetchall()

        return render_template(
            "reports.html",
            stats=stats,
            top_products=top_products,
            invoices=invoice_list
        )

    finally:
        connection.close()


# =====================================================
# اجرای برنامه
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)
