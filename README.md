# 💰 Smart Finance Tracker

A full-stack Python application developed as a **Week 8 Capstone Project**.

The project combines a **database, REST API, and Streamlit frontend** into an end-to-end application. It demonstrates full-stack development, system architecture, API development, database integration, testing, CI, and production deployment.

---

## 🎯 Capstone Objective

> Build an end-to-end Python application combining DB, API, and a Streamlit frontend.

This project fulfills the objective using:

- 🐍 Python
- ⚡ FastAPI
- 🎨 Streamlit
- 🗄️ SQLAlchemy
- 💾 SQLite / PostgreSQL
- 🧪 pytest
- 🔄 GitHub Actions
- 🐳 Docker

---

## ✨ Features

- ➕ Add income and expense transactions
- ✏️ Edit transactions
- 🗑️ Delete transactions
- 📋 View all transactions
- 💰 Calculate total income
- 💸 Calculate total expenses
- 📊 Calculate current balance
- 📈 Category-based spending analytics
- 🔍 REST API endpoints
- 📚 Interactive Swagger API documentation
- ❤️ API health-check endpoint
- ✅ Automated API testing
- 🔄 GitHub Actions CI
- 🐳 Docker-ready FastAPI backend
- 🗄️ SQLite for local development
- 🐘 PostgreSQL-ready for production

---

# 🏗️ System Architecture

```text
                    USER
                      │
                      ▼
             ┌─────────────────┐
             │    Streamlit    │
             │    Frontend     │
             │   Port 8501     │
             └────────┬────────┘
                      │
                  HTTP / JSON
                      │
                      ▼
             ┌─────────────────┐
             │     FastAPI     │
             │    REST API     │
             │   Port 8000     │
             └────────┬────────┘
                      │
                  SQLAlchemy
                      │
                      ▼
             ┌─────────────────┐
             │    Database     │
             │ SQLite/Postgres │
             └─────────────────┘
