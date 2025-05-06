/**
 * API client for interacting with the Keepa API backend
 */
import { ChatResponse, PresetsResponse } from '../types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

/**
 * Send a chat message to the backend
 * @param message The user's message
 * @returns The server response
 */
export async function sendChatMessage(
    message: string,
    chatHistory: string = ''
): Promise<ChatResponse> {
    try {
        // Format the message according to the required format
        const formattedMessage = chatHistory
            ? chatHistory + ' + User: ' + message
            : 'User: ' + message;

        const response = await fetch(`${API_BASE_URL}/answer`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question: formattedMessage }),
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();

        return {
            response: data.text || '',
            sql: data.sql || '',
            rowCount: data.row_count || 0,
        };
    } catch (error) {
        console.error('Error sending message:', error);
        throw error;
    }
}

/**
 * Get preset conversation starters
 * @returns List of preset conversation starters
 */
export async function getPresets(): Promise<PresetsResponse> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/presets`);

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        return await response.json();
    } catch (error: unknown) {
        console.error('Error fetching presets:', error);
        // Return default presets if API call fails
        return {
            presets: [
                {
                    title: 'Product Performance Analysis',
                    prompt: 'Which electronics products will perform better over the next year based on Keepa data?',
                },
                {
                    title: 'Price History Analysis',
                    prompt: "What's the price history of the latest iPhone model and when is the best time to buy?",
                },
                {
                    title: 'Bestseller Prediction',
                    prompt: 'Based on Keepa trends, which smart home products are likely to become bestsellers next month?',
                },
            ],
        };
    }
}
