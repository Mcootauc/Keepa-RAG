# Basil Boys Chat Backend API

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/) [![Flask](https://img.shields.io/badge/flask-%F0%9F%91%AD-green.svg)](https://flask.palletsprojects.com/)

This Flask API server powers the Basil Boys Chat application. It integrates with OpenAI to provide intelligent responses to user queries about Amazon products stored in a SQLite database.

## Overview

The backend receives questions from the frontend chat interface, queries the SQLite database, and returns structured answers. It leverages OpenAI to interpret natural language questions and generate database queries.

## Features

-   Flask-based RESTful API
-   OpenAI GPT for natural language processing and query generation
-   Serves chat responses to the frontend
-   Uses a local SQLite database (`data/keepa_database.db`) for storing/querying product information

## Technology Stack

-   **Framework:** Flask
-   **Language:** Python (3.10-3.12 recommended)
-   **Data Source:** SQLite
-   **AI/NLP:** OpenAI GPT
-   **Data Handling:** Pandas (dependency)
-   **Environment Management:** python-dotenv, venv

## Setup Instructions

### Prerequisites

-   Python **3.10, 3.11, or 3.12**. (Note: Python 3.13+ may have compatibility issues with older versions of `pandas`.)
-   `pip` (Python package installer)
-   Git

### Installation Steps

1.  **Clone the Repository:**

    ```bash
    git clone <your-repository-url> # Replace with your repo URL
    cd basilboyschat/backend
    ```

2.  **Create and Activate Virtual Environment:**

    ```bash
    # Create the virtual environment
    python3 -m venv venv

    # Activate it (macOS/Linux)
    source venv/bin/activate
    # Or (Windows)
    # venv\Scripts\activate
    ```

    _You should see `(venv)` prefixed to your command prompt._

3.  **Install Dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

    _If you encounter issues with `pandas` on Python 3.13, see the Troubleshooting section._

4.  **Configure Environment Variables:**
    Create a file named `.env` in the `backend` directory and add your API key:

    ```dotenv
    OPENAI_API_KEY=YOUR_OPENAI_API_KEY
    ```

    _Replace `YOUR_OPENAI_API_KEY` with your actual API key._

### Running the Server

1.  **Ensure your virtual environment is active.** (`source venv/bin/activate`)
2.  **Start the Flask Development Server:**
    ```bash
    python app.py
    ```
    _Alternatively, you might use `flask run` if `FLASK_APP` is set._

The server will start, typically listening on `http://127.0.0.1:5000`. You should see output indicating the server is running and the debugger status.

### Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

### Deactivating the Virtual Environment

When you're finished working, deactivate the environment:
