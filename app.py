
from flask import Flask, render_template, request
import sqlite3, csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "ranking.db"

app = Flask(__name__)

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    DATA_DIR.mkdir(exist_ok=True, parents=True)
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS listas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                criado_em TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS jogadores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lista_id INTEGER NOT NULL,
                nome TEXT NOT NULL,
                nivel INTEGER NOT NULL,
                pontuacao REAL NOT NULL,
                FOREIGN KEY(lista_id) REFERENCES listas(id)
            )
        """)
        conn.commit()

def insert_player(conn, lista_id, nome, nivel, pontuacao):
    cur = conn.cursor()
    cur.execute("INSERT INTO jogadores (lista_id, nome, nivel, pontuacao) VALUES (?, ?, ?, ?)",
                (lista_id, nome, int(nivel), float(pontuacao)))
    conn.commit()

def create_list_with_csv(nome_lista, csv_file, fallback_players):
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO listas (nome, criado_em) VALUES (?, ?)", (nome_lista, datetime.now().isoformat()))
        lista_id = cur.lastrowid

        if csv_file.exists():
            with open(csv_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        nome = row.get("nome", "").strip()
                        nivel = int(row.get("nivel", "0"))
                        pontuacao = float(row.get("pontuacao", "0"))
                        if nome:
                            insert_player(conn, lista_id, nome, nivel, pontuacao)
                    except Exception:
                        pass
        else:
            # fallback se não existir CSV
            for n, nv, p in fallback_players:
                insert_player(conn, lista_id, n, nv, p)

def bootstrap():
    init_db()
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM listas")
        if cur.fetchone()[0] == 0:
            # Definições de fallback
            jogadores1 = [
                ("Felipe", 12, 450.5),
                ("Ellen", 10, 320.0),
                ("Grazi", 11, 410.2),
                ("João", 9, 280.0),
                ("Maria", 13, 470.7),
            ]
            jogadores2 = [
                ("Ana", 12, 455.0),
                ("Pedro", 11, 400.0),
                ("Lucas", 14, 495.5),
                ("Carla", 10, 310.0),
                ("Bruno", 13, 460.0),
            ]

            create_list_with_csv("Lista - Arquivo 1", DATA_DIR / "jogadores1.csv", jogadores1)
            create_list_with_csv("Lista - Arquivo 2", DATA_DIR / "jogadores2.csv", jogadores2)

@app.route("/")
def index():
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, nome FROM listas ORDER BY id ASC")
        listas = cur.fetchall()

        lista_id = request.args.get("lista_id", None, type=int)
        if not lista_id and listas:
            lista_id = listas[0]["id"]

        jogadores = []
        lista_nome = None
        if lista_id:
            cur.execute("SELECT nome FROM listas WHERE id=?", (lista_id,))
            row = cur.fetchone()
            lista_nome = row["nome"] if row else "Lista selecionada"

            cur.execute("""
                SELECT nome, nivel, pontuacao
                FROM jogadores
                WHERE lista_id=?
                ORDER BY pontuacao DESC, nivel DESC, nome ASC
            """, (lista_id,))
            jogadores = cur.fetchall()

        top3 = jogadores[:3] if jogadores else []

    return render_template("index.html",
                           listas=listas,
                           lista_id=lista_id,
                           lista_nome=lista_nome,
                           jogadores=jogadores,
                           top3=top3)

if __name__ == "__main__":
    if not DB_PATH.exists():
        bootstrap()
    else:
        init_db()
    app.run(debug=True)
