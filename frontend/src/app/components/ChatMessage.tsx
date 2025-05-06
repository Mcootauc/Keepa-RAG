import React from 'react';
import { Message } from '../types';

type ChatMessageProps = Pick<Message, 'role' | 'content'>;

const ChatMessage: React.FC<ChatMessageProps> = ({ role, content }) => {
    // Parse product mentions and metadata
    const parseProductMentions = (text: string) => {
        // Store results in an array of JSX elements or strings
        const result: React.ReactNode[] = [];

        let currentIndex = 0;

        // Updated regex to better handle product mentions with metadata
        // This fixes the issue with capturing the metadata correctly
        const productRegex = /\*\*([^*]+)\*\*(?:\s*)(.*?)(?:\[metadata:\s*({.*?})\]|$)/g;
        let match;

        while ((match = productRegex.exec(text)) !== null) {
            // Add text before this match
            if (match.index > currentIndex) {
                result.push(text.substring(currentIndex, match.index));
            }

            // Extract product info
            const productName = match[1].trim();
            const description = match[2] ? match[2].trim() : '';
            const metadataStr = match[3];

            try {
                // If metadata is available
                if (metadataStr) {
                    // Parse metadata JSON
                    const metadataJson = JSON.parse(metadataStr);
                    const asin = metadataJson.asin;
                    const images = metadataJson.images || [];

                    // Add product link with styling
                    result.push(
                        <span key={`product-${result.length}`}>
                            <a
                                href={`https://www.amazon.com/dp/${asin}`}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="font-bold text-xl italic text-[var(--green)] underline"
                            >
                                {productName}
                            </a>
                            {description && (
                                <>
                                    <br />
                                    <span className="block mt-1 font-normal">
                                        {description}
                                    </span>
                                </>
                            )}

                            {/* Display first image if available */}
                            {images.length > 0 && (
                                <div className="mt-2 mb-4">
                                    <a
                                        href={`https://www.amazon.com/dp/${asin}`}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                    >
                                        <img
                                            src={images[0]}
                                            alt={productName}
                                            className="rounded-lg max-w-[200px] max-h-[200px] object-contain"
                                        />
                                    </a>
                                </div>
                            )}
                        </span>
                    );
                } else {
                    // No metadata, just render the product name
                    result.push(
                        <span
                            key={`product-${result.length}`}
                            className="font-bold text-[var(--green)]"
                        >
                            {productName}
                            {description && (
                                <>
                                    <br />
                                    <span className="block mt-1 font-normal text-[var(--white)]">
                                        {description}
                                    </span>
                                </>
                            )}
                        </span>
                    );
                }

                // Update current index to end of this match
                currentIndex = match.index + match[0].length;
            } catch (error) {
                // If metadata parsing fails, just add the raw text
                console.error("Error parsing product metadata:", error);
                result.push(match[0]);
                currentIndex = match.index + match[0].length;
            }
        }

        // Add any remaining text
        if (currentIndex < text.length) {
            result.push(text.substring(currentIndex));
        }

        return result;
    };

    // Parse and render the content
    const renderedContent = parseProductMentions(content);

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
                <div className="whitespace-pre-wrap">{renderedContent}</div>
            </div>
        </div>
    );
};

export default ChatMessage;
