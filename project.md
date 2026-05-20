# Secure File Sharing System

## 1. Project Overview

The Secure File Sharing System is a web-based application designed to securely upload, store, and share files using encryption and authentication mechanisms.

The system ensures:

- Confidentiality through encryption
- Integrity through secure storage and validation
- Authentication using secure login mechanisms
- Authorization using role/access control
- Secure file sharing between authorized users

The backend is developed using FastAPI and cryptographic libraries for encryption/decryption.

---

# 2. System Architecture

## High-Level Architecture

```text
+-------------------+
|   Frontend UI     |
|    Vue             |
+---------+---------+
          |
          | HTTPS API Requests
          v
+-------------------+
|     FastAPI       |
|   Backend Server  |
+---------+---------+
          |
  -------------------------
  |           |           |
  v           v           v
Auth      Encryption    File Service
Module      Module         Module
  |           |             |
  --------------------------------
                  |
                  v
         +----------------+
         | PostgreSQL DB  |
         +----------------+
                  |
                  v
         +----------------+
         | Encrypted File |
         |    Storage     |
         +----------------+
