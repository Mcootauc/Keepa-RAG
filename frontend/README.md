# Amazon Product Analysis Chat Interface

A ChatGPT-like interface that uses the Keepa API to provide Retrieval-Augmented Generation (RAG) for analyzing Amazon products.

## Features

-   Modern, responsive ChatGPT-like UI
-   Real-time communication with Flask backend API
-   Dark/light mode support
-   Preset question templates for common product analyses
-   Loading states and error handling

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
    NEXT_PUBLIC_API_URL=http://localhost:5000
    ```
    (Change the URL if your Flask API is running on a different host/port)

### Running the Development Server

```bash
npm run dev
```

This will start the Next.js development server on [http://localhost:3000](http://localhost:3000).

## Use Cases

This interface is designed for:

1. **Product Performance Analysis** - Analyze which products may perform better over time based on Keepa data
2. **Product Comparison** - Compare multiple products by price, reviews, ratings, etc.
3. **Price History Analysis** - Review price fluctuations and determine the best time to purchase
4. **Bestseller Prediction** - Predict potential bestsellers based on Keepa trend data

## How It Works

The frontend sends user queries to a Flask backend that:

1. Uses Keepa API to gather Amazon product data
2. Processes this data with RAG techniques
3. Returns intelligent, data-driven responses

## API Integration

The application is designed to work with a Flask API that should implement:

-   `POST /api/chat` - Endpoint for sending user messages
-   `GET /api/presets` - Optional endpoint for retrieving preset conversation starters

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

-   [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
-   [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.
