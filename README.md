# Amazon Product Analysis Chat Interface

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/) [![Flask](https://img.shields.io/badge/framework-Flask-green.svg)](https://flask.palletsprojects.com/) [![Next.js](https://img.shields.io/badge/frontend-Next.js-black.svg?logo=next.js)](https://nextjs.org/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

This application provides a ChatGPT-like interface that uses a SQLite database containing Keepa data to enable Retrieval-Augmented Generation (RAG) 2.0for analyzing Amazon products.

## Overview

The application consists of a Flask backend API that integrates with OpenAI to provide intelligent responses to user queries about Amazon products stored in a SQLite database, and a Next.js frontend that provides a user-friendly chat interface.

## Project Structure

The project is organized into two main components:

- `frontend/`: Contains the Next.js user interface code. See `frontend/README.md` for detailed frontend setup.
- `backend/`: Houses the Flask API server, data processing logic, and integrations with OpenAI. See `backend/README.md` for detailed backend setup and API documentation.

## Features

- **Natural Language Queries:** Users can ask questions about Amazon products in plain English
- **ChatGPT-like Interface:** User-friendly chat interface built with Next.js
- **Database-Driven Analysis:** Uses a SQLite database (`data/keepa_database.db`) containing Keepa data for product information
- **AI-Powered Responses:** Leverages OpenAI's GPT models to interpret questions and generate informative answers
- **Retrieval-Augmented Generation:** Enhances AI responses with specific product data from the database

## Getting Started

### Prerequisites

- Python 3.10+ (3.10-3.12 recommended)
- Node.js 18+
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd basilboyschat
   ```

2. **Set up the Backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
   
   Create a `.env` file in the backend directory:
   ```
   OPENAI_API_KEY=YOUR_OPENAI_API_KEY
   ```

3. **Set up the Frontend:**
   ```bash
   cd ../frontend
   npm install
   ```
   
   Create a `.env.local` file in the frontend directory:
   ```
   NEXT_PUBLIC_API_URL="http://127.0.0.1:5000"
   ```

### Running the Application

1. **Start the Backend:**
   ```bash
   # From the backend directory with venv activated
   python app.py
   ```
   The Flask server will run on http://127.0.0.1:5000

2. **Start the Frontend:**
   ```bash
   # From the frontend directory
   npm run dev
   ```
   The Next.js development server will run on http://localhost:3000

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

_For specific details on the backend or frontend, please refer to the README files within their respective directories._
