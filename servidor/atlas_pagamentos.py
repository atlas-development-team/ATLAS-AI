#!/usr/bin/env python3
"""
Servidor de contas e pagamentos do ATLAS AI.

Fluxo:
1. Cliente cria conta / entra (e-mail + senha).
2. Cliente toca em Assinar Plus/Premium no site.
3. Este servidor cria uma sessão de checkout na Stripe.
   No checkout da Stripe o cliente pode pagar com Google Pay, cartão etc.
4. A Stripe avisa este servidor pelo webhook quando o pagamento é aprovado.
5. O servidor ativa o plano na conta do cliente automaticamente.

Variáveis de ambiente:
- STRIPE_SECRET_KEY       chave secreta da Stripe (sk_test_... ou sk_live_...)
- STRIPE_WEBHOOK_SECRET   segredo do webhook (whsec_...)
- ATLAS_SITE_URL          URL do site, ex.: https://atlasai.com.br
- PORT                    porta do servidor (padrão 8787)
- ATLAS_DB                caminho do banco SQLite (padrão atlas.db)
- GOOGLE_CLIENT_ID        ID do cliente OAuth do Google (login com Google)

Sem dependências externas: só biblioteca padrão do Python.
"""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PLANOS = {
    "plus": {"nome": "ATLAS Plus", "valor_centavos": 1990},
    "premium": {"nome": "ATLAS Premium", "valor_centavos": 4990},
}

