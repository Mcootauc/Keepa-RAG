# Basil Boys Chat: Intelligent Amazon Product Assistant

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/) [![Flask](https://img.shields.io/badge/framework-Flask-green.svg)](https://flask.palletsprojects.com/) [![Next.js](https://img.shields.io/badge/frontend-Next.js-black.svg?logo=next.js)](https://nextjs.org/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Basil Boys Chat is a full-stack application designed to provide intelligent insights and answers to user queries about Amazon products. It leverages a Python Flask backend, a Next.js frontend, and integrates with external APIs like Keepa for real-time product data and OpenAI for advanced natural language processing.

## Overview

The primary goal of Basil Boys Chat is to offer a seamless and intelligent chat interface where users can ask questions about Amazon products in natural language. The system processes these queries, fetches relevant data from sources like the Keepa API and an internal product database, and uses OpenAI's GPT models to generate comprehensive and contextually relevant answers.

## Key Features

- **Natural Language Queries:** Users can ask questions in plain English.
- **Intelligent Responses:** Utilizes OpenAI's GPT models to understand queries and formulate human-like answers.
- **Real-time Amazon Data:** Integrates with the Keepa API to access up-to-date product information, pricing history, sales rank, and more.
- **Internal Database:** Caches and manages product data in a local SQLite database for efficiency and historical analysis.
- **ChatGPT-like Interface:** Provides a user-friendly chat interface built with Next.js.
- **Preset Questions:** Offers users a starting point with predefined common queries.
- **Retrieval-Augmented Generation (RAG):** Enhances AI responses with specific product data.
- **Scalable Backend:** Built with Flask, a lightweight and flexible Python web framework.

## Significance

In the rapidly evolving e-commerce landscape, accessing and interpreting vast amounts of product data can be challenging. Basil Boys Chat aims to simplify this by:

- **Empowering Users:** Providing a powerful yet easy-to-use tool for Amazon product research.
- **Data-Driven Insights:** Enabling users to make informed decisions based on comprehensive data and AI-generated insights.
- **Showcasing AI Integration:** Demonstrating a practical application of large language models (LLMs) and external API integrations in a real-world scenario.
- **Extensible Platform:** The modular design (frontend/backend) allows for future enhancements and integrations.

## Project Structure

The project is organized into two main components:

- `frontend/`: Contains the Next.js user interface code. See `frontend/README.md` for detailed frontend setup.
- `backend/`: Houses the Flask API server, data processing logic, and integrations with Keepa and OpenAI. See `backend/README.md` for detailed backend setup and API documentation.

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
