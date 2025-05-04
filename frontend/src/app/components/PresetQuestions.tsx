import React from 'react';
import { Preset } from '../types';

type PresetQuestionsProps = {
    presets: Preset[];
    onSelectPreset: (prompt: string) => void;
};

const PresetQuestions: React.FC<PresetQuestionsProps> = ({
    presets,
    onSelectPreset,
}) => {
    if (presets.length === 0) return null;

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {presets.map((question, index) => (
                <button
                    key={index}
                    className="text-left p-3 border border-gray-200 dark:border-gray-700 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                    onClick={() => onSelectPreset(question.prompt)}
                >
                    <div className="font-medium text-gray-900 dark:text-white">
                        {question.title}
                    </div>
                    <div className="text-sm text-gray-500 dark:text-gray-400 line-clamp-2">
                        {question.prompt}
                    </div>
                </button>
            ))}
        </div>
    );
};

export default PresetQuestions;
