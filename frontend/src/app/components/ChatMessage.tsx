import React from 'react';
import { Message } from '../types';

type ChatMessageProps = Pick<Message, 'role' | 'content'>;

const ChatMessage: React.FC<ChatMessageProps> = ({ role, content }) => {
    return (
        <div
            className={`my-4 flex ${
                role === 'user' ? 'justify-end' : 'justify-start'
            }`}
        >
            <div
                className={`max-w-[80%] rounded-lg px-4 py-3 ${
                    role === 'user'
                        ? 'bg-[var(--gray)] text-[var(--white)]'
                        : 'text-[var(--white)]'
                }`}
            >
                <div className="whitespace-pre-wrap">{content}</div>
            </div>
        </div>
    );
};

export default ChatMessage;
