import React, { useState } from 'react';
import axios from 'axios';
import { useTranslation } from 'react-i18next';
import { Upload, FileText, AlertCircle } from 'lucide-react';

const DataInput = ({ onDataLoaded }) => {
  const { t } = useTranslation();
  const [activeTab, setActiveTab] = useState('manual'); // 'manual' or 'upload'
  const [manualText, setManualText] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleManualSubmit = () => {
    setError(null);
    if (!manualText.trim()) return;

    try {
      // Split by newline or comma
      const values = manualText
        .split(/[\n,]+/)
        .map(v => v.trim())
        .filter(v => v !== '')
        .map(Number);

      if (values.some(isNaN)) {
        setError("Invalid numbers detected.");
        return;
      }

      if (values.length < 2) {
        setError("Please enter at least 2 values.");
        return;
      }

      onDataLoaded(values);
    } catch (e) {
      setError("Error parsing data.");
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setError(null);
    setLoading(true);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('/api/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (response.data && response.data.data) {
        onDataLoaded(response.data.data);
      } else {
        setError("No data found in response.");
      }
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || t('error_upload'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white p-4 rounded-lg shadow-md mb-4">
      <div className="flex border-b mb-4">
        <button
          className={`px-4 py-2 ${activeTab === 'manual' ? 'border-b-2 border-blue-600 text-blue-600 font-medium' : 'text-gray-500'}`}
          onClick={() => setActiveTab('manual')}
        >
          {t('manual')}
        </button>
        <button
          className={`px-4 py-2 ${activeTab === 'upload' ? 'border-b-2 border-blue-600 text-blue-600 font-medium' : 'text-gray-500'}`}
          onClick={() => setActiveTab('upload')}
        >
          {t('upload')}
        </button>
      </div>

      {error && (
        <div className="bg-red-50 text-red-600 p-3 rounded mb-4 flex items-center">
          <AlertCircle className="w-5 h-5 mr-2" />
          {error}
        </div>
      )}

      {activeTab === 'manual' ? (
        <div className="space-y-4">
          <label className="block text-sm font-medium text-gray-700">{t('data_input')}</label>
          <textarea
            className="w-full h-32 p-2 border rounded focus:ring-2 focus:ring-blue-500 outline-none font-mono"
            placeholder="10.5&#10;11.2&#10;9.8..."
            value={manualText}
            onChange={(e) => setManualText(e.target.value)}
          />
          <button
            onClick={handleManualSubmit}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
          >
            {t('analyze')}
          </button>
        </div>
      ) : (
        <div className="space-y-4">
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:bg-gray-50 transition cursor-pointer relative">
                <input
                    type="file"
                    accept=".xlsx,.xls,.csv"
                    onChange={handleFileUpload}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                <div className="flex flex-col items-center justify-center pointer-events-none">
                    <Upload className="w-10 h-10 text-gray-400 mb-2" />
                    <p className="text-gray-600">{t('drag_drop')}</p>
                    <p className="text-xs text-gray-500 mt-1">.xlsx, .xls, .csv</p>
                </div>
            </div>
            {loading && <p className="text-center text-blue-600">{t('calculating')}</p>}
        </div>
      )}
    </div>
  );
};

export default DataInput;
