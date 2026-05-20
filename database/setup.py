"""
Run this script once to build the entire database from scratch.
Usage:  py database/setup.py
"""
import asyncio
import asyncpg
import os
import sys

# ── Load .env manually so we don't need python-dotenv ─────────
def load_env(path=".env"):
    if not os.path.exists(path):
        return {}
    env = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env

env = load_env()
DB_URL = env.get("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost/secure_file_sharing")

# Parse asyncpg-compatible params from SQLAlchemy URL
# postgresql+asyncpg://user:pass@host/dbname
raw = DB_URL.replace("postgresql+asyncpg://", "")
creds, rest = raw.split("@", 1)
db_user, db_pass = creds.split(":", 1)
host_part, db_name = rest.split("/", 1)
db_host = host_part.split(":")[0]
db_port = int(host_part.split(":")[1]) if ":" in host_part else 5432


SCHEMA_FILE = os.path.join(os.path.dirname(__file__), "schema.sql")


async def setup():
    print("\n  SECURE FILE SHARING SYSTEM — Database Setup")
    print("  " + "=" * 46)

    # ── Step 1: ensure database exists ────────────────────────
    print("\n  [1/3] Connecting to PostgreSQL...")
    try:
        conn = await asyncpg.connect(
            user=db_user, password=db_pass, host=db_host,
            port=db_port, database="postgres"
        )
    except Exception as e:
        print(f"  [FAIL] Cannot connect to PostgreSQL: {e}")
        sys.exit(1)

    print(f"        Connected as '{db_user}' on {db_host}:{db_port}")

    row = await conn.fetchrow(
        "SELECT 1 FROM pg_database WHERE datname = $1", db_name
    )
    if row:
        print(f"        Database '{db_name}' already exists — skipping create")
    else:
        await conn.execute(f'CREATE DATABASE "{db_name}"')
        print(f"        Created database '{db_name}'")

    await conn.close()

    # ── Step 2: run schema.sql ─────────────────────────────────
    print(f"\n  [2/3] Running schema.sql...")
    try:
        conn = await asyncpg.connect(
            user=db_user, password=db_pass, host=db_host,
            port=db_port, database=db_name
        )
    except Exception as e:
        print(f"  [FAIL] Cannot connect to '{db_name}': {e}")
        sys.exit(1)

    with open(SCHEMA_FILE, "r") as f:
        sql = f.read()

    # Strip comment-only lines and run statement by statement
    try:
        await conn.execute(sql)
        print("        Tables created and seed data inserted")
    except Exception as e:
        print(f"  [FAIL] Schema error: {e}")
        await conn.close()
        sys.exit(1)

    # ── Step 3: verify ────────────────────────────────────────
    print(f"\n  [3/3] Verifying tables...")
    tables = await conn.fetch(
        "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename"
    )
    for t in tables:
        count = await conn.fetchval(f"SELECT COUNT(*) FROM {t['tablename']}")
        print(f"        {t['tablename']:10s}  ->  {count} row(s)")

    await conn.close()

    print("\n  " + "=" * 46)
    print("  Database ready.")
    print(f"  Login -> username: admin   password: admin")
    print("  " + "=" * 46 + "\n")


asyncio.run(setup())
