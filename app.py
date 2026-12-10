from flask import Flask, render_template, request, redirect, url_for
import logging
import sqlite3
import os

app = Flask(__name__)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB = "expenses.db"

def init_db():
    try:
        conn = sqlite3.connect(DB)
        conn.execute('''CREATE TABLE IF NOT EXISTS expenses
                        (id INTEGER PRIMARY KEY AUTOINCREMENT,
                         title TEXT NOT NULL,
                         amount REAL NOT NULL,
                         category TEXT NOT NULL)''')
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"DB Error: {e}")

init_db()

@app.route('/')
def home():
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row
        expenses = conn.execute('SELECT * FROM expenses ORDER BY id DESC').fetchall()
        total = conn.execute('SELECT SUM(amount) FROM expenses').fetchone()[0] or 0
        conn.close()
        return render_template('index.html', expenses=expenses, total=total)
    except Exception as e:
        logger.error(f"Home Error: {e}")
        return "Something went wrong, please try again."

@app.route('/add', methods=['POST'])
def add():
    try:
        title = request.form.get('title')
        amount = float(request.form.get('amount'))
        category = request.form.get('category')
        if not title or amount <= 0:
            return redirect(url_for('home'))
        conn = sqlite3.connect(DB)
        conn.execute('INSERT INTO expenses (title, amount, category) VALUES (?, ?, ?)', (title, amount, category))
        conn.commit()
        conn.close()
        logger.info(f"Added: {title} - {amount}")
        return redirect(url_for('home'))
    except Exception as e:
        logger.error(f"Add Error: {e}")
        return redirect(url_for('home'))

@app.route('/delete/<int:id>')
def delete(id):
    try:
        conn = sqlite3.connect(DB)
        conn.execute('DELETE FROM expenses WHERE id=?', (id,))
        conn.commit()
        conn.close()
        return redirect(url_for('home'))
    except Exception as e:
        logger.error(f"Delete Error: {e}")
        return redirect(url_for('home'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
