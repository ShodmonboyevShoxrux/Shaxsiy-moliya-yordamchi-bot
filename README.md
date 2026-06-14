# 🤖 AI-Powered Personal Assistant Telegram Bot (My First AI Project!)

Welcome to my very first Artificial Intelligence project! This is an intelligent Telegram assistant bot that leverages **Machine Learning (ML)** and **Natural Language Processing (NLP)** to automatically understand user text messages and organize them into structured data without using rigid buttons.

> 🔴 **Note on Availability:** This bot is developed and tested locally, so it does **not** run 24/7 as it is currently not deployed on a continuous cloud server. However, the entire codebase is fully functional and ready for deployment.

---

## 🚀 Key Features

* **Intent Classification (NLP/ML):** Automatically classifies free-form user text into categories: `expense` (Xarajat) or `task` (Kunlik Reja).
* **Automated Financial Tracking:** Parses cash amounts and filters keywords from strings (e.g., *"taksi 15000 ketdi"*) to log expenses into a MySQL database.
* **Smart Task Manager:** Detects daily plans and responsibilities to populate a personal task checklist.
* **On-Demand Reports:** Generates real-time daily financial summaries and structured task checklists through Telegram interactive markup menus.

---

## 🛠️ Architecture & Core Concepts

The model was custom-trained using an NLP pipeline to process Uzbek text and integrated with a standard relational database system to persist information:

1. **Data Preprocessing & Vectorization:** Text inputs are cleaned and converted into numerical vectors using `TfidfVectorizer` (with 1-2 n-gram ranges) to capture local word order and contexts.
2. **Classification Model:** A **Naive Bayes (MultinomialNB)** classifier was trained to predict the probability of whether an incoming text represents a financial transaction or a checklist chore.
3. **Model Persistence:** The finalized pipeline was frozen and exported using `joblib` into an atomic serialization format (`.pkl`), allowing the Telegram bot engine to load and trigger predictions instantly.

---

## 🧰 Tech Stack

* **Language:** Python 3.11
* **AI / Machine Learning:** Scikit-Learn, Pandas, NumPy, Joblib
* **Bot Framework:** Aiogram 3.x (Asyncio-based Telegram Bot API framework)
* **Database Management:** MySQL (via PyMySQL connector)
* **Environment Configuration:** Environs (Secure environment variables tracking)

---

## 📂 Project Structure

```text
├── bot.py          # Main application loop, routing, and intent engine handlers
├── db.py           # Database architecture class, connection pools, and raw SQL queries
├── nlp_model.pkl   # Serialized weights and structures of the trained ML model
├── .env            # Private local credentials (API tokens, DB credentials)
└── README.md       # Project documentation
