import React from 'react';

type ChatInputProps = {
    value: string;
    onChange: (value: string) => void;
    onSubmit: () => void;
    disabled: boolean;
};

const ChatInput: React.FC<ChatInputProps> = ({
    value,
    onChange,
    onSubmit,
    disabled,
}) => {
    return (
        <div className="flex items-end gap-2">
            <div className="flex-1 border border-[var(--gray)] rounded-lg bg-[var(--gray)] overflow-hidden">
                <textarea
                    value={value}
                    onChange={(e) => onChange(e.target.value)}
                    placeholder="Send a message..."
                    className="w-full px-3 py-2 outline-none bg-transparent resize-none text-white"
                    style={{ minHeight: '56px', maxHeight: '200px' }}
                    rows={1}
                    onKeyDown={(e) => {
                        if (e.key === 'Enter' && !e.shiftKey) {
                            e.preventDefault();
                            onSubmit();
                        }
                    }}
                />
            </div>
            <button
                onClick={onSubmit}
                disabled={disabled}
                className="p-3 cursor-pointer rounded-lg bg-[var(--green)] hover:bg-[var(--green-hover)] disabled:bg-[var(--gray)] disabled:cursor-not-allowed text-white transition-colors"
            >
                <svg
                    viewBox="0 0 24 24"
                    className="w-5 h-5"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                >
                    <path
                        d="M20 12L4 4L6 12M20 12L4 20L6 12M20 12H6"
                        stroke="var(--black)"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    />
                </svg>
            </button>
        </div>
    );
};

export default ChatInput;
