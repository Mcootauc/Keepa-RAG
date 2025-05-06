/**
 * Common type definitions for the application
 */

// Message type for chat conversations
export type Message = {
    role: 'user' | 'assistant';
    content: string;
    metadata?: ProductMetadata[];
};

// Product metadata type
export type ProductMetadata = {
    asin: string;
    images: string[];
    fullText?: string;
    productName?: string;
};

// Preset question type
export type Preset = {
    title: string;
    prompt: string;
};

// API response for chat messages
export type ChatResponse = {
    response: string;
    sql?: string;
    rowCount?: number;
    sources?: Array<{
        title: string;
        url: string;
    }>;
};

// API response for preset questions
export type PresetsResponse = {
    presets: Preset[];
};
