# Personal Assistant Telegram Bot with NLP

This is my first AI project. It is a Telegram bot that uses Machine Learning and Natural Language Processing (NLP) to understand user text messages and save them as tasks or expenses.

Note: This bot runs locally and is not hosted on a 24/7 server.

## Features

* Text Classification: Automatically detects if the message is an expense or a daily task.
* Expense Tracker: Extracts the amount and category from messages like "taksi 15000 so'm" and saves it to MySQL.
* Task Manager: Detects daily plans and adds them to a task list.
* Reports: Shows daily total expenses and task lists inside Telegram.

## How it Works

1. The data was processed using TfidfVectorizer.
2. A MultinomialNB (Naive Bayes) classifier model was trained to identify tasks and expenses.
3. The trained model was saved using joblib as a .pkl file.
4. The Telegram bot loads the .pkl file to predict the category of new incoming messages.

## Tech Stack

* Python 3.11
* Scikit-Learn, Pandas, NumPy, Joblib
* Aiogram 3.x
* MySQL (PyMySQL)
* Environs

## Project Structure

* bot.py - Main script for Telegram bot and handlers
* db.py - Database connection and SQL queries
* nlp_model.pkl - Trained machine learning model
* .env - Environment variables for token and database credentials

## Setup and Installation

1. Clone the repository:
   git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git
   cd YOUR_REPOSITORY_NAME

2. Create a virtual environment and activate it:
   python -m venv venv
   venv\Scripts\activate

3. Install requirements:
   pip install aiogram environs pymysql scikit-learn pandas numpy joblib

4. Create a .env file and add your credentials:
   TOKEN=your_bot_token
   DB_NAME=your_db_name
   DB_USER=your_db_user
   DB_PASSWORD=your_db_password
   DB_HOST=127.0.0.1
   DB_PORT=3306

5. Run the bot:
   python bot.py
