import os
import sqlite3
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from esg import compute_esg_scores

DB_PATH = os.getenv("DATABASE_PATH", "./data.db")
INITIAL_FAKE_BALANCE = float(os.getenv("INITIAL_FAKE_BALANCE", 1000))
BONDING_LIQUIDITY = float(os.getenv("BONDING_LIQUIDITY", 12.0))


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            api_key TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS users (
            address TEXT PRIMARY KEY,
            balance REAL NOT NULL,
            created_at TEXT,
            kyc_status TEXT DEFAULT 'not_started'
        );

        CREATE TABLE IF NOT EXISTS markets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            description TEXT,
            category TEXT,
            close_time TEXT,
            status TEXT DEFAULT 'open',
            outcome TEXT,
            liquidity REAL DEFAULT 12.0,
            yes_shares REAL DEFAULT 0,
            no_shares REAL DEFAULT 0,
            env_score REAL,
            social_score REAL,
            governance_score REAL,
            overall_esg_score REAL,
            company_id INTEGER REFERENCES companies(id)
        );

        CREATE TABLE IF NOT EXISTS positions (
            user_address TEXT,
            market_id INTEGER,
            yes_shares REAL DEFAULT 0,
            no_shares REAL DEFAULT 0,
            avg_price_yes REAL DEFAULT 0,
            avg_price_no REAL DEFAULT 0,
            settled INTEGER DEFAULT 0,
            PRIMARY KEY (user_address, market_id)
        );

        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_address TEXT,
            market_id INTEGER,
            side TEXT,
            size REAL,
            price REAL,
            cost REAL,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS kyc (
            user_address TEXT PRIMARY KEY,
            face_image TEXT,
            document_image TEXT,
            status TEXT
        );
        """
    )
    conn.commit()
    seed_companies(conn)
    seed_markets(conn)
    conn.close()


def seed_companies(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM companies")
    count = cur.fetchone()[0]
    if count > 0:
        return
    companies = [
        {"name": "TechCorp", "api_key": "techcorp-key-123"},
        {"name": "FinanceInc", "api_key": "financeinc-key-456"},
    ]
    for company in companies:
        cur.execute(
            "INSERT INTO companies (name, api_key) VALUES (?, ?)",
            (company["name"], company["api_key"])
        )
    conn.commit()


def seed_markets(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM markets")
    count = cur.fetchone()[0]
    if count > 0:
        return
    # Set close_time to 30 days in the future so markets stay open for demo
    future_close = (datetime.utcnow() + timedelta(days=30)).isoformat()
    seeds = [
        {
            "question": "Will Madrid host a major tech summit in 2026?",
            "description": "Educational demo market around Spain's tech ecosystem.",
            "category": "politics",
            "close_time": future_close,
        },
        {
            "question": "Will Spain qualify for the Euro 2028 finals?",
            "description": "Sports themed illustrative market.",
            "category": "sports",
            "close_time": future_close,
        },
        {
            "question": "Will BTC stay above €40k by end of 2026?",
            "description": "Finance/crypto themed demo market.",
            "category": "crypto",
            "close_time": future_close,
        },
    ]
    for seed in seeds:
        env_score, social_score, governance_score, overall = compute_esg_scores(
            seed["question"], seed["category"]
        )
        cur.execute(
            """
            INSERT INTO markets (question, description, category, close_time,
            env_score, social_score, governance_score, overall_esg_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                seed["question"],
                seed["description"],
                seed["category"],
                seed["close_time"],
                env_score,
                social_score,
                governance_score,
                overall,
            ),
        )
    conn.commit()


def get_user(address: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE address = ?", (address,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def create_user(address: str, initial_balance: float = INITIAL_FAKE_BALANCE) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute(
        "INSERT OR REPLACE INTO users (address, balance, created_at, kyc_status) VALUES (?, ?, ?, ?)",
        (address, initial_balance, now, "not_started"),
    )
    conn.commit()
    conn.close()
    return {"address": address, "balance": initial_balance, "created_at": now, "kyc_status": "not_started"}


def update_balance(address: str, delta: float) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE users SET balance = balance + ? WHERE address = ?", (delta, address))
    conn.commit()
    conn.close()


