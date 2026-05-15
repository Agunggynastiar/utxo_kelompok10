import sqlite3


DB_NAME = "blockchain.db"


def connect():
    return sqlite3.connect(DB_NAME)


def setup_database():

    conn = connect()
    cursor = conn.cursor()

    # WALLET
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS wallets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT
        )
        """
    )

    # UTXO
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS utxos (
            id TEXT PRIMARY KEY,
            owner TEXT,
            amount INTEGER,
            spent INTEGER
        )
        """
    )

    # BLOCK
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS blocks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hash TEXT,
            previous_hash TEXT,
            transactions TEXT
        )
        """
    )

    conn.commit()
    conn.close()