DB = os.environ.get("ATLAS_DB", "atlas.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "")
SITE_URL = os.environ.get("ATLAS_SITE_URL", "http://localhost:8000").rstrip("/")
BANCO_MODO = "sqlite"
_NEON_FALHOU = False


class Resultado:
    def __init__(self, cursor, postgres):
        self.cursor = cursor
        self.postgres = postgres
        self.lastrowid = None
        self._linha = None
        if cursor.description:
            linha = cursor.fetchone()
            if linha:
                self._linha = linha
                try:
                    self.lastrowid = linha["id"]
                except Exception:
                    self.lastrowid = getattr(cursor, "lastrowid", None)

    def fetchone(self):
        if self._linha is not None:
            linha, self._linha = self._linha, None
            return linha
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()


class Conexao:
    """Mesma interface para SQLite local e Postgres publicado."""

    def __init__(self, conn, postgres=False):
        self.conn = conn
        self.postgres = postgres

    def execute(self, sql, params=()):
        if self.postgres:
            sql = sql.replace("?", "%s")
            cur = self.conn.cursor()
            cur.execute(sql, params)
            return Resultado(cur, True)
        return Resultado(self.conn.execute(sql, params), False)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()


def db():
    global BANCO_MODO, _NEON_FALHOU
    if DATABASE_URL and not _NEON_FALHOU:
        try:
            return _db_postgres()
        except Exception:
            # DATABASE_URL errada/incompleta não pode derrubar o deploy:
            # sobe em SQLite temporário e avisa no /health. Contas nesse
            # modo apagam ao reiniciar; corrigir o Neon continua necessário.
            _NEON_FALHOU = True
            BANCO_MODO = "sqlite-temporario-neon-recusou"
            print("AVISO: Neon recusou a conexão; usando SQLite temporário.", flush=True)
    BANCO_MODO = BANCO_MODO if DATABASE_URL else "sqlite"
    return _db_sqlite()


def _db_postgres():
    global BANCO_MODO
    if True:
        import psycopg
        from psycopg.rows import dict_row

        conn = Conexao(psycopg.connect(DATABASE_URL, connect_timeout=10, row_factory=dict_row), postgres=True)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                senha_hash TEXT NOT NULL,
                plano TEXT NOT NULL DEFAULT 'gratis',
                stripe_customer_id TEXT,
                stripe_subscription_id TEXT,
                google_sub TEXT,
                foto TEXT,
                criado_em BIGINT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessoes (
                token TEXT PRIMARY KEY,
                usuario_id INTEGER NOT NULL,
                criado_em BIGINT NOT NULL
            )
            """
        )
        conn.commit()
        BANCO_MODO = "neon"
        return conn


def _db_sqlite():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL,
            plano TEXT NOT NULL DEFAULT 'gratis',
            stripe_customer_id TEXT,
            stripe_subscription_id TEXT,
            criado_em INTEGER NOT NULL
        )
        """
    )
    colunas = {row[1] for row in conn.execute("PRAGMA table_info(usuarios)")}
    if "google_sub" not in colunas:
        conn.execute("ALTER TABLE usuarios ADD COLUMN google_sub TEXT")
    if "foto" not in colunas:
        conn.execute("ALTER TABLE usuarios ADD COLUMN foto TEXT")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sessoes (
            token TEXT PRIMARY KEY,
            usuario_id INTEGER NOT NULL,
            criado_em INTEGER NOT NULL
        )
        """
    )
    return Conexao(conn)


def hash_senha(senha, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(salt), 200_000)
    return f"{salt}${digest.hex()}"


def conferir_senha(senha, salvo):
    try:
        salt, _ = salvo.split("$", 1)
    except ValueError:
        return False
    return hmac.compare_digest(hash_senha(senha, salt), salvo)


def criar_sessao(conn, usuario_id):
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO sessoes (token, usuario_id, criado_em) VALUES (?, ?, ?)",
        (token, usuario_id, int(time.time())),
    )
    conn.commit()
    return token


def usuario_por_token(conn, token):
    if not token:
        return None
    row = conn.execute(
        """
        SELECT u.* FROM sessoes s
        JOIN usuarios u ON u.id = s.usuario_id
        WHERE s.token = ?
        """,
        (token,),
    ).fetchone()
    return row


def stripe_post(caminho, dados):
    chave = os.environ.get("STRIPE_SECRET_KEY", "")
    if not chave:
        raise RuntimeError("STRIPE_SECRET_KEY não configurada no servidor.")
    corpo = urllib.parse.urlencode(dados).encode()
    req = urllib.request.Request(
        f"https://api.stripe.com/v1/{caminho}",
        data=corpo,
        headers={
            "Authorization": f"Bearer {chave}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as erro:
        detalhe = erro.read().decode(errors="ignore")
        try:
            mensagem = json.loads(detalhe).get("error", {}).get("message", detalhe)
        except Exception:
            mensagem = detalhe
        raise RuntimeError(f"Stripe recusou: {mensagem}")


def verificar_assinatura_stripe(payload, cabecalho):
    segredo = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
    if not segredo:
        return False
    partes = dict(p.split("=", 1) for p in cabecalho.split(",") if "=" in p)
    timestamp = partes.get("t", "")
    assinatura = partes.get("v1", "")
    if not timestamp or not assinatura:
        return False
    esperado = hmac.new(
        segredo.encode(),
        f"{timestamp}.".encode() + payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(esperado, assinatura)


def verificar_token_google(credential):
    """Valida o ID token do Google e devolve só e-mail e foto de perfil."""
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "")
    if not client_id:
        raise RuntimeError("GOOGLE_CLIENT_ID não configurado no servidor.")
    url = "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode(
        {"id_token": credential}
    )
    with urllib.request.urlopen(url, timeout=20) as resp:
        dados = json.loads(resp.read().decode())
    if dados.get("aud") != client_id:
        raise ValueError("Token do Google não pertence ao ATLAS.")
    if dados.get("email_verified") not in ("true", True):
        raise ValueError("E-mail do Google não verificado.")
    return {
        "sub": dados.get("sub"),
        "email": str(dados.get("email", "")).strip().lower(),
        "foto": dados.get("picture"),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def responder(self, status, obj):
        corpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(corpo)

    def do_OPTIONS(self):
        self.responder(200, {"ok": True})

    def ler_json(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        bruto = self.rfile.read(tamanho) if tamanho else b"{}"
        return json.loads(bruto.decode() or "{}"), bruto

    def token(self):
        auth = self.headers.get("Authorization", "")
        return auth[7:].strip() if auth.lower().startswith("bearer ") else ""

    def do_GET(self):
        if self.path == "/health":
            return self.responder(200, {"ok": True, "servico": "atlas-pagamentos", "banco": BANCO_MODO})
        if self.path == "/api/me":
            conn = db()
            usuario = usuario_por_token(conn, self.token())
            if not usuario:
                return self.responder(401, {"erro": "Faça login para continuar."})
            return self.responder(
                200,
                {
                    "email": usuario["email"],
                    "foto": usuario["foto"],
                    "plano": usuario["plano"],
                },
            )
        return self.responder(404, {"erro": "Rota não encontrada."})

    def do_POST(self):
        try:
            if self.path == "/api/stripe/webhook":
                return self.webhook()
            dados, _ = self.ler_json()
            if self.path == "/api/cadastro":
                return self.cadastro(dados)
            if self.path == "/api/login":
                return self.login(dados)
            if self.path == "/api/login-google":
                return self.login_google(dados)
            if self.path == "/api/checkout":
                return self.checkout(dados)
            return self.responder(404, {"erro": "Rota não encontrada."})
        except Exception as erro:
            return self.responder(500, {"erro": str(erro)})

    def cadastro(self, dados):
        email = str(dados.get("email", "")).strip().lower()
        senha = str(dados.get("senha", ""))
        if "@" not in email or len(senha) < 6:
            return self.responder(400, {"erro": "Use um e-mail válido e senha com pelo menos 6 caracteres."})
        conn = db()
        if conn.execute("SELECT id FROM usuarios WHERE email = ?", (email,)).fetchone():
            return self.responder(409, {"erro": "Esse e-mail já tem conta. Faça login."})
        try:
            cur = conn.execute(
                "INSERT INTO usuarios (email, senha_hash, criado_em) VALUES (?, ?, ?) RETURNING id",
                (email, hash_senha(senha), int(time.time())),
            )
            conn.commit()
        except Exception:
            return self.responder(409, {"erro": "Esse e-mail já tem conta. Faça login."})
        token = criar_sessao(conn, cur.lastrowid)
        return self.responder(201, {"token": token, "email": email, "plano": "gratis"})

    def login(self, dados):
        email = str(dados.get("email", "")).strip().lower()
        senha = str(dados.get("senha", ""))
        conn = db()
        usuario = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        if not usuario or not conferir_senha(senha, usuario["senha_hash"]):
            return self.responder(401, {"erro": "E-mail ou senha incorretos."})
        token = criar_sessao(conn, usuario["id"])
        return self.responder(200, {"token": token, "email": email, "plano": usuario["plano"]})

    def login_google(self, dados):
        credential = str(dados.get("credential", "")).strip()
        if not credential:
            return self.responder(400, {"erro": "Token do Google não recebido."})
        try:
            google = verificar_token_google(credential)
        except Exception:
            return self.responder(401, {"erro": "Não consegui validar seu login com Google."})
        if not google["sub"] or not google["email"]:
            return self.responder(401, {"erro": "Google não enviou e-mail válido."})

        conn = db()
        usuario = conn.execute(
            "SELECT * FROM usuarios WHERE google_sub = ? OR email = ?",
            (google["sub"], google["email"]),
        ).fetchone()
        if usuario:
            conn.execute(
                "UPDATE usuarios SET google_sub = ?, foto = ? WHERE id = ?",
                (google["sub"], google["foto"], usuario["id"]),
            )
            usuario_id = usuario["id"]
            plano = usuario["plano"]
        else:
            cur = conn.execute(
                """
                INSERT INTO usuarios (email, senha_hash, google_sub, foto, criado_em)
                VALUES (?, ?, ?, ?, ?) RETURNING id
                """,
                (
                    google["email"],
                    hash_senha(secrets.token_urlsafe(32)),
                    google["sub"],
                    google["foto"],
                    int(time.time()),
                ),
            )
            usuario_id = cur.lastrowid
            plano = "gratis"
        conn.commit()
        token = criar_sessao(conn, usuario_id)
        return self.responder(
            200,
            {
                "token": token,
                "email": google["email"],
                "foto": google["foto"],
                "plano": plano,
            },
        )

    def checkout(self, dados):
        plano = str(dados.get("plano", "")).lower()
        if plano not in PLANOS:
            return self.responder(400, {"erro": "Plano inválido. Use plus ou premium."})
        conn = db()
        usuario = usuario_por_token(conn, self.token())
        if not usuario:
            return self.responder(401, {"erro": "Faça login antes de assinar."})

        info = PLANOS[plano]
        sessao = stripe_post(
            "checkout/sessions",
            {
                "mode": "subscription",
                "allowed_payment_method_types[0]": "card",
                "customer_email": usuario["email"],
                "client_reference_id": str(usuario["id"]),
                "line_items[0][quantity]": "1",
                "line_items[0][price_data][currency]": "brl",
                "line_items[0][price_data][unit_amount]": str(info["valor_centavos"]),
                "line_items[0][price_data][recurring][interval]": "month",
                "line_items[0][price_data][product_data][name]": info["nome"],
                "metadata[usuario_id]": str(usuario["id"]),
                "metadata[plano]": plano,
                "subscription_data[metadata][usuario_id]": str(usuario["id"]),
                "subscription_data[metadata][plano]": plano,
                "success_url": f"{SITE_URL}/?pagamento=sucesso&plano={plano}",
                "cancel_url": f"{SITE_URL}/?pagamento=cancelado",
                "locale": "pt-BR",
            },
        )
        return self.responder(200, {"url": sessao["url"]})

    def webhook(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        payload = self.rfile.read(tamanho)
        assinatura = self.headers.get("Stripe-Signature", "")
        if not verificar_assinatura_stripe(payload, assinatura):
            return self.responder(400, {"erro": "Assinatura do webhook inválida."})

        evento = json.loads(payload.decode())
        tipo = evento.get("type")
        objeto = evento.get("data", {}).get("object", {})
        conn = db()

        if tipo == "checkout.session.completed":
            usuario_id = objeto.get("client_reference_id") or objeto.get("metadata", {}).get("usuario_id")
            plano = objeto.get("metadata", {}).get("plano")
            if usuario_id and plano in PLANOS:
                conn.execute(
                    """
                    UPDATE usuarios
                    SET plano = ?, stripe_customer_id = ?, stripe_subscription_id = ?
                    WHERE id = ?
                    """,
                    (plano, objeto.get("customer"), objeto.get("subscription"), int(usuario_id)),
                )
                conn.commit()

        elif tipo in ("customer.subscription.deleted", "invoice.payment_failed"):
            subscription_id = objeto.get("id") if tipo.startswith("customer.") else objeto.get("subscription")
            if subscription_id:
                conn.execute(
                    "UPDATE usuarios SET plano = 'gratis' WHERE stripe_subscription_id = ?",
                    (subscription_id,),
                )
                conn.commit()

        return self.responder(200, {"recebido": True})


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", "8787"))
    db().close()
    print(f"ATLAS pagamentos ouvindo na porta {porta}")
    ThreadingHTTPServer(("0.0.0.0", porta), Handler).serve_forever()
