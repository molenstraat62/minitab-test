import React from 'react';
import { useTranslation } from 'react-i18next';

const LanguageSelector = () => {
  const { i18n } = useTranslation();

  return (
    <div className="flex space-x-2">
      <button
        onClick={() => i18n.changeLanguage('nl')}
        className={`px-3 py-1 rounded ${i18n.language === 'nl' ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-800'}`}
      >
        NL
      </button>
      <button
        onClick={() => i18n.changeLanguage('en')}
        className={`px-3 py-1 rounded ${i18n.language === 'en' ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-800'}`}
      >
        EN
      </button>
    </div>
  );
};

export default LanguageSelector;
