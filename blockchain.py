import hashlib
import uuid
import sqlite3


DB_NAME = "blockchain.db"


def connect():
    return sqlite3.connect(DB_NAME)


# =========================
# HASH BLOCK
# =========================
def generate_hash(data):
    return hashlib.sha256(data.encode()).hexdigest()


# =========================
# CREATE UTXO
# =========================
def create_utxo(owner, amount, cursor):

    utxo_id = str(uuid.uuid4())[:8]

    cursor.execute(
        """
        INSERT INTO utxos
        VALUES (?, ?, ?, ?)
        """,
        (utxo_id, owner, amount, 0)
    )


# =========================
# GET BALANCE
# =========================
def get_balance(owner):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT amount FROM utxos
        WHERE owner=? AND spent=0
        """,
        (owner,)
    )

    rows = cursor.fetchall()

    conn.close()

    total = 0

    for row in rows:
        total += row[0]

    return total


# =========================
# GET ALL UTXO
# =========================
def get_utxos():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM utxos")

    data = cursor.fetchall()

    conn.close()

    return data


# =========================
# GET BLOCKS
# =========================
def get_blocks():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM blocks")

    blocks = cursor.fetchall()

    conn.close()

    return blocks


# =========================
# SEND TRANSACTION
# =========================
def send(sender, receiver, amount):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM utxos
        WHERE owner=? AND spent=0
        """,
        (sender,)
    )

    utxos = cursor.fetchall()

    collected = 0
    used_ids = []

    for utxo in utxos:

        used_ids.append(utxo[0])
        collected += utxo[2]

        if collected >= amount:
            break

    if collected < amount:
        conn.close()
        return False

    # SPENT OLD UTXO
    for utxo_id in used_ids:

        cursor.execute(
            """
            UPDATE utxos
            SET spent=1
            WHERE id=?
            """,
            (utxo_id,)
        )

    # CREATE NEW UTXO
    create_utxo(receiver, amount, cursor)

    # CHANGE
    change = collected - amount

    if change > 0:
        create_utxo(sender, change, cursor)

    # TRANSACTION DATA
    tx_data = f"{sender} -> {receiver} : {amount}"

    # GET PREVIOUS HASH
    cursor.execute(
        """
        SELECT hash FROM blocks
        ORDER BY id DESC
        LIMIT 1
        """
    )

    last = cursor.fetchone()

    previous_hash = "0"

    if last:
        previous_hash = last[0]

    # GENERATE BLOCK HASH
    block_hash = generate_hash(
        tx_data + previous_hash
    )

    # INSERT BLOCK
    cursor.execute(
        """
        INSERT INTO blocks(
            hash,
            previous_hash,
            transactions
        )
        VALUES (?, ?, ?)
        """,
        (
            block_hash,
            previous_hash,
            tx_data
        )
    )

    conn.commit()
    conn.close()

    return True