def get_market(market_id: int) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM markets WHERE id = ?", (market_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def list_markets() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM markets ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_market(payload: Dict[str, Any]) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    env_score, social_score, governance_score, overall = compute_esg_scores(
        payload["question"], payload.get("category", "")
    )
    cur.execute(
        """
        INSERT INTO markets (question, description, category, close_time, liquidity,
        env_score, social_score, governance_score, overall_esg_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload["question"],
            payload.get("description"),
            payload.get("category"),
            payload.get("close_time"),
            float(payload.get("liquidity", BONDING_LIQUIDITY)),
            env_score,
            social_score,
            governance_score,
            overall,
        ),
    )
    conn.commit()
    market_id = cur.lastrowid
    conn.close()
    return get_market(market_id)


def update_market_shares(market_id: int, yes_delta: float = 0, no_delta: float = 0) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE markets SET yes_shares = yes_shares + ?, no_shares = no_shares + ? WHERE id = ?",
        (yes_delta, no_delta, market_id),
    )
    conn.commit()
    conn.close()


def resolve_market(market_id: int, outcome: str) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE markets SET status = 'resolved', outcome = ? WHERE id = ?",
        (outcome.lower(), market_id),
    )
    conn.commit()
    conn.close()
    return get_market(market_id)


def get_positions(address: str) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM positions WHERE user_address = ?", (address,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def upsert_position(address: str, market_id: int, side: str, size: float, price: float) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM positions WHERE user_address = ? AND market_id = ?", (address, market_id))
    existing = cur.fetchone()
    if not existing:
        cur.execute(
            """
            INSERT INTO positions (user_address, market_id, yes_shares, no_shares, avg_price_yes, avg_price_no)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                address,
                market_id,
                size if side == "yes" else 0,
                size if side == "no" else 0,
                price if side == "yes" else 0,
                price if side == "no" else 0,
            ),
        )
    else:
        pos = dict(existing)
        if side == "yes":
            total_cost = pos["avg_price_yes"] * pos["yes_shares"] + price * size
            new_yes = pos["yes_shares"] + size
            avg_yes = total_cost / new_yes if new_yes else 0
            cur.execute(
                "UPDATE positions SET yes_shares = ?, avg_price_yes = ? WHERE user_address = ? AND market_id = ?",
                (new_yes, avg_yes, address, market_id),
            )
        else:
            total_cost = pos["avg_price_no"] * pos["no_shares"] + price * size
            new_no = pos["no_shares"] + size
            avg_no = total_cost / new_no if new_no else 0
            cur.execute(
                "UPDATE positions SET no_shares = ?, avg_price_no = ? WHERE user_address = ? AND market_id = ?",
                (new_no, avg_no, address, market_id),
            )
    conn.commit()
    conn.close()


def record_trade(address: str, market_id: int, side: str, size: float, price: float, cost: float) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO trades (user_address, market_id, side, size, price, cost, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (address, market_id, side, size, price, cost, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_kyc_status(address: str) -> str:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT status FROM kyc WHERE user_address = ?", (address,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return "not_started"
    return row["status"]


def set_kyc(address: str, face_image: str, document_image: str, status: str) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO kyc (user_address, face_image, document_image, status)
        VALUES (?, ?, ?, ?)
        """,
        (address, face_image, document_image, status),
    )
    cur.execute("UPDATE users SET kyc_status = ? WHERE address = ?", (status, address))
    conn.commit()
    conn.close()


# Company functions
def get_company_by_api_key(api_key: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM companies WHERE api_key = ?", (api_key,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def create_company_market(company_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO markets (question, description, category, close_time, company_id, liquidity)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            payload["question"],
            payload.get("description"),
            payload.get("category"),
            payload.get("close_time"),
            company_id,
            payload.get("liquidity", 12.0),
        ),
    )
    market_id = cur.lastrowid
    conn.commit()
    conn.close()
    return get_market(market_id)


def list_company_markets(company_id: int) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM markets WHERE company_id = ?", (company_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_company_market(company_id: int, market_id: int) -> Optional[Dict[str, Any]]:
    market = get_market(market_id)
    if market and market.get("company_id") == company_id:
        return market
    return None


def settle_positions(market_id: int, outcome: str) -> List[Tuple[str, float]]:
    """
    Returns list of (address, payout)
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM positions WHERE market_id = ? AND settled = 0", (market_id,))
    rows = cur.fetchall()
    payouts: List[Tuple[str, float]] = []
    for row in rows:
        pos = dict(row)
        win_shares = pos["yes_shares"] if outcome == "yes" else pos["no_shares"]
        payout = float(win_shares)
        if payout > 0:
            payouts.append((pos["user_address"], payout))
            cur.execute("UPDATE users SET balance = balance + ? WHERE address = ?", (payout, pos["user_address"]))
        cur.execute(
            "UPDATE positions SET settled = 1 WHERE user_address = ? AND market_id = ?",
            (pos["user_address"], market_id),
        )
    conn.commit()
    conn.close()
    return payouts
