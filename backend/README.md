# Basil Boys Chat Backend API

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/) [![Flask](https://img.shields.io/badge/flask-%F0%9F%91%AD-green.svg)](https://flask.palletsprojects.com/)

This Flask API server powers the Basil Boys Chat application. It integrates with the Keepa API and potentially OpenAI (based on console logs) to provide intelligent responses to user queries about Amazon products.

## Overview

The backend receives questions from the frontend chat interface, queries relevant data sources (like Keepa and possibly an internal SQLite database), and returns structured answers. It seems to leverage AI to interpret natural language questions and potentially generate database queries.

## Features

-   Flask-based RESTful API
-   Integration with Keepa for Amazon product data retrieval.
-   Appears to use OpenAI (like GPT-4o) for natural language processing or query generation.
-   Serves chat responses and preset questions to the frontend.
-   Uses a local SQLite database (`data/keepa_database.db`) for storing/querying product information.

## Technology Stack

-   **Framework:** Flask
-   **Language:** Python (3.10-3.12 recommended)
-   **Data Sources:** Keepa API, SQLite
-   **AI/NLP:** OpenAI GPT (assumed based on logs)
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
    Create a file named `.env` in the `backend` directory and add your API keys:

    ```dotenv
    # Required for Keepa API access (if directly used)
    # KEEPA_API_KEY=YOUR_KEEPA_API_KEY

    # Required based on console logs for query generation
    OPENAI_API_KEY=YOUR_OPENAI_API_KEY

    # Flask specific settings (optional, defaults are usually fine for dev)
    FLASK_APP=app.py
    FLASK_ENV=development
    ```

    _Replace `YOUR_..._KEY` with your actual API keys._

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

```bash
deactivate
```

## API Endpoints

The API provides the following endpoints for the frontend:

1.  **Chat Endpoint:**

    -   **URL:** `/api/chat` (Note: `app.py` shows `/answer`, please verify the correct endpoint expected by the frontend)
    -   **Method:** `POST`
    -   **Description:** Receives a user's question, processes it (potentially using Keepa/OpenAI/SQLite), and returns an answer.
    -   **Request Body (JSON):**
        ```json
        {
            "question": "What are the top selling electronics?"
        }
        ```
    -   **Success Response (JSON):**
        ```json
        {
            "response": "The top selling electronics are..."
            // Potentially other fields like sources, data, etc.
        }
        ```
    -   **Error Response (JSON):**
        ```json
        {
            "error": "Description of the error"
        }
        ```

2.  **Presets Endpoint:**
    -   **URL:** `/api/presets`
    -   **Method:** `GET`
    -   **Description:** Provides a list of predefined questions or prompts for the chat interface.
    -   **Success Response (JSON):**
        ```json
        {
            "presets": [
                {
                    "title": "Top Products",
                    "prompt": "Which products will do well?"
                },
                {
                    "title": "Compare Items",
                    "prompt": "Compare product A and product B"
                }
            ]
        }
        ```

## Troubleshooting

### Pandas Installation Issues (Python 3.13+)

Older versions of `pandas` (like 2.1.1 specified previously) are not compatible with Python 3.13 due to C API changes.

-   **Solution 1 (Recommended):** Use Python 3.10, 3.11, or 3.12.
-   **Solution 2:** Update `pandas` in your `requirements.txt` or install a newer version manually after activating the venv:
    ```bash
    pip install "pandas>=2.2.0" # Or simply pip install pandas for the latest
    ```

### Server Connection Issues

-   **Port Conflict:** Ensure no other application is running on port 5000.
-   **Firewall:** Check that your OS firewall is not blocking incoming connections to port 5000.
-   **Frontend URL:** Verify the `NEXT_PUBLIC_API_URL` in the frontend's `.env` file is correctly set to `http://localhost:5000` (or `http://127.0.0.1:5000`).

## Development Notes

-   The core application logic resides in `app.py`.
-   Services like Keepa interaction appear to be in the `services/` directory (e.g., `services/keepa/keepa_query_service.py`).
-   The application uses a local SQLite database located at `data/keepa_database.db`. Ensure this path is correct and the directory exists.
-   Modify `app.py` or service files to add features. The Flask development server will automatically reload most Python code changes (due to `debug=True`).
