/**
 * Common type definitions for the application
 */

// Message type for chat conversations
export type Message = {
    role: 'user' | 'assistant';
    content: string;
};

// Preset question type
export type Preset = {
    title: string;
    prompt: string;
};

// API response for chat messages
export type ChatResponse = {
    response: string;
    sources?: Array<{
        title: string;
        url: string;
    }>;
};

// API response for preset questions
export type PresetsResponse = {
    presets: Preset[];
};
