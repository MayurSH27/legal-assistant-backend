import { useState } from 'react';
import { Upload, FileText, Loader2, CheckCircle } from 'lucide-react';
import axios from 'axios';
import ChatMessage from '../components/ChatMessage';

const API_BASE_URL = `${import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'}/api`;

export default function DocumentsPage() {
  const [file, setFile] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      if (droppedFile.type === 'application/pdf') {
        setFile(droppedFile);
      }
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setIsLoading(true);
    setResult(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE_URL}/summarize-pdf/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      const aiMessage = {
        id: Date.now(),
        type: 'ai',
        content: response.data,
        timestamp: new Date(),
      };
      setResult(aiMessage);

      // Save to history
      const history = JSON.parse(localStorage.getItem('documentHistory') || '[]');
      history.unshift({
        id: Date.now(),
        filename: file.name,
        response: response.data,
        timestamp: new Date().toISOString(),
      });
      localStorage.setItem('documentHistory', JSON.stringify(history.slice(0, 50)));
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: { error: error.response?.data?.error || 'Failed to analyze PDF' },
        timestamp: new Date(),
      };
      setResult(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-8 py-6 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <FileText className="w-6 h-6 text-blue-600" />
            Document Analysis
          </h1>
          <p className="text-sm text-gray-600 mt-1">
            Upload PDF legal documents for AI-powered analysis and summarization
          </p>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex-1 overflow-y-auto px-8 py-6 bg-gradient-to-b from-gray-50 to-white">
        <div className="max-w-4xl mx-auto">
          {/* Upload Area */}
          <div
            className={`border-2 border-dashed rounded-2xl p-12 text-center transition-all ${
              dragActive
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-300 bg-white hover:border-blue-400 hover:bg-blue-50/30'
            }`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            <Upload className="w-16 h-16 mx-auto mb-4 text-blue-600" />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              {file ? file.name : 'Drop your PDF here or click to browse'}
            </h3>
            <p className="text-gray-600 mb-6">
              Supported format: PDF | Maximum size: 10MB
            </p>
            
            <div className="flex gap-3 justify-center">
              <label className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 cursor-pointer transition-colors inline-flex items-center gap-2 font-medium">
                <Upload className="w-4 h-4" />
                Choose File
                <input
                  type="file"
                  accept=".pdf"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>
              
              {file && (
                <button
                  onClick={handleUpload}
                  disabled={isLoading}
                  className="px-6 py-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg hover:from-green-700 hover:to-emerald-700 disabled:from-gray-300 disabled:to-gray-300 disabled:cursor-not-allowed transition-all flex items-center gap-2 font-medium"
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <CheckCircle className="w-4 h-4" />
                      Analyze Document
                    </>
                  )}
                </button>
              )}
            </div>

            {file && (
              <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4 inline-block">
                <p className="text-sm text-blue-900">
                  <span className="font-semibold">Selected:</span> {file.name} ({(file.size / 1024).toFixed(2)} KB)
                </p>
              </div>
            )}
          </div>

          {/* Results */}
          {result && (
            <div className="mt-8">
              <h3 className="text-lg font-bold text-gray-900 mb-4">Analysis Result</h3>
              <ChatMessage message={result} />
            </div>
          )}

          {/* Info Cards */}
          {!result && (
            <div className="grid grid-cols-3 gap-4 mt-8">
              <div className="bg-white border border-gray-200 rounded-lg p-6 text-center">
                <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <FileText className="w-6 h-6 text-blue-600" />
                </div>
                <h4 className="font-semibold text-gray-900 mb-2">Extract Text</h4>
                <p className="text-sm text-gray-600">Automatically extracts text from PDF documents</p>
              </div>
              <div className="bg-white border border-gray-200 rounded-lg p-6 text-center">
                <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <CheckCircle className="w-6 h-6 text-green-600" />
                </div>
                <h4 className="font-semibold text-gray-900 mb-2">AI Analysis</h4>
                <p className="text-sm text-gray-600">Provides summary, rights, and action steps</p>
              </div>
              <div className="bg-white border border-gray-200 rounded-lg p-6 text-center">
                <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <FileText className="w-6 h-6 text-purple-600" />
                </div>
                <h4 className="font-semibold text-gray-900 mb-2">Legal Context</h4>
                <p className="text-sm text-gray-600">Identifies key legal points and obligations</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
