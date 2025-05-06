'use client';

import { useState, useRef, useEffect } from 'react';
import { sendChatMessage, getPresets } from './lib/api';
import ChatMessage from './components/ChatMessage';
import LoadingIndicator from './components/LoadingIndicator';
import PresetQuestions from './components/PresetQuestions';
import ChatInput from './components/ChatInput';
import { Message, Preset } from './types';
import Link from 'next/link';

export default function Home() {
    const [messages, setMessages] = useState<Message[]>([
        {
            role: 'assistant',
            content:
                "Hello! I'm your Amazon product analysis assistant. How can I help you today?",
        },
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [presetQuestions, setPresetQuestions] = useState<Preset[]>([]);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    // Fetch preset questions
    useEffect(() => {
        const fetchPresets = async () => {
            try {
                const data = await getPresets();
                setPresetQuestions(data.presets);
            } catch (error) {
                console.error('Failed to fetch presets:', error);
            }
        };

        fetchPresets();
    }, []);

    // Scroll to bottom of messages
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Format chat history for API request
    const formatChatHistory = () => {
        let history = '';

        // Skip the first welcome message
        const messagesToFormat = messages.slice(1);

        if (messagesToFormat.length === 0) return '';

        for (const message of messagesToFormat) {
            const prefix =
                message.role === 'user' ? 'User: ' : 'ChatGPT said: "';
            const suffix = message.role === 'user' ? '' : '"';
            history += `${prefix}${message.content}${suffix}\n`;
        }

        return history.trim();
    };

    // Handle sending a message
    const handleSend = async () => {
        if (input.trim() === '') return;

        const userMessage: Message = { role: 'user', content: input };
        const userInput = input; // Store for API call
        setMessages((prevMessages) => [...prevMessages, userMessage]);
        setInput('');
        setIsLoading(true);

        // Format chat history for API
        const history = formatChatHistory();

        try {
            const data = await sendChatMessage(userInput, history);

            // Add the assistant's response
            const assistantMessage: Message = {
                role: 'assistant',
                content:
                    data.response || "Sorry, I couldn't process that request.",
            };
            setMessages((prevMessages) => [...prevMessages, assistantMessage]);
        } catch (error) {
            console.error('Error sending message:', error);
            // Add an error message
            const errorMessage: Message = {
                role: 'assistant',
                content:
                    'Sorry, there was an error processing your request. Please try again later.',
            };
            setMessages((prevMessages) => [...prevMessages, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-screen bg-gray-900">
            {/* Header */}
            <header className="py-4 px-6 border-b border-[var(--gray)] bg-[var(--black)]">
                <div className="max-w-5xl mx-auto flex justify-between items-center">
                    {/* Logo that reloads the page */}
                    <Link
                        href="/"
                        className="text-xl font-bold text-[var(--green)]"
                        onClick={(e) => {
                            e.preventDefault();
                            window.location.reload();
                        }}
                    >
                        Basil Boys Chat
                    </Link>
                    <div className="flex items-center gap-4">
                        <div className="text-md font-semibold text-[var(--white)]">
                            Powered by RAG 2.0
                        </div>
                    </div>
                </div>
            </header>

            {/* Main Chat Area */}
            <div className="flex-1 overflow-hidden flex bg-[var(--black)]">
                <main className="flex-1 flex flex-col max-w-5xl w-full mx-auto">
                    {/* Messages Container */}
                    <div className="flex-1 overflow-y-auto px-4 py-6 bg-[var(--black)] no-scrollbarbackground">
                        {messages.map((message, index) => (
                            <ChatMessage
                                key={index}
                                role={message.role}
                                content={message.content}
                            />
                        ))}
                        {isLoading && <LoadingIndicator />}
                        <div ref={messagesEndRef} />
                    </div>

                    {/* Input Area */}
                    <div className="p-4 bg-[var(--black)] mb-6">
                        <div className="max-w-5xl mx-auto">
                            <div className="flex flex-col gap-4">
                                {messages.length === 1 && (
                                    <PresetQuestions
                                        presets={presetQuestions}
                                        onSelectPreset={setInput}
                                    />
                                )}
                                <ChatInput
                                    value={input}
                                    onChange={setInput}
                                    onSubmit={handleSend}
                                    disabled={input.trim() === '' || isLoading}
                                />
                            </div>
                        </div>
                    </div>
                </main>
            </div>
        </div>
    );
}
