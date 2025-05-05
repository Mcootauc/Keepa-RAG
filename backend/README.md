# Basil Boys Chat Backend

A Flask API server for the Basil Boys Chat application that integrates with the Keepa API for Amazon product analysis.

## Setup Instructions

### Prerequisites

-   Python 3.10, 3.11, or 3.12 (Python 3.13 has compatibility issues with certain dependencies)
-   pip (Python package installer)

### Installation

1. **Clone the repository**

    ```bash
    git clone <repository-url>
    cd backend
    ```

2. **Create a virtual environment**

    ```bash
    python3 -m venv venv
    ```

3. **Activate the virtual environment**

    - On macOS/Linux:
        ```bash
        source venv/bin/activate
        ```
    - On Windows:
        ```bash
        venv\Scripts\activate
        ```

4. **Install dependencies**

    ```bash
    pip install -r requirements.txt
    ```

5. **Create .env file**
   Create a file named `.env` in the backend directory with your API keys:
    ```
    FLASK_APP=app.py
    FLASK_ENV=development
    KEEPA_API_KEY=your_keepa_api_key_here
    ```

### Running the Server

Start the Flask server with:

```bash
python3 app.py
```

The server should now be running at `http://localhost:5000`.

To stop the server, press `Ctrl+C` in the terminal.

To deactivate the virtual environment when you're done:

```bash
deactivate
```

## API Endpoints

### Chat API

-   **POST /api/chat**
    -   Processes chat messages and returns responses based on Amazon product data
    -   Request body: `{ "message": "your question about Amazon products" }`
    -   Response: `{ "response": "AI-generated response based on Keepa data" }`

### Presets API

-   **GET /api/presets**
    -   Returns predefined questions/prompts for the chat interface
    -   Response: `{ "presets": [{"title": "Example Title", "prompt": "Example question"}] }`

## Troubleshooting

### Pandas Installation Issues with Python 3.13

If you encounter errors installing pandas with Python 3.13, downgrade to Python 3.12 or use a newer version of pandas:

```bash
# Option 1: Use a different Python version
python3.12 -m venv venv

# Option 2: Install latest pandas version instead of the one in requirements.txt
pip install flask==2.3.3 requests==2.31.0 python-dotenv==1.0.0 pandas
```

### Server Connection Issues

-   Ensure no other process is using port 5000
-   Check that your firewall isn't blocking the connection
-   Verify the frontend is configured to connect to the correct URL (`http://localhost:5000`)

## Development Notes

The server uses a Flask backend with the following technologies:

-   Flask for the web server
-   Keepa API for Amazon product data
-   Pandas for data processing
-   Python-dotenv for environment variable management

To modify the API or add new endpoints, edit `app.py` and restart the server.
