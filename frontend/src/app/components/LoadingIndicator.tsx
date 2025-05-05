import React from 'react';

const LoadingIndicator: React.FC = () => {
    return (
        <div className="my-4 flex justify-start">
            <div className="max-w-[80%] rounded-lg px-4 py-3 bg-gray-700 text-white">
                <div className="flex items-center gap-2">
                    <div className="h-2 w-2 bg-gray-500 rounded-full animate-ping"></div>
                    <div
                        className="h-2 w-2 bg-gray-500 rounded-full animate-ping"
                        style={{ animationDelay: '0.2s' }}
                    ></div>
                    <div
                        className="h-2 w-2 bg-gray-500 rounded-full animate-ping"
                        style={{ animationDelay: '0.4s' }}
                    ></div>
                </div>
            </div>
        </div>
    );
};

export default LoadingIndicator;
