"""Ukázkový informační systém „Školní knihovna“ – Flask + SQLite.

Spuštění:
    python init_db.py     (jen poprvé nebo po změně schema.sql / data.sql)
    python app.py         → otevřít http://127.0.0.1:5000
"""
import sqlite3
from pathlib import Path

from flask import Flask, abort, render_template

app = Flask(__name__)
DATABAZE = Path(__file__).parent / "databaze.db"


def get_db():
    """Otevře spojení s databází."""
    db = sqlite3.connect(DATABAZE)
    db.row_factory = sqlite3.Row            # sloupce jménem: radek["nazev"]
    db.execute("PRAGMA foreign_keys = ON")  # bez toho SQLite cizí klíče nehlídá
    return db


@app.route("/")
def index():
    db = get_db()
    obecne = db.execute(
        "SELECT ukoly.id, count(ukoly.id) as počet, predmety.nazev as předmět FROM ukoly join predmety on ukoly.id_predmetu = predmety.id group by predmety.nazev"
    ).fetchall()
    db.close()
    return render_template("index.html", ukoly=obecne)


@app.route("/ukoly")
def ukoly():
    db = get_db()
    ukoly = db.execute(
        "SELECT * FROM ukoly JOIN predmety ON ukoly.id_predmetu = predmety.id ORDER BY ukoly.id DESC"
    ).fetchall()
    db.close()
    return render_template("index.html", ukoly=ukoly)



@app.route("/ukol/<int:ukol_id>")
def ukol(ukol_id):
    db = get_db()
    ukol = db.execute(
        "SELECT * FROM ukoly WHERE id = ?", (ukol_id,)
    ).fetchone()

    if ukol is None:
        db.close()
        abort(404)

    db.close()
    return render_template("index.html", ukol=ukol)




@app.route("/zebricek")
def zebricek():
    db = get_db()
    zebricek = db.execute(
       "select count(ukoly.id) as počet, predmety.ucitel from ukoly join predmety on ukoly.id_predmetu = predmety.id group by predmety.ucitel order by počet desc"
    ).fetchall()
    db.close()
    return render_template("index.html", zebricek=zebricek)


if __name__ == "__main__":
    app.run(debug=True)
