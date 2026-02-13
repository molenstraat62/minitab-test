import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useTranslation } from 'react-i18next';
import DataInput from './components/DataInput';
import NelsonRulesSelector from './components/NelsonRulesSelector';
import Charts from './components/Charts';
import ViolationsDisplay from './components/ViolationsDisplay';
import LanguageSelector from './components/LanguageSelector';
import { LayoutDashboard } from 'lucide-react';

function App() {
  const { t } = useTranslation();
  const [data, setData] = useState(null);
  const [imrStats, setImrStats] = useState(null);
  const [violations, setViolations] = useState(null);
  const [selectedRules, setSelectedRules] = useState([1, 2, 3, 4, 5, 6, 7, 8]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleDataLoaded = (newData) => {
    setData(newData);
    // Reset results
    setImrStats(null);
    setViolations(null);
    setError(null);
  };

  const handleToggleRule = (rule) => {
    setSelectedRules(prev =>
      prev.includes(rule) ? prev.filter(r => r !== rule) : [...prev, rule]
    );
  };

  const analyzeData = async () => {
    if (!data || data.length < 2) return;

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post('/api/analyze', {
        data: data,
        enabled_rules: selectedRules
      });

      setImrStats(response.data.stats);
      setViolations(response.data.violations);
    } catch (err) {
      console.error(err);
      setError(t('error_analyze'));
    } finally {
      setLoading(false);
    }
  };

  // Auto-analyze when data or rules change
  useEffect(() => {
    if (data) {
      analyzeData();
    }
  }, [data, selectedRules]);

  return (
    <div className="min-h-screen bg-gray-50 p-4 font-sans text-gray-900">
      <div className="max-w-6xl mx-auto space-y-6">

        {/* Header */}
        <header className="flex justify-between items-center bg-white p-4 rounded-lg shadow-sm border border-gray-100">
          <div className="flex items-center space-x-3">
            <LayoutDashboard className="w-8 h-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-800">{t('title')}</h1>
          </div>
          <LanguageSelector />
        </header>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Sidebar / Controls */}
          <div className="lg:col-span-1 space-y-6">
            <DataInput onDataLoaded={handleDataLoaded} />
            <NelsonRulesSelector selectedRules={selectedRules} onToggle={handleToggleRule} />

            {data && (
                <div className="bg-white p-4 rounded-lg shadow-sm">
                    <p className="text-sm text-gray-500 mb-2">{data.length} data points loaded.</p>
                    <button
                        onClick={() => setData(null)}
                        className="w-full bg-red-100 text-red-600 py-2 rounded hover:bg-red-200 transition"
                    >
                        {t('clear')}
                    </button>
                </div>
            )}
          </div>

          {/* Results Area */}
          <div className="lg:col-span-2 space-y-6">
            {error && (
              <div className="bg-red-100 text-red-700 p-4 rounded-lg border border-red-200">
                {error}
              </div>
            )}

            {loading && (
                 <div className="flex justify-center items-center h-64 bg-white rounded-lg shadow-sm">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                 </div>
            )}

            {!loading && imrStats && (
              <>
                <ViolationsDisplay violations={violations} />

                <div className="bg-white p-4 rounded-lg shadow-md mb-4">
                  <h3 className="text-lg font-semibold mb-2">{t('stats')}</h3>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                        <span className="text-gray-500 block">{t('mean')}</span>
                        <span className="font-mono">{imrStats.mean.toFixed(3)}</span>
                    </div>
                    <div>
                        <span className="text-gray-500 block">{t('sigma')}</span>
                        <span className="font-mono">{imrStats.sigma.toFixed(3)}</span>
                    </div>
                     <div>
                        <span className="text-gray-500 block">{t('ucl')} (I)</span>
                        <span className="font-mono">{imrStats.ucl_i.toFixed(3)}</span>
                    </div>
                     <div>
                        <span className="text-gray-500 block">{t('lcl')} (I)</span>
                        <span className="font-mono">{imrStats.lcl_i.toFixed(3)}</span>
                    </div>
                  </div>
                </div>

                <Charts imrStats={imrStats} violations={violations} data={data} />
              </>
            )}

            {!data && !loading && (
                <div className="flex justify-center items-center h-64 bg-white rounded-lg shadow-sm text-gray-400 border-2 border-dashed border-gray-200">
                    <p>Load data to view charts</p>
                </div>
            )}
          </div>

        </div>
      </div>
    </div>
  );
}

export default App;
