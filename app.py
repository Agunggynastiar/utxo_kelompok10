from flask import Flask
from flask import render_template
from flask import request
from flask import redirect


from database import setup_database

from blockchain import create_utxo
from blockchain import get_balance
from blockchain import get_utxos
from blockchain import get_blocks
from blockchain import send
from blockchain import connect


app = Flask(__name__)


# =========================
# SETUP DATABASE
# =========================
setup_database()


# =========================
# DATA AWAL
# =========================
if len(get_utxos()) == 0:

   from blockchain import connect

conn = connect()
cursor = conn.cursor()

create_utxo("Agung", 50, cursor)
create_utxo("Agung", 20, cursor)
create_utxo("Budi", 30, cursor)

conn.commit()
conn.close()


# =========================
# HOME
# =========================
@app.route("/")
def index():

    agung = get_balance("Agung")
    budi = get_balance("Budi")

    return render_template(
        "index.html",
        agung=agung,
        budi=budi
    )


# =========================
# SEND
# =========================
@app.route("/send", methods=["GET", "POST"])
def send_page():

    if request.method == "POST":

        sender = request.form["sender"]
        receiver = request.form["receiver"]
        amount = int(request.form["amount"])

        send(sender, receiver, amount)

        return redirect("/")

    return render_template("send.html")


# =========================
# BLOCKCHAIN
# =========================
@app.route("/blockchain")
def blockchain_page():

    blocks = get_blocks()

    return render_template(
        "blockchain.html",
        blocks=blocks
    )


# =========================
# UTXO
# =========================
@app.route("/utxo")
def utxo_page():

    utxos = get_utxos()

    return render_template(
        "utxo.html",
        utxos=utxos
    )


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(debug=True)