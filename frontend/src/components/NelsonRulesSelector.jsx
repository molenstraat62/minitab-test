import React from 'react';
import { useTranslation } from 'react-i18next';

const NelsonRulesSelector = ({ selectedRules, onToggle }) => {
  const { t } = useTranslation();

  const rules = [1, 2, 3, 4, 5, 6, 7, 8];

  return (
    <div className="bg-white p-4 rounded-lg shadow-md mb-4">
      <h3 className="text-lg font-semibold mb-2">{t('rules')}</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-x-4 gap-y-2">
        {rules.map((rule) => (
          <label key={rule} className="flex items-start space-x-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={selectedRules.includes(rule)}
              onChange={() => onToggle(rule)}
              className="rounded text-blue-600 focus:ring-blue-500"
            />
            <span>{t(`rule${rule}`)}</span>
          </label>
        ))}
      </div>
    </div>
  );
};

export default NelsonRulesSelector;
