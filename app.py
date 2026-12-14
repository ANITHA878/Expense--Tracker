
from flask import Flask, request, redirect, render_template_string
import sqlite3

app = Flask(__name__)

# Database connection
def get_db():
    conn = sqlite3.connect("expenses.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


# HTML + CSS Dashboard
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Smart Expense Tracker</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: Arial, sans-serif;
        }

        body {
            background: #0f172a;
            color: white;
            padding: 30px;
        }

        .container {
            max-width: 1100px;
            margin: auto;
        }

        h1 {
            color: #a78bfa;
            margin-bottom: 10px;
        }

        .subtitle {
            color: #94a3b8;
            margin-bottom: 30px;
        }

        .cards {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }

        .card, .panel {
            background: #1e293b;
            padding: 25px;
            border-radius: 15px;
            border: 1px solid #334155;
        }

        .card p {
            color: #94a3b8;
            margin-bottom: 15px;
        }

        .balance { color: #a78bfa; }
        .income { color: #4ade80; }
        .expense { color: #fb7185; }

        .content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }

        .panel h2 {
            margin-bottom: 20px;
        }

        input, select {
            width: 100%;
            padding: 13px;
            margin-bottom: 15px;
            background: #0f172a;
            border: 1px solid #475569;
            border-radius: 8px;
            color: white;
        }

        button {
            padding: 12px 18px;
            background: #8b5cf6;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
        }

        button:hover {
            background: #7c3aed;
        }

        .transaction {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            padding: 15px 0;
            border-bottom: 1px solid #334155;
        }

        .delete-btn {
            background: #be123c;
            padding: 8px 12px;
        }

        .empty {
            color: #94a3b8;
        }

        @media(max-width: 700px) {
            body { padding: 15px; }
            .cards, .content {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>Smart Expense Tracker</h1>
    <p class="subtitle">Manage your money smartly.</p>

    <div class="cards">

        <div class="card">
            <p>Total Balance</p>
            <h2 class="balance">₹{{ "%.2f"|format(balance) }}</h2>
        </div>

        <div class="card">
            <p>Total Income</p>
            <h2 class="income">₹{{ "%.2f"|format(income) }}</h2>
        </div>

        <div class="card">
            <p>Total Expenses</p>
            <h2 class="expense">₹{{ "%.2f"|format(expense) }}</h2>
        </div>

    </div>

    <div class="content">

        <div class="panel">

            <h2>Add Transaction</h2>

            <form action="/add" method="POST">

                <input type="text"
                       name="title"
                       placeholder="Transaction title"
                       maxlength="100"
                       required>

                <input type="number"
                       name="amount"
                       placeholder="Enter amount"
                       min="0.01"
                       max="100000000"
                       step="0.01"
                       required>

                <select name="type" required>
                    <option value="">Select Type</option>
                    <option value="income">Income</option>
                    <option value="expense">Expense</option>
                </select>

                <button type="submit">Add Transaction</button>

            </form>

        </div>

        <div class="panel">

            <h2>Recent Transactions</h2>

            {% if transactions %}

                {% for item in transactions %}

                    <div class="transaction">

                        <div>
                            <strong>{{ item.title }}</strong>
                            <p style="color:#94a3b8; margin-top:5px;">
                                {{ item.date }}
                            </p>
                        </div>

                        <div>
                            <strong class="{{ item.type }}">
                                {% if item.type == 'income' %}+{% else %}-{% endif %}
                                ₹{{ "%.2f"|format(item.amount) }}
                            </strong>
                        </div>

                        <form action="/delete/{{ item.id }}" method="POST"
                              onsubmit="return confirm('Delete this transaction?')">
                            <button class="delete-btn">Delete</button>
                        </form>

                    </div>

                {% endfor %}

            {% else %}

                <p class="empty">No transactions yet.</p>

            {% endif %}

        </div>

    </div>

</div>

</body>
</html>
"""


# Dashboard route
@app.route("/")
def home():

    conn = get_db()

    transactions = conn.execute(
        "SELECT * FROM transactions ORDER BY id DESC"
    ).fetchall()

    income = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type='income'"
    ).fetchone()[0]

    expense = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type='expense'"
    ).fetchone()[0]

    conn.close()

    balance = income - expense

    return render_template_string(
        HTML,
        transactions=transactions,
        income=income,
        expense=expense,
        balance=balance
    )


# Add transaction
@app.route("/add", methods=["POST"])
def add_transaction():

    title = request.form.get("title", "").strip()
    amount = request.form.get("amount", "")
    transaction_type = request.form.get("type", "")

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        return "Invalid amount", 400

    if not title or len(title) > 100 or amount <= 0 or amount > 100000000:
        return "Invalid transaction details", 400

    if transaction_type not in ["income", "expense"]:
        return "Invalid transaction type", 400

    conn = get_db()

    conn.execute(
        "INSERT INTO transactions (title, amount, type) VALUES (?, ?, ?)",
        (title, amount, transaction_type)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# Delete transaction
@app.route("/delete/<int:id>", methods=["POST"])
def delete_transaction(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM transactions WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# Start application
if __name__ == "__main__":

    create_table()

    app.run(debug=True)
