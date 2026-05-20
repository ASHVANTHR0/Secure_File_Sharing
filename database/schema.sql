-- =============================================================
--  SECURE FILE SHARING SYSTEM — Full Database Schema
--  Run this file to create the entire database from scratch.
-- =============================================================


-- -------------------------------------------------------------
--  1. CREATE DATABASE  (run once as postgres superuser)
-- -------------------------------------------------------------
-- CREATE DATABASE secure_file_sharing;
-- \c secure_file_sharing


-- -------------------------------------------------------------
--  2. DROP existing tables (clean slate)
-- -------------------------------------------------------------
DROP TABLE IF EXISTS shares  CASCADE;
DROP TABLE IF EXISTS files   CASCADE;
DROP TABLE IF EXISTS users   CASCADE;


-- -------------------------------------------------------------
--  3. USERS table
--     Stores registered accounts.
-- -------------------------------------------------------------
CREATE TABLE users (
    id               SERIAL          PRIMARY KEY,
    username         VARCHAR(100)    NOT NULL UNIQUE,
    hashed_password  VARCHAR(255)    NOT NULL,
    role             VARCHAR(20)     NOT NULL DEFAULT 'user',
    created_at       TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_users_id       ON users (id);
CREATE UNIQUE INDEX ix_users_username ON users (username);


-- -------------------------------------------------------------
--  4. FILES table
--     Stores metadata + encryption keys for every uploaded file.
--     The actual ciphertext lives in uploads/<filename>.
-- -------------------------------------------------------------
CREATE TABLE files (
    id                       SERIAL          PRIMARY KEY,
    owner_id                 INTEGER         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    filename                 VARCHAR(255)    NOT NULL UNIQUE,   -- UUID on disk
    original_name            VARCHAR(255)    NOT NULL,          -- user-visible name
    mimetype                 VARCHAR(100)    NOT NULL,
    size                     BIGINT          NOT NULL,          -- bytes
    encrypted_symmetric_key  VARCHAR(512)    NOT NULL,          -- AES-256 key (hex)
    nonce                    VARCHAR(64)     NOT NULL,          -- GCM nonce  (hex)
    tag                      VARCHAR(64)     NOT NULL,          -- GCM auth tag (hex)
    created_at               TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_files_id       ON files (id);
CREATE INDEX ix_files_owner_id ON files (owner_id);
CREATE UNIQUE INDEX ix_files_filename ON files (filename);


-- -------------------------------------------------------------
--  5. SHARES table
--     Records which users a file has been shared with.
-- -------------------------------------------------------------
CREATE TABLE shares (
    id               SERIAL          PRIMARY KEY,
    file_id          INTEGER         NOT NULL REFERENCES files(id)  ON DELETE CASCADE,
    shared_with_id   INTEGER         NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
    permission_level VARCHAR(20)     NOT NULL DEFAULT 'read',        -- 'read' | 'write'
    shared_at        TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    UNIQUE (file_id, shared_with_id)   -- prevent duplicate shares
);

CREATE INDEX ix_shares_id             ON shares (id);
CREATE INDEX ix_shares_file_id        ON shares (file_id);
CREATE INDEX ix_shares_shared_with_id ON shares (shared_with_id);


-- -------------------------------------------------------------
--  6. SEED — default admin account
--     Password: admin  (bcrypt hash)
-- -------------------------------------------------------------
INSERT INTO users (username, hashed_password, role)
VALUES (
    'admin',
    '$2b$12$Q.OhHP.GPcjkv/.i7sIebOx9IxHtcTUQ03w1IidrLL4m2UpT7Cjq.',
    'admin'
)
ON CONFLICT (username) DO NOTHING;


-- -------------------------------------------------------------
--  7. Verify
-- -------------------------------------------------------------
SELECT 'users'  AS tbl, COUNT(*) FROM users
UNION ALL
SELECT 'files'  AS tbl, COUNT(*) FROM files
UNION ALL
SELECT 'shares' AS tbl, COUNT(*) FROM shares;
