# Amazon Product Analysis Chat Interface

A ChatGPT-like interface that uses the Keepa API to provide Retrieval-Augmented Generation (RAG) for analyzing Amazon products.

## Getting Started

### Prerequisites

-   Node.js 18+
-   Flask API backend running (see backend README)

### Installation

1. Clone the repository
2. Navigate to the frontend directory:
    ```bash
    cd frontend
    ```
3. Install dependencies:
    ```bash
    npm install
    ```
4. Create a `.env.local` file in the root of the frontend directory with:
    ```
    NEXT_PUBLIC_API_URL="http://127.0.0.1:5000"
    ```
    (Change the URL if your Flask API is running on a different host/port)

### Running the Development Server

```bash
npm run dev
```

This will start the Next.js development server on [http://localhost:3000](http://localhost:3000).
