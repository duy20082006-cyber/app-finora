# -*- coding: utf-8 -*-
"""
FINANCELIFE 3.0
Streamlit + Turso Cloud (SQLite-compatible) + Email/Password Authentication + Cloudinary Images
Run: streamlit run app.py
"""

import os
import re
import uuid
import sqlite3
import json
import secrets
from datetime import date, datetime, timedelta
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

# =========================================================
# PAGE CONFIG / THEME
# =========================================================
st.set_page_config(
    page_title="FINANCELIFE 3.0",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Be Vietnam Pro',sans-serif;}
.stApp {background:#F3F6FA;}
[data-testid="stSidebar"] {background:#10223D;}
[data-testid="stSidebar"] * {color:#F4F8FC;}
[data-testid="stMetric"] {
 background:white;border:1px solid #E5ECF3;padding:16px 18px;border-radius:16px;
 box-shadow:0 4px 14px rgba(16,34,61,.04);
}
[data-testid="stMetricLabel"] {color:#64748B;font-weight:600;}
[data-testid="stMetricValue"] {color:#153B5B;font-weight:800;}
.hero {
 background:linear-gradient(115deg,#10223D 0%,#174D70 58%,#16877F 100%);
 border-radius:22px;padding:25px 29px;color:white;margin-bottom:22px;
}
.hero h1 {color:white;font-size:32px;font-weight:800;margin:0;}
.hero p {color:#D8E9F1;font-size:14px;margin:6px 0 0;}
.section-head {color:#142B46;font-size:25px;font-weight:800;margin:3px 0 5px;}
.section-desc {color:#718096;font-size:14px;margin-bottom:18px;}
div[data-testid="stForm"] {background:white;border:1px solid #E5ECF4;border-radius:15px;padding:16px;}
.stButton>button {border-radius:10px;font-weight:700;}
div[data-testid="stDataFrame"] {border-radius:13px;overflow:hidden;}
hr {border-color:#E4EAF1;}
</style>
""", unsafe_allow_html=True)

# =========================================================
# TURSO CLOUD DATABASE + LOCAL SQLITE FALLBACK + CLOUDINARY
# =========================================================
import bcrypt
import cloudinary
import cloudinary.uploader
from cloudinary.utils import cloudinary_url

ALLOWED_TABLES = {
    "users", "profiles", "households", "household_members",
    "transactions", "goals", "shared_expenses",
    "freelancer_clients", "freelancer_projects",
    "calendar_events", "saving_challenges", "tool_records"
}


def _read_secret(name, default=None):
    """Read a credential from environment variables or Streamlit Secrets."""
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        value = st.secrets.get(name, default)
        return str(value).strip() if value else default
    except Exception:
        return default


TURSO_DATABASE_URL = _read_secret("TURSO_DATABASE_URL")
TURSO_AUTH_TOKEN = _read_secret("TURSO_AUTH_TOKEN")
CLOUDINARY_CLOUD_NAME = _read_secret("CLOUDINARY_CLOUD_NAME")
CLOUDINARY_API_KEY = _read_secret("CLOUDINARY_API_KEY")
CLOUDINARY_API_SECRET = _read_secret("CLOUDINARY_API_SECRET")

TURSO_CONFIG_INCOMPLETE = bool(TURSO_DATABASE_URL) != bool(TURSO_AUTH_TOKEN)
USE_TURSO = bool(TURSO_DATABASE_URL and TURSO_AUTH_TOKEN)
LOCAL_DB_PATH = os.path.abspath(
    os.getenv(
        "FINANCELIFE_DB_PATH",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "financelife_local.db")
    )
)


def db_connection():
    """Open a short-lived Turso HTTP connection, or local SQLite for development."""
    if TURSO_CONFIG_INCOMPLETE:
        raise RuntimeError(
            "Thiếu cấu hình Turso: cần khai báo đồng thời TURSO_DATABASE_URL và "
            "TURSO_AUTH_TOKEN trong Streamlit Secrets."
        )
    if USE_TURSO:
        try:
            import turso_serverless
        except ImportError as exc:
            raise RuntimeError(
                "Chưa cài turso-serverless. Hãy triển khai lại để cài requirements.txt."
            ) from exc
        return turso_serverless.connect(TURSO_DATABASE_URL, auth_token=TURSO_AUTH_TOKEN)

    db_dir = os.path.dirname(LOCAL_DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(LOCAL_DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def _normalise_sql(query):
    """Normalize placeholders and timestamps retained from the earlier SQL layer."""
    query = str(query)
    query = query.replace("%s", "?")
    query = re.sub(r"\bNOW\(\)", "CURRENT_TIMESTAMP", query, flags=re.IGNORECASE)
    return query


def _decode_row(row, description=None):
    """Convert SQLite/libSQL/Turso DB-API rows into dictionaries."""
    if row is None:
        return None
    if isinstance(row, dict):
        item = dict(row)
    elif hasattr(row, "keys"):
        item = {key: row[key] for key in row.keys()}
    else:
        columns = []
        if description:
            columns = [col[0] if isinstance(col, (tuple, list)) else getattr(col, "name", str(col))
                       for col in description]
        item = dict(zip(columns, row)) if columns else {}
    if isinstance(item.get("payload"), str):
        try:
            item["payload"] = json.loads(item["payload"])
        except (TypeError, ValueError):
            pass
    return item


def db_execute(query, params=None, fetch="none"):
    conn = db_connection()
    try:
        values = []
        for value in (params or []):
            if isinstance(value, (dict, list)):
                values.append(json.dumps(value, ensure_ascii=False))
            else:
                values.append(value)
        cur = conn.execute(_normalise_sql(query), values)
        if fetch == "one":
            result = _decode_row(cur.fetchone(), getattr(cur, "description", None))
        elif fetch == "all":
            result = [
                _decode_row(row, getattr(cur, "description", None))
                for row in cur.fetchall()
            ]
        else:
            result = getattr(cur, "rowcount", 0)
        conn.commit()
        return result
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def db_select(table, columns="*", filters=None, order=None, limit=500):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    if columns == "*":
        select_sql = "*"
    else:
        col_names = [x.strip() for x in columns.split(",")]
        if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", x) for x in col_names):
            raise ValueError("Tên cột không hợp lệ.")
        select_sql = ", ".join(f'"{x}"' for x in col_names)
    query = f'SELECT {select_sql} FROM "{table}"'
    clauses, values = [], []
    current_uid = st.session_state.get("user_id")
    if current_uid and table == "profiles":
        clauses.append("user_id = ?")
        values.append(current_uid)
    elif current_uid and table in {
        "transactions", "goals", "shared_expenses", "freelancer_clients",
        "freelancer_projects", "calendar_events", "saving_challenges", "tool_records"
    }:
        household_filter = next(
            (v for method, args in (filters or [])
             if method == "eq" and len(args) == 2 and args[0] == "household_id"
             for v in [args[1]]), None
        )
        if household_filter:
            clauses.append("""household_id = ? AND EXISTS (
                SELECT 1 FROM household_members hm
                WHERE hm.household_id = ? AND hm.user_id = ?
            )""")
            values.extend([household_filter, household_filter, current_uid])
        else:
            clauses.append("user_id = ?")
            values.append(current_uid)
    for method, args in (filters or []):
        if method != "eq" or len(args) != 2:
            raise ValueError("Bộ lọc chỉ hỗ trợ phép so sánh bằng.")
        col, value = args
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", col):
            raise ValueError("Tên cột lọc không hợp lệ.")
        clauses.append(f'"{col}" = ?')
        values.append(value)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    if order:
        col, desc = order
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", col):
            raise ValueError("Tên cột sắp xếp không hợp lệ.")
        query += f' ORDER BY "{col}" {"DESC" if desc else "ASC"}'
    query += " LIMIT ?"
    values.append(max(1, min(int(limit), 2000)))
    return db_execute(query, values, "all")


def db_insert(table, payload):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    if not payload:
        raise ValueError("Dữ liệu thêm đang trống.")
    cols = list(payload.keys())
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", c) for c in cols):
        raise ValueError("Tên cột không hợp lệ.")
    current_uid = st.session_state.get("user_id")
    if table != "users" and "user_id" in payload and current_uid and str(payload["user_id"]) != str(current_uid):
        raise PermissionError("Không thể tạo dữ liệu cho tài khoản khác.")
    if table == "households" and current_uid and str(payload.get("owner_id")) != str(current_uid):
        raise PermissionError("Chỉ có thể tạo không gian do bạn sở hữu.")
    if table == "household_members" and current_uid and str(payload.get("user_id")) != str(current_uid):
        raise PermissionError("Không thể tự thêm tài khoản khác vào không gian.")
    quoted_cols = ", ".join(f'"{c}"' for c in cols)
    placeholders = ", ".join("?" for _ in cols)
    query = f'INSERT INTO "{table}" ({quoted_cols}) VALUES ({placeholders}) RETURNING *'
    values = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in payload.values()]
    row = db_execute(query, values, "one")
    return [row] if row else []


def db_update(table, row_id, payload):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    cols = list(payload.keys())
    if not cols or any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", c) for c in cols):
        raise ValueError("Dữ liệu cập nhật không hợp lệ.")
    sets = ", ".join(f'"{c}" = ?' for c in cols)
    where_sql = 'id = ? AND user_id = ?'
    where_vals = [row_id, st.session_state.user_id]
    if table not in {"users", "profiles", "households", "household_members"}:
        where_sql = f"""id = ? AND (
            user_id = ? OR (
                household_id IS NOT NULL AND EXISTS (
                    SELECT 1 FROM household_members hm
                    WHERE hm.household_id = "{table}".household_id
                      AND hm.user_id = ?
                )
            )
        )"""
        where_vals = [row_id, st.session_state.user_id, st.session_state.user_id]
    query = f'UPDATE "{table}" SET {sets} WHERE {where_sql} RETURNING *'
    vals = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in payload.values()]
    row = db_execute(query, vals + where_vals, "one")
    return [row] if row else []


def db_delete(table, row_id):
    if table not in ALLOWED_TABLES:
        raise ValueError("Bảng dữ liệu không được phép.")
    if table in {"users", "profiles"}:
        where = "id = ? AND user_id = ?"
        params = [row_id, st.session_state.user_id]
    elif table in {"households", "household_members"}:
        where = "id = ?"
        params = [row_id]
    else:
        where = f"""id = ? AND (
            user_id = ? OR (
                household_id IS NOT NULL AND EXISTS (
                    SELECT 1 FROM household_members hm
                    WHERE hm.household_id = "{table}".household_id
                      AND hm.user_id = ?
                )
            )
        )"""
        params = [row_id, st.session_state.user_id, st.session_state.user_id]
    return db_execute(f'DELETE FROM "{table}" WHERE {where}', params)

def money(v):
    try:
        return f"{float(v):,.0f} đ".replace(",", ".")
    except Exception:
        return "0 đ"

def heading(title, desc=""):
    st.markdown(f'<div class="section-head">{title}</div>', unsafe_allow_html=True)
    if desc:
        st.markdown(f'<div class="section-desc">{desc}</div>', unsafe_allow_html=True)

def metrics(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)

def safe_float(value, default=0):
    try:
        return float(value or 0)
    except (ValueError, TypeError):
        return float(default)

def notify_error(prefix, exc):
    st.error(f"{prefix}: {str(exc)}")
    st.caption("Kiểm tra kết nối Turso hoặc SQLite cục bộ và cấu hình Cloudinary (nếu có tải ảnh).")

def configure_cloudinary():
    if CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET:
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET,
            secure=True
        )
        return True
    return False

def upload_private_image(uploaded, folder="images"):
    if uploaded is None:
        return None
    if uploaded.size > 5 * 1024 * 1024:
        st.error("Ảnh vượt quá giới hạn 5 MB.")
        return None
    if uploaded.type not in {"image/png", "image/jpeg", "image/webp"}:
        st.error("Chỉ chấp nhận PNG, JPG hoặc WEBP.")
        return None
    if not configure_cloudinary():
        st.error("Chưa cấu hình Cloudinary. Ảnh không được tải lên.")
        return None
    result = cloudinary.uploader.upload(
        uploaded.getvalue(),
        folder=f"financelife/{st.session_state.user_id}/{folder}",
        resource_type="image",
        type="authenticated",
        overwrite=False,
        unique_filename=True
    )
    return result.get("public_id")

def signed_image_url(public_id):
    if not public_id or not configure_cloudinary():
        return None
    try:
        url, _ = cloudinary_url(
            public_id, secure=True, type="authenticated",
            sign_url=True, resource_type="image"
        )
        return url
    except Exception:
        return None

def image_preview(public_id, width=220):
    url = signed_image_url(public_id)
    if url:
        st.image(url, width=width)

def get_households():
    rows = db_execute("""
        SELECT h.id, h.name, h.invite_code, hm.role
        FROM households h
        JOIN household_members hm ON hm.household_id = h.id
        WHERE hm.user_id = %s
        ORDER BY h.created_at DESC
    """, [st.session_state.user_id], "all")
    return rows

def current_household_id():
    return st.session_state.get("active_household_id")

def shared_scope_selector(key="scope"):
    households = st.session_state.get("households", [])
    opts = {"Chỉ mình tôi": None}
    for h in households:
        opts[f"Chia sẻ: {h['name']}"] = h["id"]
    chosen = st.selectbox("Phạm vi dữ liệu", list(opts.keys()), key=key)
    return opts[chosen]

def insert_owned(table, fields, household_id=None):
    payload = dict(fields)
    payload["user_id"] = st.session_state.user_id
    payload["household_id"] = household_id
    if household_id:
        ensure_household_member(household_id, st.session_state.user_id)
    return db_insert(table, payload)

def ensure_household_member(household_id, user_id):
    row = db_execute(
        "SELECT 1 FROM household_members WHERE household_id=%s AND user_id=%s",
        [household_id, user_id], "one"
    )
    if not row:
        raise PermissionError("Bạn không phải thành viên của không gian này.")

def save_tool_record(tool_key, title, payload, household_id=None):
    return insert_owned("tool_records", {
        "tool_key": tool_key, "title": title, "payload": payload
    }, household_id)

def plot_pie(df, names, values, title):
    if df.empty:
        st.info("Chưa có dữ liệu để hiển thị.")
        return
    d = df.copy()
    d[values] = pd.to_numeric(d[values], errors="coerce").fillna(0)
    d = d[d[values] > 0]
    if d.empty:
        st.info("Chưa có dữ liệu lớn hơn 0 để vẽ biểu đồ.")
        return
    fig = px.pie(d, names=names, values=values, hole=.5, title=title)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Be Vietnam Pro"),
                      margin=dict(l=8,r=8,t=50,b=8), legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

def plot_line(df, x, y, title):
    fig = px.line(df, x=x, y=y, markers=True, title=title)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Be Vietnam Pro"), margin=dict(l=8,r=8,t=50,b=8))
    st.plotly_chart(fig, use_container_width=True)

def join_household_by_code(code, user_id):
    household = db_execute(
        "SELECT id FROM households WHERE invite_code=%s", [code], "one"
    )
    if not household:
        raise ValueError("Mã mời không hợp lệ.")
    db_execute("""
        INSERT INTO household_members(household_id,user_id,role)
        VALUES (%s,%s,'member') ON CONFLICT (household_id,user_id) DO NOTHING
    """, [household["id"], user_id])
    return household["id"]

def create_user(email, password, display_name):
    normalized = email.strip().lower()
    if not normalized or "@" not in normalized:
        raise ValueError("Email không hợp lệ.")
    if len(password) < 10:
        raise ValueError("Mật khẩu cần tối thiểu 10 ký tự.")
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    return db_insert("users", {
        "email": normalized, "password_hash": password_hash,
        "display_name": display_name.strip()
    })

def authenticate_user(email, password):
    normalized = email.strip().lower()
    user = db_execute(
        "SELECT id,email,password_hash,display_name FROM users WHERE email=%s",
        [normalized], "one"
    )
    if not user or not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
        return None
    return user

# =========================================================
# AUTOMATIC SQLITE DATABASE INITIALIZATION
# Tables are created/updated by app.py so the GitHub project needs only 3 files.
# =========================================================
SQLITE_SCHEMA_SQL = r"""

CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    display_name TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS profiles (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    display_name TEXT NOT NULL DEFAULT '',
    avatar_path TEXT,
    age_range TEXT,
    occupation TEXT,
    income_source TEXT,
    income_stability TEXT,
    dependents INTEGER NOT NULL DEFAULT 0,
    monthly_income REAL NOT NULL DEFAULT 0,
    fixed_expenses REAL NOT NULL DEFAULT 0,
    variable_budget REAL NOT NULL DEFAULT 0,
    monthly_debt_payment REAL NOT NULL DEFAULT 0,
    debt_balance REAL NOT NULL DEFAULT 0,
    savings_balance REAL NOT NULL DEFAULT 0,
    emergency_fund REAL NOT NULL DEFAULT 0,
    financial_priority TEXT,
    goal_horizon TEXT,
    risk_profile TEXT,
    household_status TEXT,
    profile_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS households (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    name TEXT NOT NULL,
    owner_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    invite_code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS household_members (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    household_id TEXT NOT NULL REFERENCES households(id) ON DELETE CASCADE,
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role TEXT NOT NULL DEFAULT 'member' CHECK (role IN ('owner','member')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (household_id, user_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('income','expense')),
    amount REAL NOT NULL DEFAULT 0 CHECK (amount >= 0),
    category TEXT NOT NULL DEFAULT 'Khác',
    transaction_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    note TEXT NOT NULL DEFAULT '',
    receipt_path TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS goals (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    goal_type TEXT NOT NULL DEFAULT 'Khác',
    target_amount REAL NOT NULL DEFAULT 0 CHECK (target_amount >= 0),
    saved_amount REAL NOT NULL DEFAULT 0 CHECK (saved_amount >= 0),
    due_date TEXT,
    image_path TEXT,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS shared_expenses (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT NOT NULL REFERENCES households(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    amount REAL NOT NULL DEFAULT 0 CHECK (amount >= 0),
    payer TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL DEFAULT 'Khác',
    expense_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS freelancer_clients (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    contact TEXT NOT NULL DEFAULT '',
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS freelancer_projects (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    client_id TEXT REFERENCES freelancer_clients(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    project_value REAL NOT NULL DEFAULT 0 CHECK (project_value >= 0),
    paid_amount REAL NOT NULL DEFAULT 0 CHECK (paid_amount >= 0),
    deadline TEXT,
    status TEXT NOT NULL DEFAULT 'Mới',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS calendar_events (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    event_date TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Khác',
    amount REAL NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS saving_challenges (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    target_amount REAL NOT NULL DEFAULT 0 CHECK (target_amount >= 0),
    saved_amount REAL NOT NULL DEFAULT 0 CHECK (saved_amount >= 0),
    start_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    end_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Đang tham gia',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tool_records (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    household_id TEXT REFERENCES households(id) ON DELETE CASCADE,
    tool_key TEXT NOT NULL,
    title TEXT NOT NULL,
    payload TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_household_members_user ON household_members(user_id);
CREATE INDEX IF NOT EXISTS idx_household_members_household ON household_members(household_id);
CREATE INDEX IF NOT EXISTS idx_transactions_user_date ON transactions(user_id, transaction_date DESC);
CREATE INDEX IF NOT EXISTS idx_transactions_household_date ON transactions(household_id, transaction_date DESC);
CREATE INDEX IF NOT EXISTS idx_goals_user ON goals(user_id);
CREATE INDEX IF NOT EXISTS idx_goals_household ON goals(household_id);
CREATE INDEX IF NOT EXISTS idx_shared_expenses_household_date ON shared_expenses(household_id, expense_date DESC);
CREATE INDEX IF NOT EXISTS idx_clients_user ON freelancer_clients(user_id);
CREATE INDEX IF NOT EXISTS idx_projects_user ON freelancer_projects(user_id);
CREATE INDEX IF NOT EXISTS idx_calendar_user_date ON calendar_events(user_id, event_date);
CREATE INDEX IF NOT EXISTS idx_challenges_user ON saving_challenges(user_id);
CREATE INDEX IF NOT EXISTS idx_tool_records_user_created ON tool_records(user_id, created_at DESC);


"""


def initialize_database_schema():
    """Create all FINANCELIFE tables and indexes in Turso or local SQLite."""
    conn = db_connection()
    try:
        if not USE_TURSO:
            conn.execute("PRAGMA journal_mode = WAL")
        # The Turso HTTP driver exposes DB-API execute(), not sqlite3.executescript().
        # The schema contains ordinary CREATE TABLE/INDEX statements separated by semicolons.
        for statement in SQLITE_SCHEMA_SQL.split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(statement)
        conn.commit()
        return True
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


@st.cache_resource(show_spinner=False)
def ensure_database_schema_once():
    """Initialize schema once per Streamlit server process."""
    return initialize_database_schema()

# =========================================================
# EMAIL AUTHENTICATION (PASSWORD HASHED WITH BCRYPT)
# =========================================================
def auth_screen():
    st.markdown("""
    <div class="hero">
      <h1>FINANCELIFE 3.0</h1>
      <p>ỨNG DỤNG QUẢN LÝ TÀI CHÍNH CÁ NHÂN</p>
      <p>Theo dõi tiền vào – tiền ra, lập kế hoạch tiết kiệm và quản lý tài chính gia đình hoặc công việc tự do.</p>
    </div>
    """, unsafe_allow_html=True)
    left, right = st.columns([1.05, .95], gap="large")
    with left:
        st.markdown("### Quản lý tiền bạc theo cách đơn giản")
        st.markdown("""
        - 💰 Ghi lại các khoản thu nhập và chi tiêu
        - 🎯 Đặt mục tiêu và theo dõi số tiền tiết kiệm
        - ❤️ Quản lý khoản chi chung với gia đình hoặc người đồng hành
        - 💼 Theo dõi khách hàng, dự án và khoản cần thu
        """)
        st.info("Mỗi email có một tài khoản riêng. Thu nhập, chi tiêu, hồ sơ và mục tiêu được lưu riêng; chỉ dữ liệu bạn chủ động đưa vào không gian chung mới được chia sẻ.")
    with right:
        if not USE_TURSO:
            st.warning(
                "Ứng dụng đang ở chế độ SQLite cục bộ để chạy thử. "
                "Khi đưa lên Streamlit Community Cloud, hãy cấu hình TURSO_DATABASE_URL "
                "và TURSO_AUTH_TOKEN trong Settings → Secrets để dữ liệu được lưu bền vững."
            )
        mode = st.radio("Tài khoản", ["Đăng nhập", "Tạo tài khoản"], horizontal=True)
        email = st.text_input("Email", key="auth_email")
        password = st.text_input("Mật khẩu", type="password", key="auth_password")
        if mode == "Tạo tài khoản":
            display_name = st.text_input("Tên hiển thị", key="auth_display_name")
            if st.button("Tạo tài khoản", type="primary", use_container_width=True):
                try:
                    create_user(email, password, display_name)
                    st.success("Tạo tài khoản thành công. Bạn có thể đăng nhập.")
                except Exception as e:
                    message = str(e).lower()
                    if "unique" in message or "already exists" in message or "constraint" in message:
                        st.error("Email này đã được đăng ký.")
                    else:
                        st.error(f"Không thể đăng ký: {e}")
        else:
            if st.button("Đăng nhập", type="primary", use_container_width=True):
                try:
                    user = authenticate_user(email, password)
                    if not user:
                        st.error("Email hoặc mật khẩu không chính xác.")
                    else:
                        st.session_state.user_id = str(user["id"])
                        st.session_state.user_email = user["email"]
                        st.session_state.display_name = user.get("display_name") or ""
                        st.session_state.authenticated = True
                        st.rerun()
                except Exception as e:
                    st.error(f"Đăng nhập thất bại: {e}")
        st.caption("Mật khẩu tối thiểu 10 ký tự. Mỗi email có một không gian dữ liệu riêng.")

try:
    # Turso Cloud is durable across Streamlit restarts. Local SQLite is development-only.
    ensure_database_schema_once()
    db_execute("SELECT 1 AS ok", fetch="one")
except Exception as e:
    st.error("Không thể kết nối hoặc khởi tạo cơ sở dữ liệu FINANCELIFE.")
    if USE_TURSO:
        st.caption("Kiểm tra TURSO_DATABASE_URL, TURSO_AUTH_TOKEN và quyền truy cập database.")
    else:
        st.caption(f"Chế độ SQLite thử nghiệm: {LOCAL_DB_PATH}")
    st.caption(f"Chi tiết kỹ thuật: {type(e).__name__}: {e}")
    st.stop()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    auth_screen()
    st.stop()

# Ensure the account still exists on each Streamlit rerun.
try:
    current_user = db_execute(
        "SELECT id,email,display_name FROM users WHERE id=%s",
        [st.session_state.user_id], "one"
    )
    if not current_user:
        st.session_state.authenticated = False
        st.rerun()
except Exception:
    st.session_state.authenticated = False
    st.warning("Không xác thực được phiên hiện tại. Vui lòng đăng nhập lại.")
    if st.button("Quay lại đăng nhập"):
        st.rerun()
    st.stop()

# =========================================================
# HOUSEHOLD MANAGEMENT
# =========================================================
try:
    st.session_state.households = get_households()
except Exception as e:
    st.session_state.households = []
    st.error(f"Không tải được danh sách gia đình: {e}")

with st.sidebar:
    st.markdown("## 💸 FINANCELIFE")
    st.caption("SMART PERSONAL FINANCE")
    st.write(f"👤 {st.session_state.get('display_name') or st.session_state.user_email}")
    if USE_TURSO:
        st.caption("Lưu trữ: Turso Cloud • Đồng bộ trực tuyến")
    else:
        st.caption("Lưu trữ: SQLite cục bộ • Chỉ dùng thử nghiệm")
    household_options = {"Cá nhân": None}
    for h in st.session_state.households:
        household_options[f"🏡 {h['name']}"] = h["id"]
    current_id = st.session_state.get("active_household_id")
    labels = list(household_options.keys())
    selected_label = next((k for k,v in household_options.items() if v == current_id), "Cá nhân")
    selected = st.selectbox("Không gian đang xem", labels, index=labels.index(selected_label))
    st.session_state.active_household_id = household_options[selected]
    st.markdown("### MENU CHỨC NĂNG")
    navigation = {
        "Tổng quan": {
            "🏠 Tổng quan tài chính": "🏠 Dashboard",
        },
        "Quản lý tiền bạc": {
            "💳 Ghi nhận thu – chi": "💳 Smart Expense Tracker",
            "🎯 Mục tiêu tiết kiệm": "🌈 Dream Goals",
            "📅 Lịch thanh toán và sự kiện": "📅 Financial Calendar",
            "🏆 Thử thách tiết kiệm": "🏆 Saving Challenge",
        },
        "Gia đình và công việc": {
            "❤️ Tài chính gia đình / cặp đôi": "❤️ Couple Finance",
            "💼 Quản lý công việc Freelancer": "💼 Freelancer Workspace",
        },
        "Phân tích và tính toán": {
            "📊 Phân tích tình hình tài chính": "🤖 AI Financial Assistant",
            "🧮 Giới thiệu 7 công cụ tính toán": "— 7 CÔNG CỤ TÀI CHÍNH —",
            "⏱️ Tính giá dịch vụ Freelancer": "⏱️ Rate Calculator",
            "🧾 Ước tính thuế thu nhập cá nhân": "🧾 Thuế TNCN Freelancer",
            "🫙 Phân bổ khoản thu nhập": "🫙 Chia dòng tiền",
            "📄 Lập báo giá cho khách hàng": "📄 Báo giá & Invoice",
            "⚖️ Chia chi phí theo thu nhập": "⚖️ Fair Split Calculator",
            "🎉 Dự trù cưới hoặc sinh con": "🎯 Wedding / Baby Budget",
            "🌱 Tính số tiền tiết kiệm mỗi tháng": "🌱 Goal Savings Calculator",
        },
        "Cá nhân và hướng dẫn": {
            "👤 Hồ sơ tài chính cá nhân": "👤 Hồ sơ tài chính cá nhân",
            "📘 Giới thiệu và hướng dẫn sử dụng": "📘 Giới thiệu & Hướng dẫn",
            "⚙️ Hồ sơ và tài khoản": "⚙️ Hồ sơ & Tài khoản",
        },
    }
    group_names = list(navigation.keys())
    current_group = st.selectbox("Nhóm chức năng", group_names, key="nav_group")
    selected_label = st.selectbox("Chọn chức năng", list(navigation[current_group].keys()), key="nav_page")
    page = navigation[current_group][selected_label]
    st.caption("Chọn nhóm trước, sau đó chọn chức năng cần dùng.")
    st.divider()
    if st.button("Đăng xuất", use_container_width=True):
        for k in ["authenticated","user_id","user_email","display_name","active_household_id","households"]:
            st.session_state.pop(k, None)
        st.rerun()

st.markdown("## 💸 FINANCELIFE")
st.caption("Quản lý thu – chi • Lập kế hoạch tiết kiệm • Theo dõi tài chính gia đình và công việc")
st.divider()

uid = st.session_state.user_id
hid = current_household_id()

# =========================================================
# GIỚI THIỆU VÀ HƯỚNG DẪN SỬ DỤNG
# =========================================================
if page == "📘 Giới thiệu & Hướng dẫn":
    heading("Giới thiệu FINANCELIFE", "Một ứng dụng giúp người dùng ghi nhận, theo dõi và lập kế hoạch cho các khoản tiền trong cuộc sống.")
    st.markdown("### 1. FINANCELIFE dùng để làm gì?")
    st.write("FINANCELIFE hỗ trợ người dùng quản lý tài chính cá nhân trên một giao diện thống nhất. Người dùng có thể ghi lại thu nhập và chi tiêu, đặt mục tiêu tiết kiệm, theo dõi khoản chi chung và quản lý các công việc Freelancer.")

    st.markdown("### 2. Cách sử dụng theo 5 bước")
    steps = [
        ("Bước 1 – Tạo tài khoản", "Đăng ký bằng email và mật khẩu để có không gian dữ liệu riêng."),
        ("Bước 2 – Khai báo hồ sơ", "Nhập nghề nghiệp, thu nhập, chi phí và mục tiêu để hệ thống hiểu bối cảnh tài chính."),
        ("Bước 3 – Ghi nhận thu và chi", "Mỗi khi nhận tiền hoặc chi tiền, thêm một giao dịch với ngày, số tiền và danh mục."),
        ("Bước 4 – Lập kế hoạch", "Tạo mục tiêu tiết kiệm, lịch thanh toán hoặc dùng các công cụ tính toán phù hợp."),
        ("Bước 5 – Xem lại kết quả", "Mở Tổng quan tài chính hoặc Phân tích tình hình tài chính để theo dõi dữ liệu đã nhập."),
    ]
    for title, detail in steps:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(detail)

    st.markdown("### 3. Các nhóm chức năng chính")
    modules = [
        ["Tổng quan tài chính", "Tổng hợp số tiền thu, số tiền chi, chênh lệch thu – chi và mục tiêu đang theo dõi."],
        ["Ghi nhận thu – chi", "Lưu từng khoản thu nhập hoặc chi tiêu theo ngày và danh mục."],
        ["Mục tiêu và tiết kiệm", "Đặt mục tiêu, cập nhật tiến độ và tính số tiền cần tiết kiệm định kỳ."],
        ["Tài chính gia đình", "Tạo không gian chung để các thành viên chủ động chia sẻ khoản chi gia đình."],
        ["Quản lý Freelancer", "Theo dõi khách hàng, dự án, giá trị hợp đồng và khoản thanh toán."],
        ["Lịch và thử thách", "Nhắc người dùng các mốc tài chính và theo dõi kế hoạch tiết kiệm."],
        ["Phân tích và 7 công cụ", "Tính toán các chỉ số hoặc ước tính theo dữ liệu người dùng nhập."],
    ]
    st.table(pd.DataFrame(modules, columns=["Nhóm chức năng", "Công dụng"] ))

    st.markdown("### 4. Dữ liệu được xử lý như thế nào?")
    flow_cols = st.columns(3)
    flow_cols[0].markdown("**1. Người dùng nhập**")
    flow_cols[0].info("Thu nhập, chi tiêu, hồ sơ và mục tiêu")
    flow_cols[1].markdown("**2. Streamlit xử lý**")
    flow_cols[1].info("Kiểm tra dữ liệu, tính toán và hiển thị kết quả")
    flow_cols[2].markdown("**3. Turso lưu trữ**")
    flow_cols[2].info("Lưu dữ liệu trực tuyến để tải lại khi đăng nhập")
    st.caption("Luồng tổng quát: Người dùng → Giao diện Streamlit → Xử lý bằng Python → Cơ sở dữ liệu Turso → Hiển thị kết quả.")

    st.markdown("### 5. Quyền riêng tư và tài khoản")
    st.write("Mỗi tài khoản FINANCELIFE có mã người dùng riêng. Các hồ sơ, giao dịch, mục tiêu và kết quả tính toán được gắn với mã tài khoản đó. Dữ liệu chỉ được chia sẻ trong không gian gia đình khi người dùng chủ động tạo hoặc tham gia không gian chung.")
    st.write("Mật khẩu được băm bằng bcrypt trước khi lưu. Người dùng FINANCELIFE không cần đăng nhập Turso; Turso chỉ là nơi lưu dữ liệu phía sau ứng dụng.")

    st.markdown("### 6. Công nghệ sử dụng")
    tech = [
        ["Streamlit", "Xây dựng giao diện web và các biểu mẫu tương tác."],
        ["Python", "Xử lý dữ liệu và thực hiện các công thức tính toán."],
        ["Pandas", "Tổng hợp và xử lý bảng dữ liệu."],
        ["Plotly", "Trực quan hóa cơ cấu thu – chi và tiến độ."],
        ["Turso", "Lưu trữ dữ liệu trực tuyến, tương thích với SQLite / libSQL."],
        ["bcrypt", "Băm mật khẩu trước khi lưu vào cơ sở dữ liệu."],
    ]
    st.table(pd.DataFrame(tech, columns=["Công nghệ", "Vai trò trong ứng dụng"]))

    st.markdown("### 7. Gợi ý trình bày với giảng viên")
    st.info("FINANCELIFE là ứng dụng quản lý tài chính cá nhân được xây dựng bằng Streamlit và Python. Người dùng tạo tài khoản, nhập hồ sơ và ghi nhận các khoản thu – chi. Từ dữ liệu đó, hệ thống tổng hợp trên Dashboard, hỗ trợ lập mục tiêu tiết kiệm, quản lý chi phí gia đình hoặc công việc Freelancer và cung cấp các công cụ tính toán. Dữ liệu được lưu trên Turso Cloud và phân tách theo từng tài khoản để người dùng có thể đăng nhập lại và tiếp tục sử dụng.")
    st.caption("Lưu ý khi thuyết trình: phần Phân tích tình hình tài chính hiện dùng công thức và quy tắc lập trình sẵn, không nên giới thiệu đây là mô hình AI tạo sinh.")

# =========================================================
# DASHBOARD
# =========================================================
if page == "🏠 Dashboard":
    heading("Tổng quan tài chính", "Xem nhanh bạn đã ghi nhận bao nhiêu tiền thu vào, chi ra và các mục tiêu đang thực hiện.")
    try:
        tx = db_select("transactions", filters=[("eq", ("user_id", uid))], order=("transaction_date", True))
        # Also include household rows; RLS returns shared rows. Deduplicate by id.
        if hid:
            shared = db_select("transactions", filters=[("eq", ("household_id", hid))], order=("transaction_date", True))
            tx = list({r["id"]: r for r in tx + shared}.values())
        goals = db_select("goals", filters=[("eq", ("user_id", uid))])
        projects = db_select("freelancer_projects", filters=[("eq", ("user_id", uid))])
        income = sum(safe_float(r.get("amount")) for r in tx if r.get("kind") == "income")
        expenses = sum(safe_float(r.get("amount")) for r in tx if r.get("kind") == "expense")
        balance = income - expenses
        metrics([
            ("Tổng tiền đã thu", money(income), "Cộng tất cả giao dịch thu nhập đã lưu."),
            ("Tổng tiền đã chi", money(expenses), "Cộng tất cả giao dịch chi tiêu đã lưu."),
            ("Chênh lệch thu – chi", money(balance), "Tổng tiền thu trừ tổng tiền chi."),
            ("Mục tiêu đang theo dõi", str(len(goals)), "")
        ])
        with st.expander("Cách đọc 4 chỉ số trên"):
            st.write("**Tổng tiền đã thu:** cộng các khoản thu nhập bạn đã ghi nhận.")
            st.write("**Tổng tiền đã chi:** cộng các khoản chi tiêu bạn đã ghi nhận.")
            st.write("**Chênh lệch thu – chi:** lấy tổng thu trừ tổng chi; số dương nghĩa là tiền thu đang lớn hơn tiền chi trong dữ liệu đã nhập.")
            st.write("**Mục tiêu đang theo dõi:** số mục tiêu tiết kiệm bạn đã tạo.")
        col1, col2 = st.columns([1.2, .8])
        with col1:
            if tx:
                tdf = pd.DataFrame(tx)
                tdf["amount"] = pd.to_numeric(tdf["amount"], errors="coerce").fillna(0)
                by_kind = tdf.groupby("kind", as_index=False)["amount"].sum()
                by_kind["kind"] = by_kind["kind"].map({"income":"Thu nhập","expense":"Chi tiêu"}).fillna(by_kind["kind"])
                plot_pie(by_kind, "kind", "amount", "Cơ cấu thu nhập và chi tiêu")
            else:
                st.info("Bạn chưa ghi nhận giao dịch nào. Hãy bắt đầu bằng mục **Ghi nhận thu – chi** ở menu bên trái.")
        with col2:
            st.markdown("#### Công việc Freelancer")
            st.metric("Tổng dự án", len(projects))
            active = len([p for p in projects if p.get("status") not in ("Hoàn thành","Đã hủy")])
            st.metric("Dự án đang thực hiện", active)
            st.markdown("#### Gợi ý nhanh")
            if expenses > income and income > 0:
                st.warning("Chi tiêu đang cao hơn thu nhập đã ghi nhận.")
            elif income > 0:
                st.success("Dòng tiền ghi nhận đang dương.")
            else:
                st.info("Thêm thu nhập và chi tiêu để nhận phân tích.")
        if tx:
            st.markdown("#### Giao dịch gần đây")
            show = pd.DataFrame(tx).sort_values("transaction_date", ascending=False).head(8)
            cols = [c for c in ["transaction_date","title","kind","category","amount"] if c in show.columns]
            st.dataframe(show[cols], use_container_width=True, hide_index=True)
        records = db_select("tool_records", filters=[("eq", ("user_id", uid))], order=("created_at", True), limit=8)
        if records:
            st.markdown("#### Các phép tính đã lưu")
            st.dataframe(pd.DataFrame(records)[["created_at","tool_key","title"]], use_container_width=True, hide_index=True)
    except Exception as e:
        notify_error("Không tải được Dashboard", e)

# =========================================================
# SMART EXPENSE TRACKER
# =========================================================
elif page == "💳 Smart Expense Tracker":
    heading("Ghi nhận thu – chi", "Nhập mỗi khoản tiền bạn nhận được hoặc đã sử dụng. Hệ thống sẽ lưu lại để tổng hợp ở trang Tổng quan.")
    with st.form("transaction_form", clear_on_submit=True):
        c1,c2,c3 = st.columns(3)
        with c1:
            kind = st.selectbox("Loại giao dịch", ["expense","income"], format_func=lambda x: "Chi tiêu" if x=="expense" else "Thu nhập")
            title = st.text_input("Tên giao dịch", placeholder="Ví dụ: Tiền thuê nhà")
        with c2:
            amount = st.number_input("Số tiền (VNĐ)", min_value=0.0, step=50000.0, format="%.0f")
            category = st.selectbox("Danh mục", ["Ăn uống","Nhà ở","Di chuyển","Mua sắm","Giải trí","Sức khỏe","Giáo dục","Lương","Freelance","Đầu tư","Khác"])
        with c3:
            tx_date = st.date_input("Ngày giao dịch", value=date.today())
            scope = st.selectbox("Lưu tại", ["Cá nhân","Không gian gia đình"] if st.session_state.households else ["Cá nhân"])
        note = st.text_area("Ghi chú", height=70)
        receipt = st.file_uploader("Ảnh hóa đơn (tùy chọn, PNG/JPG/WEBP)", type=["png","jpg","jpeg","webp"], key="transaction_receipt")
        submitted = st.form_submit_button("Lưu giao dịch", type="primary", use_container_width=True)
    if submitted:
        if not title.strip() or amount <= 0:
            st.error("Vui lòng nhập tên giao dịch và số tiền lớn hơn 0.")
        else:
            try:
                target_hid = hid if scope == "Không gian gia đình" else None
                receipt_path = upload_private_image(receipt, "receipts") if receipt else None
                insert_owned("transactions", {
                    "title": title.strip(), "kind": kind, "amount": amount,
                    "category": category, "transaction_date": tx_date.isoformat(),
                    "note": note, "receipt_path": receipt_path
                }, target_hid)
                st.success("Đã lưu giao dịch.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được giao dịch", e)
    st.divider()
    try:
        rows = db_select("transactions", filters=[("eq",("user_id",uid))], order=("transaction_date",True))
        if hid:
            rows += db_select("transactions", filters=[("eq",("household_id",hid))], order=("transaction_date",True))
        rows = list({r["id"]:r for r in rows}.values())
        if rows:
            df = pd.DataFrame(rows)
            df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
            f1,f2 = st.columns(2)
            with f1:
                st.metric("Tổng thu", money(df.loc[df.kind=="income","amount"].sum()))
            with f2:
                st.metric("Tổng chi", money(df.loc[df.kind=="expense","amount"].sum()))
            st.dataframe(df[["transaction_date","title","kind","category","amount","note"]], use_container_width=True, hide_index=True)
            ids = {f"{r['transaction_date']} • {r['title']} • {money(r['amount'])}":r["id"] for r in rows}
            selected_tx = st.selectbox("Chọn giao dịch để xóa", ["—"]+list(ids.keys()))
            if selected_tx != "—" and st.button("Xóa giao dịch đã chọn"):
                try:
                    db_delete("transactions", ids[selected_tx])
                    st.success("Đã xóa giao dịch.")
                    st.rerun()
                except Exception as e:
                    notify_error("Không xóa được",e)
        else:
            st.info("Chưa có giao dịch nào.")
    except Exception as e:
        notify_error("Không tải được giao dịch",e)

# =========================================================
# DREAM GOALS
# =========================================================
elif page == "🌈 Dream Goals":
    heading("Mục tiêu tiết kiệm", "Đặt mục tiêu, nhập số tiền đang có và theo dõi số tiền còn cần tích lũy.")
    with st.form("goal_form", clear_on_submit=True):
        c1,c2 = st.columns(2)
        with c1:
            goal_name = st.text_input("Tên mục tiêu", placeholder="Mua căn hộ đầu tiên")
            goal_type = st.selectbox("Loại mục tiêu", ["Mua nhà","Mua xe","Du lịch","Sinh con","Học tập","Quỹ khẩn cấp","Khác"])
            target_amount = st.number_input("Số tiền mục tiêu (VNĐ)", min_value=0.0, step=1000000.0, format="%.0f")
        with c2:
            saved_amount = st.number_input("Số tiền hiện có (VNĐ)", min_value=0.0, step=500000.0, format="%.0f")
            due_date = st.date_input("Ngày mong muốn đạt mục tiêu", value=date.today()+timedelta(days=365))
            goal_image = st.file_uploader("Ảnh truyền cảm hứng (PNG/JPG/WEBP, tối đa 5MB)", type=["png","jpg","jpeg","webp"], key="goal_image")
        goal_note = st.text_area("Ghi chú")
        save_goal = st.form_submit_button("Tạo mục tiêu", type="primary", use_container_width=True)
    if save_goal:
        if not goal_name.strip() or target_amount <= 0:
            st.error("Nhập tên mục tiêu và số tiền mục tiêu hợp lệ.")
        else:
            try:
                path = upload_private_image(goal_image, "goals") if goal_image else None
                insert_owned("goals", {
                    "name":goal_name.strip(),"goal_type":goal_type,"target_amount":target_amount,
                    "saved_amount":saved_amount,"due_date":due_date.isoformat(),
                    "image_path":path,"note":goal_note
                }, hid)
                st.success("Đã tạo mục tiêu.")
                st.rerun()
            except Exception as e:
                notify_error("Không tạo được mục tiêu",e)
    st.divider()
    try:
        goals = db_select("goals", filters=[("eq",("user_id",uid))], order=("created_at",True))
        if hid:
            goals += db_select("goals", filters=[("eq",("household_id",hid))], order=("created_at",True))
        goals = list({g["id"]:g for g in goals}.values())
        if goals:
            cols = st.columns(2)
            for i,g in enumerate(goals):
                with cols[i%2]:
                    with st.container(border=True):
                        if g.get("image_path"):
                            image_preview(g["image_path"], 300)
                        st.markdown(f"### {g['name']}")
                        st.caption(f"{g.get('goal_type','Mục tiêu')} • Hạn: {g.get('due_date','Chưa đặt')}")
                        target = safe_float(g.get("target_amount"))
                        saved = safe_float(g.get("saved_amount"))
                        progress = min(saved/target,1) if target else 0
                        st.progress(progress)
                        st.write(f"**{money(saved)} / {money(target)}** ({progress:.1%})")
                        with st.form(f"update_goal_{g['id']}"):
                            new_saved = st.number_input("Cập nhật số tiền đã có", min_value=0.0, value=saved, step=500000.0, key=f"goal_saved_{g['id']}")
                            if st.form_submit_button("Cập nhật tiến độ"):
                                db_update("goals",g["id"],{"saved_amount":new_saved})
                                st.rerun()
                        if st.button("Xóa mục tiêu", key=f"del_goal_{g['id']}"):
                            db_delete("goals",g["id"])
                            st.rerun()
        else:
            st.info("Bạn chưa tạo mục tiêu nào.")
    except Exception as e:
        notify_error("Không tải được mục tiêu",e)

# =========================================================
# COUPLE FINANCE
# =========================================================
elif page == "❤️ Couple Finance":
    heading("Tài chính gia đình và cặp đôi", "Tạo không gian chung để các thành viên cùng theo dõi những khoản chi của gia đình.")
    st.markdown("#### Không gian gia đình")
    with st.form("household_create"):
        new_name = st.text_input("Tên không gian", placeholder="Gia đình An & Bình")
        create_h = st.form_submit_button("Tạo không gian chung", type="primary")
    if create_h and new_name.strip():
        try:
            code = secrets.token_urlsafe(9)
            household_id = str(uuid.uuid4())
            db_insert("households", {"id":household_id,"name":new_name.strip(),"owner_id":uid,"invite_code":code})
            db_insert("household_members", {"household_id":household_id,"user_id":uid,"role":"owner"})
            st.success(f"Đã tạo không gian. Mã mời: {code}")
            st.session_state.active_household_id = household_id
            st.rerun()
        except Exception as e:
            notify_error("Không tạo được không gian",e)
    with st.form("household_join"):
        invite_code = st.text_input("Nhập mã mời từ người còn lại")
        join_h = st.form_submit_button("Tham gia không gian")
    if join_h and invite_code.strip():
        try:
            join_household_by_code(invite_code.strip(), uid)
            st.success("Đã tham gia không gian chung.")
            st.rerun()
        except Exception as e:
            notify_error("Không thể tham gia. Kiểm tra mã mời",e)
    if st.session_state.households:
        st.markdown("#### Không gian bạn đang tham gia")
        for h in st.session_state.households:
            with st.container(border=True):
                st.markdown(f"**🏡 {h['name']}**")
                st.caption(f"Vai trò: {h.get('role','member')}")
                if h.get("role") == "owner":
                    st.code(h.get("invite_code",""), language="text")
                if st.button("Chọn không gian này",key=f"choose_h_{h['id']}"):
                    st.session_state.active_household_id = h["id"]
                    st.rerun()
    st.divider()
    st.markdown("#### Chi phí chung")
    if not hid:
        st.info("Chọn một không gian gia đình ở thanh bên hoặc tạo/tham gia bằng mã mời.")
    else:
        with st.form("shared_expense_form", clear_on_submit=True):
            title = st.text_input("Khoản chi chung", placeholder="Tiền thuê nhà")
            amount = st.number_input("Số tiền (VNĐ)", min_value=0.0, step=100000.0)
            payer = st.text_input("Người thanh toán", placeholder="Tên người đã trả")
            category = st.selectbox("Danh mục",["Nhà ở","Ăn uống","Điện nước","Di chuyển","Con cái","Giải trí","Khác"])
            day = st.date_input("Ngày",value=date.today())
            add_shared = st.form_submit_button("Thêm khoản chi",type="primary")
        if add_shared:
            try:
                insert_owned("shared_expenses",{"title":title,"amount":amount,"payer":payer,"category":category,"expense_date":day.isoformat()},hid)
                st.success("Đã thêm chi phí chung.")
                st.rerun()
            except Exception as e:
                notify_error("Không thêm được",e)
        try:
            expenses = db_select("shared_expenses",filters=[("eq",("household_id",hid))],order=("expense_date",True))
            if expenses:
                d = pd.DataFrame(expenses)
                d["amount"] = pd.to_numeric(d["amount"],errors="coerce").fillna(0)
                metrics([("Tổng chi phí chung",money(d.amount.sum()),""),("Số khoản chi",str(len(d)),"")])
                st.dataframe(d[["expense_date","title","category","payer","amount"]],use_container_width=True,hide_index=True)
                plot_pie(d,"category","amount","Cơ cấu chi phí gia đình")
            else:
                st.info("Chưa có chi phí chung.")
        except Exception as e:
            notify_error("Không tải được chi phí chung",e)

# =========================================================
# FREELANCER WORKSPACE
# =========================================================
elif page == "💼 Freelancer Workspace":
    heading("Quản lý công việc Freelancer", "Lưu thông tin khách hàng, theo dõi dự án, giá trị hợp đồng và số tiền đã nhận.")
    tab1,tab2 = st.tabs(["Khách hàng","Dự án"])
    with tab1:
        with st.form("client_form",clear_on_submit=True):
            name = st.text_input("Tên khách hàng / doanh nghiệp")
            contact = st.text_input("Email / số điện thoại")
            note = st.text_area("Ghi chú khách hàng")
            add_client = st.form_submit_button("Lưu khách hàng",type="primary")
        if add_client:
            try:
                insert_owned("freelancer_clients",{"name":name,"contact":contact,"note":note},hid)
                st.success("Đã lưu khách hàng.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được khách hàng",e)
        clients = db_select("freelancer_clients",filters=[("eq",("user_id",uid))],order=("created_at",True))
        if hid:
            clients += db_select("freelancer_clients",filters=[("eq",("household_id",hid))])
        clients = list({r["id"]:r for r in clients}.values())
        if clients:
            st.dataframe(pd.DataFrame(clients)[["name","contact","note"]],use_container_width=True,hide_index=True)
    with tab2:
        client_options = {"Chưa gắn khách hàng":None}
        for c in clients:
            client_options[c["name"]] = c["id"]
        with st.form("project_form",clear_on_submit=True):
            project_name = st.text_input("Tên dự án")
            client_name = st.selectbox("Khách hàng",list(client_options.keys()))
            value = st.number_input("Giá trị dự án (VNĐ)",min_value=0.0,step=500000.0)
            paid = st.number_input("Đã nhận (VNĐ)",min_value=0.0,step=500000.0)
            deadline = st.date_input("Deadline",value=date.today()+timedelta(days=14))
            status = st.selectbox("Trạng thái",["Mới","Đang thực hiện","Chờ thanh toán","Hoàn thành","Đã hủy"])
            add_project = st.form_submit_button("Lưu dự án",type="primary")
        if add_project:
            try:
                insert_owned("freelancer_projects",{
                    "name":project_name,"client_id":client_options[client_name],
                    "project_value":value,"paid_amount":paid,
                    "deadline":deadline.isoformat(),"status":status
                },hid)
                st.success("Đã lưu dự án.")
                st.rerun()
            except Exception as e:
                notify_error("Không lưu được dự án",e)
        projects = db_select("freelancer_projects",filters=[("eq",("user_id",uid))],order=("created_at",True))
        if hid:
            projects += db_select("freelancer_projects",filters=[("eq",("household_id",hid))])
        projects = list({r["id"]:r for r in projects}.values())
        if projects:
            d = pd.DataFrame(projects)
            d["remaining"] = d.apply(lambda r:max(0,safe_float(r.get("project_value"))-safe_float(r.get("paid_amount"))),axis=1)
            metrics([("Tổng giá trị dự án",money(d.project_value.sum()),""),("Còn phải thu",money(d.remaining.sum()),"")])
            st.dataframe(d[["name","project_value","paid_amount","remaining","deadline","status"]],use_container_width=True,hide_index=True)

# =========================================================
# FINANCIAL CALENDAR
# =========================================================
elif page == "📅 Financial Calendar":
    heading("Lịch tài chính", "Ghi lại ngày cần thanh toán, ngày nhận tiền, ngày nộp thuế và các mốc quan trọng.")
    with st.form("calendar_form",clear_on_submit=True):
        title = st.text_input("Tên sự kiện",placeholder="Thanh toán tiền thuê nhà")
        due = st.date_input("Ngày đến hạn",value=date.today()+timedelta(days=7))
        category = st.selectbox("Loại",["Thanh toán","Nhận thu nhập","Nộp thuế","Bảo hiểm","Mục tiêu","Khác"])
        amount = st.number_input("Số tiền liên quan (VNĐ)",min_value=0.0,step=100000.0)
        note = st.text_area("Ghi chú")
        add_event = st.form_submit_button("Thêm sự kiện",type="primary")
    if add_event:
        try:
            insert_owned("calendar_events",{"title":title,"event_date":due.isoformat(),"category":category,"amount":amount,"note":note},hid)
            st.success("Đã thêm sự kiện.")
            st.rerun()
        except Exception as e:
            notify_error("Không thêm được sự kiện",e)
    try:
        events = db_select("calendar_events",filters=[("eq",("user_id",uid))],order=("event_date",True))
        if hid:
            events += db_select("calendar_events",filters=[("eq",("household_id",hid))],order=("event_date",True))
        events = list({r["id"]:r for r in events}.values())
        if events:
            today = date.today()
            for ev in events:
                due_date = date.fromisoformat(ev["event_date"])
                days = (due_date-today).days
                if 0 <= days <= 7:
                    st.warning(f"⏰ {ev['title']} — còn {days} ngày ({due_date:%d/%m/%Y})")
            st.dataframe(pd.DataFrame(events)[["event_date","title","category","amount","note"]],use_container_width=True,hide_index=True)
        else:
            st.info("Chưa có sự kiện nào.")
    except Exception as e:
        notify_error("Không tải được lịch",e)

# =========================================================
# SAVING CHALLENGE
# =========================================================
elif page == "🏆 Saving Challenge":
    heading("Thử thách tiết kiệm", "Đặt một mục tiêu tiết kiệm trong khoảng thời gian cụ thể và cập nhật số tiền đã dành dụm.")
    with st.form("challenge_form",clear_on_submit=True):
        title = st.text_input("Tên thử thách",placeholder="Tiết kiệm 5 triệu trong 30 ngày")
        target = st.number_input("Mục tiêu tiết kiệm (VNĐ)",min_value=0.0,step=100000.0)
        start = st.date_input("Ngày bắt đầu",value=date.today())
        end = st.date_input("Ngày kết thúc",value=date.today()+timedelta(days=30))
        add = st.form_submit_button("Tạo thử thách",type="primary")
    if add:
        try:
            insert_owned("saving_challenges",{"name":title,"target_amount":target,"saved_amount":0,"start_date":start.isoformat(),"end_date":end.isoformat(),"status":"Đang tham gia"},hid)
            st.success("Đã tạo thử thách.")
            st.rerun()
        except Exception as e:
            notify_error("Không tạo được thử thách",e)
    try:
        challenges = db_select("saving_challenges",filters=[("eq",("user_id",uid))],order=("created_at",True))
        if hid:
            challenges += db_select("saving_challenges",filters=[("eq",("household_id",hid))])
        challenges = list({r["id"]:r for r in challenges}.values())
        for ch in challenges:
            with st.container(border=True):
                target = safe_float(ch["target_amount"])
                saved = safe_float(ch["saved_amount"])
                progress = min(saved/target,1) if target else 0
                st.markdown(f"### 🏅 {ch['name']}")
                st.progress(progress)
                st.write(f"{money(saved)} / {money(target)} — {progress:.1%}")
                with st.form(f"challenge_update_{ch['id']}"):
                    add_amount = st.number_input("Số tiền tiết kiệm thêm (VNĐ)",min_value=0.0,step=50000.0,key=f"challenge_amt_{ch['id']}")
                    if st.form_submit_button("Ghi nhận tiết kiệm"):
                        db_update("saving_challenges",ch["id"],{"saved_amount":saved+add_amount})
                        st.rerun()
    except Exception as e:
        notify_error("Không tải được thử thách",e)

# =========================================================
# AI FINANCIAL ASSISTANT - RULE-BASED, NO API CLAIM
# =========================================================
elif page == "🤖 AI Financial Assistant":
    heading("Phân tích tình hình tài chính", "Sử dụng thông tin hồ sơ và các giao dịch bạn đã nhập để tính toán một số chỉ số và đưa ra gợi ý cơ bản.")
    st.info("Cách hoạt động: hệ thống áp dụng công thức và ngưỡng phân tích đã lập trình sẵn trên dữ liệu của bạn. Đây là phân tích theo quy tắc, không phải chatbot AI tạo sinh.")
    try:
        profile_rows = db_select("profiles", filters=[("eq",("user_id",uid))], limit=1)
        profile = profile_rows[0] if profile_rows else {}
        required_profile = ["occupation","income_source","monthly_income","fixed_expenses",
                            "monthly_debt_payment","debt_balance","savings_balance",
                            "emergency_fund","dependents","risk_profile","financial_priority"]
        missing = [x for x in required_profile if profile.get(x) is None or profile.get(x) == ""]
        if missing:
            st.warning("Hồ sơ tài chính chưa đầy đủ. Hãy vào **Hồ sơ tài chính cá nhân** để bổ sung thông tin; phân tích hiện tại có thể chưa chính xác.")
        rows = db_select("transactions", filters=[("eq",("user_id",uid))], order=("transaction_date",True), limit=1000)
        # Include only transactions belonging to the active household, not other households.
        if hid:
            rows += db_select("transactions", filters=[("eq",("household_id",hid))], order=("transaction_date",True), limit=1000)
        rows = list({r["id"]:r for r in rows}.values())
        d = pd.DataFrame(rows)
        if not d.empty:
            d["amount"] = pd.to_numeric(d["amount"],errors="coerce").fillna(0)
            d["transaction_date"] = pd.to_datetime(d["transaction_date"],errors="coerce")
            cutoff = pd.Timestamp.today().normalize() - pd.Timedelta(days=90)
            recent = d[d["transaction_date"] >= cutoff]
            monthly_income_tx = recent.loc[recent.kind=="income","amount"].sum()/3
            monthly_expense_tx = recent.loc[recent.kind=="expense","amount"].sum()/3
            category_df = recent[recent.kind=="expense"].groupby("category",as_index=False).amount.sum()
            category_df["monthly_avg"] = category_df["amount"]/3
            category_df = category_df.sort_values("monthly_avg",ascending=False)
        else:
            monthly_income_tx = monthly_expense_tx = 0
            category_df = pd.DataFrame(columns=["category","amount","monthly_avg"])

        declared_income = safe_float(profile.get("monthly_income"))
        monthly_income = monthly_income_tx if monthly_income_tx > 0 else declared_income
        monthly_expense = monthly_expense_tx if monthly_expense_tx > 0 else safe_float(profile.get("fixed_expenses"))
        fixed_cost = safe_float(profile.get("fixed_expenses"))
        debt_payment = safe_float(profile.get("monthly_debt_payment"))
        debt_balance = safe_float(profile.get("debt_balance"))
        savings = safe_float(profile.get("savings_balance"))
        emergency = safe_float(profile.get("emergency_fund"))
        dependents = int(safe_float(profile.get("dependents")))
        monthly_surplus = monthly_income - max(monthly_expense, fixed_cost) - debt_payment
        expense_ratio = (monthly_expense + debt_payment)/monthly_income if monthly_income else None
        emergency_months = emergency/max(monthly_expense+debt_payment,1)
        savings_rate = monthly_surplus/monthly_income if monthly_income else None

        st.markdown("### Chân dung tài chính của bạn")
        c1,c2,c3 = st.columns(3)
        c1.metric("Thu nhập/tháng",money(monthly_income), "Ưu tiên dữ liệu giao dịch 90 ngày; nếu chưa có thì dùng hồ sơ")
        c2.metric("Chi phí + trả nợ/tháng",money(monthly_expense+debt_payment))
        c3.metric("Thặng dư ước tính/tháng",money(monthly_surplus))
        c1,c2,c3 = st.columns(3)
        c1.metric("Tài sản tiết kiệm khai báo",money(savings))
        c2.metric("Nợ còn lại khai báo",money(debt_balance))
        c3.metric("Quỹ dự phòng",f"{emergency_months:.1f} tháng")
        st.caption(f"Nghề nghiệp: {profile.get('occupation','Chưa khai báo')} • Nguồn thu: {profile.get('income_source','Chưa khai báo')} • Người phụ thuộc: {dependents} • Khẩu vị rủi ro: {profile.get('risk_profile','Chưa khai báo')}")

        st.markdown("### Phân tích riêng cho bạn")
        findings=[]
        if not monthly_income:
            findings.append(("error","Chưa đủ dữ liệu thu nhập","Hãy khai báo thu nhập trung bình hoặc nhập các giao dịch thu nhập trong 90 ngày."))
        if expense_ratio is not None:
            if expense_ratio >= .9:
                findings.append(("error","Áp lực dòng tiền cao",f"Chi phí và trả nợ chiếm {expense_ratio:.1%} thu nhập. Ưu tiên giảm khoản chi linh hoạt và tránh phát sinh nợ mới."))
            elif expense_ratio >= .7:
                findings.append(("warning","Biên an toàn dòng tiền mỏng",f"Bạn đang dùng {expense_ratio:.1%} thu nhập cho chi phí và trả nợ. Nên đặt trần chi tiêu linh hoạt."))
            else:
                findings.append(("success","Dòng tiền còn dư địa",f"Chi phí và trả nợ chiếm {expense_ratio:.1%} thu nhập. Có thể phân bổ phần dư cho dự phòng và mục tiêu."))
        if emergency_months < 1:
            findings.append(("error","Quỹ khẩn cấp thấp",f"Quỹ hiện tại chỉ tương đương {emergency_months:.1f} tháng chi phí. Ưu tiên tích lũy trước khi tăng rủi ro đầu tư."))
        elif emergency_months < 3:
            findings.append(("warning","Cần củng cố quỹ dự phòng",f"Bạn có khoảng {emergency_months:.1f} tháng chi phí dự phòng; mục tiêu tham khảo tiếp theo là 3–6 tháng, tùy độ ổn định thu nhập."))
        else:
            findings.append(("success","Quỹ dự phòng tương đối tốt",f"Quỹ hiện tương đương {emergency_months:.1f} tháng chi phí."))
        if debt_balance > 0 and monthly_income:
            debt_ratio=debt_payment/monthly_income
            if debt_ratio > .35:
                findings.append(("warning","Nghĩa vụ trả nợ đáng chú ý",f"Khoản trả nợ hàng tháng chiếm {debt_ratio:.1%} thu nhập. Kiểm tra lãi suất và lịch trả nợ trước khi tăng tiết kiệm dài hạn."))
            else:
                findings.append(("info","Theo dõi dư nợ",f"Dư nợ khai báo {money(debt_balance)}, khoản trả hàng tháng {money(debt_payment)}."))
        if dependents >= 2:
            findings.append(("info","Nghĩa vụ gia đình",f"Bạn có {dependents} người phụ thuộc. Nên tính chi phí thiết yếu và bảo hiểm gia đình trước khi xác định ngân sách tự do."))
        priority=profile.get("financial_priority","")
        if priority:
            findings.append(("info","Ưu tiên tài chính đã chọn",f"Mục tiêu ưu tiên hiện tại: {priority}. Nên dành khoản tiết kiệm tự động ngay khi nhận thu nhập cho mục tiêu này."))
        for level,title,msg in findings:
            getattr(st,level if level in ("error","warning","success","info") else "info")(f"**{title}:** {msg}")

        if not category_df.empty:
            st.markdown("### Danh mục chi tiêu nổi bật trong 90 ngày")
            top=category_df.iloc[0]
            st.write(f"Danh mục cao nhất là **{top['category']}**, trung bình khoảng **{money(top['monthly_avg'])}/tháng**.")
            plot_pie(category_df,"category","amount","Cơ cấu chi tiêu 90 ngày")
        else:
            st.info("Chưa có đủ giao dịch chi tiêu trong 90 ngày để phân tích danh mục.")

        st.markdown("### Kế hoạch hành động gợi ý")
        if monthly_surplus <= 0:
            st.write("1. Ghi nhận đầy đủ mọi khoản thu và chi trong 30 ngày. 2. Tách chi phí bắt buộc khỏi chi tiêu linh hoạt. 3. Ưu tiên xử lý khoản nợ lãi cao và tránh vay mới.")
        elif emergency_months < 3:
            st.write(f"1. Thử dành khoảng {money(max(0,monthly_surplus)*0.7)} mỗi tháng cho quỹ dự phòng. 2. Duy trì phần còn lại cho các mục tiêu ngắn hạn. 3. Đánh giá lại sau 3 tháng.")
        else:
            st.write(f"1. Có thể phân bổ khoảng {money(monthly_surplus*0.5)} mỗi tháng cho mục tiêu ưu tiên. 2. Duy trì quỹ dự phòng. 3. Chỉ cân nhắc đầu tư theo thời hạn và khẩu vị rủi ro đã khai báo.")
        question = st.text_area("Bạn muốn phân tích sâu vấn đề nào?",placeholder="Ví dụ: Với thu nhập và khoản nợ hiện tại, tôi nên phân bổ ngân sách tháng tới thế nào?")
        if st.button("Lưu phân tích tài chính này", type="primary"):
            try:
                save_tool_record(
                    "ai_financial_analysis",
                    f"Phân tích tài chính {date.today().strftime('%d/%m/%Y')}",
                    {
                        "question": question,
                        "monthly_income": float(monthly_income),
                        "monthly_expense": float(monthly_expense),
                        "debt_payment": float(debt_payment),
                        "debt_balance": float(debt_balance),
                        "savings_balance": float(savings),
                        "emergency_fund": float(emergency),
                        "emergency_months": float(emergency_months),
                        "monthly_surplus": float(monthly_surplus),
                        "expense_ratio": float(expense_ratio) if expense_ratio is not None else None,
                        "dependents": int(dependents),
                        "financial_priority": priority,
                        "findings": [{"level": level, "title": title, "detail": msg} for level, title, msg in findings],
                    },
                    hid
                )
                st.success("Đã lưu bản phân tích vào lịch sử tài khoản của bạn.")
            except Exception as e:
                notify_error("Không lưu được phân tích", e)

        st.markdown("### Lịch sử phân tích đã lưu")
        saved_analyses = db_select(
            "tool_records",
            filters=[("eq", ("tool_key", "ai_financial_analysis"))],
            order=("created_at", True),
            limit=10
        )
        if saved_analyses:
            for saved in saved_analyses:
                with st.expander(f"{saved.get('title', 'Phân tích')} • {saved.get('created_at', '')}"):
                    payload = saved.get("payload") or {}
                    st.write(payload.get("question") or "Không có câu hỏi bổ sung.")
                    st.write(
                        f"Thu nhập: {money(payload.get('monthly_income'))} • "
                        f"Chi phí: {money(payload.get('monthly_expense'))} • "
                        f"Thặng dư: {money(payload.get('monthly_surplus'))}"
                    )
                    for item in payload.get("findings", []):
                        st.write(f"**{item.get('title', '')}:** {item.get('detail', '')}")
        else:
            st.caption("Bạn chưa lưu bản phân tích nào.")
        st.caption("Đây là kết quả tính toán tham khảo từ dữ liệu bạn khai báo và giao dịch đã nhập; không thay thế tư vấn đầu tư, thuế hoặc tín dụng chuyên nghiệp.")
    except Exception as e:
        notify_error("Không phân tích được hồ sơ tài chính",e)

# =========================================================
# ORIGINAL 7 FINANCIAL TOOLS
# =========================================================
elif page == "— 7 CÔNG CỤ TÀI CHÍNH —":
    heading("7 công cụ tính toán tài chính", "Nhập các thông tin cần thiết để nhận kết quả tham khảo. Bạn có thể lưu kết quả vào lịch sử tài khoản.")
    st.info("Chọn nhóm **Phân tích và tính toán** ở menu bên trái, sau đó chọn một trong bảy công cụ. Mỗi công cụ có phần giải thích đầu trang để bạn biết cần nhập gì và đọc kết quả như thế nào.")

elif page == "⏱️ Rate Calculator":
    heading("Tính giá dịch vụ Freelancer", "Ước tính mức giá theo giờ và báo giá dự án dựa trên thu nhập mong muốn, chi phí và thời gian làm việc.")
    st.info("Cách hiểu: hệ thống ước tính doanh thu cần có để đạt thu nhập mong muốn sau chi phí và thuế, sau đó chia cho số giờ có thể tính phí.")
    c1,c2 = st.columns(2)
    with c1:
        target = st.number_input("Thu nhập mong muốn/tháng (VNĐ)",min_value=0.0,value=25000000.0,step=500000.0)
        fixed = st.number_input("Chi phí cố định/tháng (VNĐ)",min_value=0.0,value=3000000.0,step=100000.0)
        tax = st.slider("Tỷ lệ thuế dự kiến (%)",0,40,10)/100
    with c2:
        off = st.number_input("Ngày nghỉ/năm (gồm cuối tuần)",0,300,104)
        hours = st.number_input("Giờ làm/ngày",1.0,16.0,6.0)
        billable = st.slider("Tỷ lệ giờ tính phí (%)",10,100,65)/100
    available = max(1,((365-off)/12)*hours*billable)
    monthly_revenue = (target+fixed)/max(1-tax,.01)
    hourly = monthly_revenue/available
    metrics([("Doanh thu cần đạt",money(monthly_revenue),""),("Giá tối thiểu/giờ",money(hourly),""),("Giá tối thiểu/ngày",money(hourly*hours),"")])
    proj_hours = st.number_input("Số giờ dự án",1,5000,20)
    extra = st.slider("Dự phòng phát sinh (%)",0,100,15)
    suggested_quote = hourly*proj_hours*(1+extra/100)
    st.metric("Báo giá đề xuất",money(suggested_quote))
    if st.button("Lưu kết quả tính giá", key="save_rate_tool"):
        try:
            save_tool_record("rate_calculator","Tính giá Freelancer",{
                "target_income":target,"fixed_cost":fixed,"tax_rate":tax,
                "days_off":off,"hours_per_day":hours,"billable_ratio":billable,
                "hourly_rate":hourly,"daily_rate":hourly*hours,
                "project_hours":proj_hours,"suggested_quote":suggested_quote
            },hid)
            st.success("Đã lưu kết quả.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "🧾 Thuế TNCN Freelancer":
    heading("Ước tính thuế thu nhập cá nhân", "Nhập doanh thu và các giả định của bạn để ước tính số thuế. Kết quả chỉ dùng để tham khảo.")
    st.info("Cách hiểu: nhập doanh thu, khoản giảm trừ, bảo hiểm và thuế suất giả định. Công cụ tính thu nhập tính thuế rồi ước tính số thuế tương ứng; cần đối chiếu quy định hiện hành cho trường hợp thực tế.")
    st.warning("Giả định khấu trừ tại nguồn theo ngưỡng và tỷ lệ do bạn nhập; không thay thế quyết toán thuế.")
    contracts = st.data_editor(pd.DataFrame([
        {"Hợp đồng":"Dự án A","Doanh thu":12000000,"Ngưỡng khấu trừ":2000000,"Tỷ lệ (%)":10},
        {"Hợp đồng":"Dự án B","Doanh thu":8000000,"Ngưỡng khấu trừ":2000000,"Tỷ lệ (%)":10}
    ]),num_rows="dynamic",use_container_width=True,key="tax_contracts_tool")
    gross=0; withheld=0
    for _,r in contracts.iterrows():
        amount=safe_float(r.get("Doanh thu")); threshold=safe_float(r.get("Ngưỡng khấu trừ")); rate=safe_float(r.get("Tỷ lệ (%)"))/100
        gross+=amount
        if amount>=threshold and amount>0: withheld+=amount*rate
    a,b=st.columns(2)
    with a:
        deps=st.number_input("Số người phụ thuộc",0,20,0)
        self_d=st.number_input("Giảm trừ bản thân/tháng",min_value=0.0,value=11000000.0,step=500000.0)
        dep_d=st.number_input("Giảm trừ/người phụ thuộc/tháng",min_value=0.0,value=4400000.0,step=100000.0)
    with b:
        months=st.number_input("Số tháng có thu nhập",1,12,12)
        insurance=st.number_input("Bảo hiểm tự đóng/năm",min_value=0.0,value=0.0,step=100000.0)
        rate=st.slider("Thuế suất hiệu dụng (%)",0,35,10)/100
    taxable=max(0,gross-self_d*months-dep_d*deps*months-insurance)
    tax_due=taxable*rate
    metrics([("Doanh thu",money(gross),""),("Đã khấu trừ",money(withheld),""),("Thuế ước tính",money(tax_due),"")])
    diff=tax_due-withheld
    if diff>0: st.error(f"Ước tính cần nộp thêm: {money(diff)}")
    elif diff<0: st.success(f"Ước tính có thể được hoàn/đối trừ: {money(-diff)}")
    else: st.info("Thuế ước tính bằng số đã khấu trừ.")
    if st.button("Lưu kết quả ước tính thuế",key="save_tax_tool"):
        try:
            save_tool_record("pit_estimator",f"Ước tính thuế {date.today().year}",{
                "gross_income":gross,"withheld_tax":withheld,"taxable_income":taxable,
                "estimated_tax":tax_due,"additional_or_refund":diff
            },hid)
            st.success("Đã lưu kết quả thuế.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "🫙 Chia dòng tiền":
    heading("Phân bổ khoản thu nhập", "Chia số tiền vừa nhận thành các quỹ như sinh hoạt, thuế, tiết kiệm và tái đầu tư.")
    st.info("Cách dùng: nhập số tiền vừa nhận, chọn chia theo tỷ lệ phần trăm hoặc số tiền cụ thể. Tổng phần đã phân bổ không nên vượt quá khoản tiền nhận được.")
    income=st.number_input("Khoản tiền vừa nhận (VNĐ)",min_value=0.0,value=35000000.0,step=500000.0)
    labels=["Quỹ thuế","Quỹ tháng thấp","Sinh hoạt","Tái đầu tư","Tiết kiệm"]
    mode=st.radio("Phân bổ theo",["Tỷ lệ (%)","Số tiền"],horizontal=True)
    if mode=="Tỷ lệ (%)":
        defaults=[10,25,40,15,10]; cols=st.columns(5); vals=[]
        for i,(col,label,default) in enumerate(zip(cols,labels,defaults)):
            with col: vals.append(st.number_input(label+" (%)",0.0,100.0,float(default),1.0,key=f"income_split_{i}"))
        amounts=[income*x/100 for x in vals]
        if sum(vals)>100: st.error("Tổng tỷ lệ vượt 100%.")
    else:
        cols=st.columns(5); amounts=[]
        for i,(col,label) in enumerate(zip(cols,labels)):
            with col:
                amounts.append(st.number_input(label+" (VNĐ)",min_value=0.0,value=0.0,step=100000.0,key=f"income_amt_{i}"))
    df=pd.DataFrame({"Quỹ":labels,"Số tiền":amounts})
    metrics([("Tổng nhận",money(income),""),("Đã phân bổ",money(sum(amounts)),""),("Còn lại",money(income-sum(amounts)),"")])
    st.dataframe(df,use_container_width=True,hide_index=True)
    plot_pie(df,"Quỹ","Số tiền","Cơ cấu phân bổ")
    if st.button("Lưu phương án phân bổ",key="save_split_tool"):
        try:
            save_tool_record("income_split","Phân bổ dòng tiền",{
                "received_amount":income,
                "allocations":dict(zip(labels,[float(x) for x in amounts]))
            },hid)
            st.success("Đã lưu phương án phân bổ.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "📄 Báo giá & Invoice":
    heading("Lập báo giá cho khách hàng", "Nhập hạng mục, số lượng và đơn giá để tính tổng tiền cần báo cho khách hàng.")
    st.info("Cách dùng: điền thông tin người bán và khách hàng, cập nhật từng hạng mục. Hệ thống tính thành tiền, VAT và tổng thanh toán.")
    a,b=st.columns(2)
    with a:
        provider=st.text_input("Tên cá nhân / đơn vị cung cấp dịch vụ","Tên studio của bạn")
        customer=st.text_input("Khách hàng")
        contact=st.text_input("Thông tin liên hệ")
    with b:
        code=st.text_input("Mã báo giá",f"QT-{date.today():%Y%m%d}")
        bank=st.text_input("Thông tin chuyển khoản")
        vat=st.number_input("VAT (%)",0.0,30.0,0.0,.5)
    items=st.data_editor(pd.DataFrame([
        {"Hạng mục":"Thiết kế bộ nhận diện","Số lượng":1,"Đơn giá":5000000},
        {"Hạng mục":"Thiết kế ấn phẩm","Số lượng":3,"Đơn giá":800000}
    ]),num_rows="dynamic",use_container_width=True,key="quote_items_tool")
    items["Số lượng"]=pd.to_numeric(items["Số lượng"],errors="coerce").fillna(0)
    items["Đơn giá"]=pd.to_numeric(items["Đơn giá"],errors="coerce").fillna(0)
    items["Thành tiền"]=items["Số lượng"]*items["Đơn giá"]
    subtotal=items["Thành tiền"].sum(); vat_amt=subtotal*vat/100
    st.markdown(f"**{provider}**  \nKhách hàng: {customer}  \nLiên hệ: {contact}  \nMã: {code}  \nChuyển khoản: {bank}")
    st.dataframe(items,use_container_width=True,hide_index=True)
    metrics([("Tạm tính",money(subtotal),""),("VAT",money(vat_amt),""),("Tổng thanh toán",money(subtotal+vat_amt),"")])
    if st.button("Lưu báo giá vào lịch sử",key="save_quote_tool"):
        try:
            save_tool_record("quote",code,{
                "provider":provider,"customer":customer,"contact":contact,"bank":bank,
                "items":items.to_dict(orient="records"),"vat_percent":vat,
                "subtotal":float(subtotal),"vat_amount":float(vat_amt),
                "total":float(subtotal+vat_amt)
            },hid)
            st.success("Đã lưu báo giá.")
        except Exception as e: notify_error("Không lưu được báo giá",e)

elif page == "⚖️ Fair Split Calculator":
    heading("Chia chi phí theo thu nhập", "Tính phần đóng góp của mỗi người dựa trên tỷ trọng thu nhập của từng người.")
    st.info("Nguyên tắc: người có thu nhập chiếm tỷ lệ cao hơn sẽ đóng góp tỷ lệ chi phí chung cao hơn. Ví dụ thu nhập A chiếm 2/3 tổng thu nhập thì A chịu 2/3 khoản chi.")
    a,b=st.columns(2)
    with a:
        name_a=st.text_input("Người A","Người A"); inc_a=st.number_input("Thu nhập A",min_value=0.0,value=20000000.0,step=500000.0)
    with b:
        name_b=st.text_input("Người B","Người B"); inc_b=st.number_input("Thu nhập B",min_value=0.0,value=10000000.0,step=500000.0)
    costs=st.data_editor(pd.DataFrame([
        {"Khoản chi":"Tiền nhà","Số tiền":8000000},
        {"Khoản chi":"Điện nước","Số tiền":1500000},
        {"Khoản chi":"Ăn uống","Số tiền":5000000},
        {"Khoản chi":"Giải trí","Số tiền":2000000}
    ]),num_rows="dynamic",use_container_width=True,key="fair_costs_tool")
    total=pd.to_numeric(costs["Số tiền"],errors="coerce").fillna(0).sum()
    denom=inc_a+inc_b; ra=inc_a/denom if denom else 0; rb=inc_b/denom if denom else 0
    df=pd.DataFrame([{"Người":name_a,"Tỷ lệ":ra,"Cần đóng":total*ra},{"Người":name_b,"Tỷ lệ":rb,"Cần đóng":total*rb}])
    metrics([(f"{name_a} đóng",money(total*ra),f"{ra:.1%}"),(f"{name_b} đóng",money(total*rb),f"{rb:.1%}"),("Tổng chi phí",money(total),"")])
    st.dataframe(df,use_container_width=True,hide_index=True)
    plot_pie(df,"Người","Cần đóng","Tỷ lệ đóng góp")
    if st.button("Lưu phương án chia chi phí",key="save_fair_tool"):
        try:
            save_tool_record("fair_split","Chia chi phí công bằng",{
                "person_a":name_a,"income_a":inc_a,"person_b":name_b,"income_b":inc_b,
                "total_shared_expenses":float(total),"contribution_a":float(total*ra),
                "contribution_b":float(total*rb)
            },hid)
            st.success("Đã lưu phương án.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "🎯 Wedding / Baby Budget":
    heading("Dự trù ngân sách cưới hoặc sinh con", "Liệt kê các khoản dự kiến, cộng thêm phần dự phòng và xem tổng ngân sách cần chuẩn bị.")
    st.info("Cách dùng: chọn kế hoạch, sửa các khoản chi theo dự kiến thực tế và đặt tỷ lệ dự phòng. Kết quả là ngân sách tham khảo cần chuẩn bị.")
    plan=st.radio("Kế hoạch",["Đám cưới","Sinh con"],horizontal=True)
    if plan=="Đám cưới":
        defaults=[("Nhà hàng",50000000),("Bàn phát sinh",8000000),("Trang phục",12000000),("Ảnh và video",10000000),("Trang trí",12000000),("Thiệp và quà",5000000),("Lễ gia tiên",10000000),("Dự phòng",15000000)]
    else:
        defaults=[("Khám thai",8000000),("Xét nghiệm",5000000),("Dinh dưỡng",3000000),("Chi phí sinh",25000000),("Phòng sinh phát sinh",10000000),("Đồ sơ sinh",10000000),("Xe nôi và thiết bị",8000000),("Sữa và bỉm",5000000),("Chăm sóc sau sinh",5000000),("Dự phòng",15000000)]
    df=st.data_editor(pd.DataFrame(defaults,columns=["Hạng mục","Ngân sách"]),num_rows="dynamic",use_container_width=True,key="family_budget_tool")
    df["Ngân sách"]=pd.to_numeric(df["Ngân sách"],errors="coerce").fillna(0)
    reserve=st.slider("Dự phòng bổ sung (%)",0,50,10)
    subtotal=df["Ngân sách"].sum(); total=subtotal*(1+reserve/100)
    metrics([("Ngân sách hạng mục",money(subtotal),""),("Dự phòng",money(total-subtotal),""),("Tổng dự kiến",money(total),"")])
    plot_pie(df,"Hạng mục","Ngân sách",f"Ngân sách {plan}")
    if st.button("Lưu kế hoạch ngân sách",key="save_budget_tool"):
        try:
            save_tool_record("family_budget",f"Dự trù {plan}",{
                "plan_type":plan,"items":df.to_dict(orient="records"),
                "reserve_percent":reserve,"subtotal":float(subtotal),"total":float(total)
            },hid)
            st.success("Đã lưu kế hoạch ngân sách.")
        except Exception as e: notify_error("Không lưu được",e)

elif page == "🌱 Goal Savings Calculator":
    heading("Tính số tiền tiết kiệm mỗi tháng", "Tính khoản cần dành ra hàng tháng để đạt mục tiêu trong thời gian bạn lựa chọn.")
    st.info("Cách tính: lấy số tiền mục tiêu trừ số tiền đã có, sau đó ước tính khoản góp đều mỗi tháng theo thời gian và lãi suất giả định.")
    a,b=st.columns(2)
    with a:
        goal=st.number_input("Số tiền mục tiêu",min_value=0.0,value=500000000.0,step=5000000.0)
        current=st.number_input("Số tiền hiện có",min_value=0.0,value=50000000.0,step=1000000.0)
    with b:
        months=st.number_input("Thời gian (tháng)",1,600,36)
        rate=st.number_input("Lãi suất giả định (%/năm)",0.0,30.0,4.0,.5)/100
    remaining=max(0,goal-current); r=rate/12
    monthly=remaining/months if r==0 else (remaining*r/((1+r)**months-1) if remaining else 0)
    metrics([("Còn thiếu",money(remaining),""),("Cần góp/tháng",money(monthly),""),("Tổng góp trong kỳ",money(monthly*months),"")])
    balance=current; rows=[{"Tháng":0,"Số dư":balance}]
    for m in range(1,int(months)+1):
        balance=balance*(1+r)+monthly; rows.append({"Tháng":m,"Số dư":balance})
    plot_line(pd.DataFrame(rows),"Tháng","Số dư","Lộ trình tích lũy")
    if st.button("Lưu lộ trình tích lũy",key="save_goal_savings_tool"):
        try:
            save_tool_record("goal_savings","Lộ trình tích lũy",{
                "target":goal,"current":current,"months":months,
                "annual_rate":rate,"monthly_contribution":float(monthly)
            },hid)
            st.success("Đã lưu lộ trình.")
        except Exception as e: notify_error("Không lưu được",e)

# =========================================================
# PROFILE
# =========================================================
elif page == "⚙️ Hồ sơ & Tài khoản" or page == "👤 Hồ sơ tài chính cá nhân":
    heading("Hồ sơ tài chính cá nhân", "Cập nhật thu nhập, chi phí, khoản nợ và mục tiêu để phần phân tích có dữ liệu phù hợp hơn.")
    profile_rows=db_select("profiles",filters=[("eq",("user_id",uid))],limit=1)
    profile=profile_rows[0] if profile_rows else {}
    with st.form("profile_form"):
        st.markdown("#### 1. Thông tin cơ bản")
        c1,c2=st.columns(2)
        with c1:
            display=st.text_input("Tên hiển thị",value=profile.get("display_name",""))
            age_range=st.selectbox("Nhóm tuổi",["Chưa chọn","Dưới 22","22–25","26–30","31–40","41–50","Trên 50"],index=["Chưa chọn","Dưới 22","22–25","26–30","31–40","41–50","Trên 50"].index(profile.get("age_range") or "Chưa chọn"))
            occupation=st.selectbox("Nghề nghiệp",["Chưa chọn","Sinh viên","Nhân viên văn phòng","Freelancer","Creator","Kinh doanh tự do","Chủ doanh nghiệp","Nội trợ","Khác"],index=["Chưa chọn","Sinh viên","Nhân viên văn phòng","Freelancer","Creator","Kinh doanh tự do","Chủ doanh nghiệp","Nội trợ","Khác"].index(profile.get("occupation") or "Chưa chọn"))
        with c2:
            income_source=st.selectbox("Nguồn thu nhập chính",["Chưa chọn","Lương cố định","Freelance / dự án","Kinh doanh","Hoa hồng","Nhiều nguồn thu","Chưa có thu nhập"],index=["Chưa chọn","Lương cố định","Freelance / dự án","Kinh doanh","Hoa hồng","Nhiều nguồn thu","Chưa có thu nhập"].index(profile.get("income_source") or "Chưa chọn"))
            income_stability=st.selectbox("Độ ổn định thu nhập",["Chưa chọn","Ổn định","Biến động nhẹ","Biến động mạnh","Theo mùa / dự án"],index=["Chưa chọn","Ổn định","Biến động nhẹ","Biến động mạnh","Theo mùa / dự án"].index(profile.get("income_stability") or "Chưa chọn"))
            dependents=st.number_input("Số người phụ thuộc",0,20,int(safe_float(profile.get("dependents"))))
        st.markdown("#### 2. Thu nhập và nghĩa vụ tài chính (VNĐ)")
        c1,c2,c3=st.columns(3)
        with c1:
            monthly_income=st.number_input("Thu nhập trung bình/tháng",min_value=0.0,value=safe_float(profile.get("monthly_income")),step=500000.0)
            fixed_expenses=st.number_input("Chi phí thiết yếu/tháng",min_value=0.0,value=safe_float(profile.get("fixed_expenses")),step=250000.0)
        with c2:
            variable_budget=st.number_input("Ngân sách chi linh hoạt/tháng",min_value=0.0,value=safe_float(profile.get("variable_budget")),step=250000.0)
            monthly_debt_payment=st.number_input("Khoản trả nợ/tháng",min_value=0.0,value=safe_float(profile.get("monthly_debt_payment")),step=250000.0)
        with c3:
            debt_balance=st.number_input("Tổng dư nợ hiện tại",min_value=0.0,value=safe_float(profile.get("debt_balance")),step=1000000.0)
            savings_balance=st.number_input("Tiền tiết kiệm hiện có",min_value=0.0,value=safe_float(profile.get("savings_balance")),step=1000000.0)
        emergency_fund=st.number_input("Quỹ dự phòng riêng hiện có",min_value=0.0,value=safe_float(profile.get("emergency_fund")),step=500000.0)
        st.markdown("#### 3. Mục tiêu và khẩu vị tài chính")
        c1,c2=st.columns(2)
        with c1:
            financial_priority=st.selectbox("Mục tiêu ưu tiên",["Chưa chọn","Ổn định chi tiêu","Trả hết nợ","Tạo quỹ khẩn cấp","Mua nhà","Mua xe","Học tập / phát triển nghề nghiệp","Kết hôn / sinh con","Đầu tư dài hạn","Nghỉ hưu sớm"],index=["Chưa chọn","Ổn định chi tiêu","Trả hết nợ","Tạo quỹ khẩn cấp","Mua nhà","Mua xe","Học tập / phát triển nghề nghiệp","Kết hôn / sinh con","Đầu tư dài hạn","Nghỉ hưu sớm"].index(profile.get("financial_priority") or "Chưa chọn"))
            goal_horizon=st.selectbox("Thời hạn mục tiêu",["Chưa chọn","Dưới 1 năm","1–3 năm","3–5 năm","Trên 5 năm"],index=["Chưa chọn","Dưới 1 năm","1–3 năm","3–5 năm","Trên 5 năm"].index(profile.get("goal_horizon") or "Chưa chọn"))
        with c2:
            risk_profile=st.selectbox("Khẩu vị rủi ro",["Chưa chọn","Thận trọng","Cân bằng","Tăng trưởng"],index=["Chưa chọn","Thận trọng","Cân bằng","Tăng trưởng"].index(profile.get("risk_profile") or "Chưa chọn"))
            household_status=st.selectbox("Tình trạng gia đình",["Chưa chọn","Độc thân","Đang có đôi","Đã kết hôn","Có con"],index=["Chưa chọn","Độc thân","Đang có đôi","Đã kết hôn","Có con"].index(profile.get("household_status") or "Chưa chọn"))
        st.markdown("#### 4. Ảnh cá nhân")
        avatar=st.file_uploader("Ảnh đại diện (PNG/JPG/WEBP)",type=["png","jpg","jpeg","webp"])
        profile_note=st.text_area("Thông tin bổ sung (không bắt buộc)",value=profile.get("profile_note",""),placeholder="Ví dụ: thu nhập thường tăng vào cuối năm, đang tiết kiệm để học thêm...")
        save=st.form_submit_button("Lưu hồ sơ tài chính",type="primary",use_container_width=True)
    if save:
        try:
            avatar_path=upload_private_image(avatar,"avatars") if avatar else profile.get("avatar_path")
            payload={
                "user_id":uid,"display_name":display,"avatar_path":avatar_path,
                "age_range":None if age_range=="Chưa chọn" else age_range,
                "occupation":None if occupation=="Chưa chọn" else occupation,
                "income_source":None if income_source=="Chưa chọn" else income_source,
                "income_stability":None if income_stability=="Chưa chọn" else income_stability,
                "dependents":dependents,"monthly_income":monthly_income,
                "fixed_expenses":fixed_expenses,"variable_budget":variable_budget,
                "monthly_debt_payment":monthly_debt_payment,"debt_balance":debt_balance,
                "savings_balance":savings_balance,"emergency_fund":emergency_fund,
                "financial_priority":None if financial_priority=="Chưa chọn" else financial_priority,
                "goal_horizon":None if goal_horizon=="Chưa chọn" else goal_horizon,
                "risk_profile":None if risk_profile=="Chưa chọn" else risk_profile,
                "household_status":None if household_status=="Chưa chọn" else household_status,
                "profile_note":profile_note
            }
            if profile:
                db_execute("""UPDATE profiles SET display_name=%s, avatar_path=%s, age_range=%s,
                    occupation=%s,income_source=%s,income_stability=%s,dependents=%s,
                    monthly_income=%s,fixed_expenses=%s,variable_budget=%s,
                    monthly_debt_payment=%s,debt_balance=%s,savings_balance=%s,
                    emergency_fund=%s,financial_priority=%s,goal_horizon=%s,
                    risk_profile=%s,household_status=%s,profile_note=%s,updated_at=NOW()
                    WHERE user_id=%s""",
                    [display,avatar_path,payload["age_range"],payload["occupation"],payload["income_source"],
                     payload["income_stability"],dependents,monthly_income,fixed_expenses,variable_budget,
                     monthly_debt_payment,debt_balance,savings_balance,emergency_fund,payload["financial_priority"],
                     payload["goal_horizon"],payload["risk_profile"],payload["household_status"],profile_note,uid])
            else:
                db_insert("profiles",payload)
            st.success("Đã lưu hồ sơ tài chính riêng cho tài khoản của bạn.")
            st.rerun()
        except Exception as e:
            notify_error("Không lưu được hồ sơ",e)
    if profile.get("avatar_path"):
        image_preview(profile["avatar_path"],150)
    st.caption(f"Email đăng nhập: {st.session_state.user_email}")
    st.caption("Thông tin hồ sơ chỉ phục vụ phân tích cho tài khoản của bạn; không được chia sẻ tự động với thành viên không gian gia đình.")

st.divider()
st.caption("FINANCELIFE • Ứng dụng quản lý tài chính cá nhân • Streamlit + Turso Cloud")
