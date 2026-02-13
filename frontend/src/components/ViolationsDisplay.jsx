import React from 'react';
import { useTranslation } from 'react-i18next';

const ViolationsDisplay = ({ violations }) => {
  const { t } = useTranslation();

  if (!violations) return null;

  const hasViolations = Object.values(violations).some(indices => indices.length > 0);

  if (!hasViolations) {
    return (
      <div className="bg-green-50 text-green-700 p-4 rounded-lg shadow-md mb-4">
        {t('no_violations')}
      </div>
    );
  }

  return (
    <div className="bg-red-50 p-4 rounded-lg shadow-md mb-4">
      <h3 className="text-lg font-semibold text-red-800 mb-2">{t('violations')}</h3>
      <ul className="list-disc pl-5 text-red-700">
        {Object.entries(violations).map(([rule, indices]) => {
          if (indices.length === 0) return null;
          return (
            <li key={rule}>
              <strong>{t(`rule${rule}`)}</strong>: {t('index_header')} {indices.map(i => i + 1).join(', ')}
            </li>
          );
        })}
      </ul>
    </div>
  );
};

export default ViolationsDisplay;
