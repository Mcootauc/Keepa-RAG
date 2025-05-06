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
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {presets.map((question, index) => (
                <button
                    key={index}
                    className="text-left p-3 border-l-2 border-b-2 border-l-[var(--green)] border-b-[var(--green)] rounded-lg bg-[var(--gray)] cursor-pointer transition-all hover:-translate-y-0.5 hover:translate-x-0.5"
                    onClick={() => onSelectPreset(question.prompt)}
                >
                    <div className="font-medium text-[var(--white)]">
                        {question.title}
                    </div>
                    <div className="text-sm text-gray-400 line-clamp-2">
                        {question.prompt}
                    </div>
                </button>
            ))}
        </div>
    );
};

export default PresetQuestions;
