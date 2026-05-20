# Secure File Sharing System

This project is a web-based application designed to securely upload, store, and share files using encryption and authentication mechanisms.

## Project Structure

- **backend/**: FastAPI application with PostgreSQL and AES-GCM encryption.
- **frontend/**: Vue.js 3 application built with Vite.

## Prerequisites

- **Python 3.8+**
- **Node.js 16+**
- **PostgreSQL** (running locally or accessible via URL)

## Quick Start

### 1. Database Setup
Create a PostgreSQL database named `secure_file_sharing`:
```sql
CREATE DATABASE secure_file_sharing;
```

### 2. Run the Application
You can use the provided startup scripts to automate the setup and launch of both the backend and frontend.

- **On Windows (CMD):**
  ```cmd
  run.bat
  ```
- **On Linux/macOS or Git Bash:**
  ```bash
  chmod +x run.sh
  ./run.sh
  ```

These scripts will:
1. Create a Python virtual environment.
2. Install backend and frontend dependencies.
3. Verify database connectivity.
4. Start the FastAPI server (port 8000) and Vite server (port 5173).

### 3. Initialize the Database Schema (First time only)
If the tables are not created automatically, run:
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python -m backend.init_db
```

## Configuration

Environment variables can be managed via `backend/.env`. Copy the example file to get started:
```bash
cp backend/.env.example backend/.env
```

## Technologies Used

- **Backend:** FastAPI, SQLAlchemy (Async), Pydantic, AES-GCM (cryptography).
- **Frontend:** Vue 3, Vite, Axios, Vue Router.
- **Database:** PostgreSQL.
