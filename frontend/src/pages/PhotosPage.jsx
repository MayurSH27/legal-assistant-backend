import { useState } from 'react';
import { Upload, Image as ImageIcon, Loader2, Camera } from 'lucide-react';
import axios from 'axios';
import ChatMessage from '../components/ChatMessage';

const API_BASE_URL = `${import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'}/api`;

export default function PhotosPage() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(selectedFile);
    }
  };

  const handleAnalyze = async () => {
    if (!file) return;

    setIsLoading(true);
    setResult(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE_URL}/analyze-photo/`, formData, {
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
      const history = JSON.parse(localStorage.getItem('photoHistory') || '[]');
      history.unshift({
        id: Date.now(),
        filename: file.name,
        response: response.data,
        timestamp: new Date().toISOString(),
      });
      localStorage.setItem('photoHistory', JSON.stringify(history.slice(0, 50)));
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: { error: error.response?.data?.error || 'Failed to analyze photo' },
        timestamp: new Date(),
      };
      setResult(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClear = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-8 py-6 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Camera className="w-6 h-6 text-blue-600" />
            Photo Analysis
          </h1>
          <p className="text-sm text-gray-600 mt-1">
            Upload images with legal text for OCR extraction and AI analysis
          </p>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex-1 overflow-y-auto px-8 py-6 bg-gradient-to-b from-gray-50 to-white">
        <div className="max-w-4xl mx-auto">
          <div className="grid grid-cols-2 gap-6">
            {/* Upload Section */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-3">
                Upload Photo
              </label>
              <div className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center bg-white hover:border-blue-400 hover:bg-blue-50/30 transition-all">
                {preview ? (
                  <div>
                    <img
                      src={preview}
                      alt="Preview"
                      className="max-h-64 mx-auto rounded-lg shadow-lg mb-4"
                    />
                    <p className="text-sm text-gray-600 mb-4">{file.name}</p>
                    <div className="flex gap-2 justify-center">
                      <button
                        onClick={handleClear}
                        className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors text-sm"
                      >
                        Clear
                      </button>
                      <button
                        onClick={handleAnalyze}
                        disabled={isLoading}
                        className="px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg hover:from-blue-700 hover:to-indigo-700 disabled:from-gray-300 disabled:to-gray-300 disabled:cursor-not-allowed transition-all flex items-center gap-2 text-sm font-medium"
                      >
                        {isLoading ? (
                          <>
                            <Loader2 className="w-4 h-4 animate-spin" />
                            Analyzing...
                          </>
                        ) : (
                          <>
                            <ImageIcon className="w-4 h-4" />
                            Analyze Photo
                          </>
                        )}
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    <ImageIcon className="w-16 h-16 mx-auto mb-4 text-gray-400" />
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      Choose an image
                    </h3>
                    <p className="text-sm text-gray-600 mb-4">
                      JPG, JPEG, PNG | Max 5MB
                    </p>
                    <label className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 cursor-pointer transition-colors inline-flex items-center gap-2 font-medium">
                      <Upload className="w-4 h-4" />
                      Select Image
                      <input
                        type="file"
                        accept="image/jpeg,image/jpg,image/png"
                        onChange={handleFileChange}
                        className="hidden"
                      />
                    </label>
                  </>
                )}
              </div>
            </div>

            {/* Info Section */}
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-3">How it works</h3>
              <div className="space-y-3">
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start gap-3">
                    <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
                      <span className="text-blue-600 font-bold text-sm">1</span>
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-900">Upload Image</h4>
                      <p className="text-sm text-gray-600 mt-1">
                        Take a photo of legal documents, contracts, or notices
                      </p>
                    </div>
                  </div>
                </div>
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start gap-3">
                    <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                      <span className="text-green-600 font-bold text-sm">2</span>
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-900">OCR Extraction</h4>
                      <p className="text-sm text-gray-600 mt-1">
                        AI extracts text from your image using advanced OCR
                      </p>
                    </div>
                  </div>
                </div>
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start gap-3">
                    <div className="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center flex-shrink-0">
                      <span className="text-purple-600 font-bold text-sm">3</span>
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-900">Legal Analysis</h4>
                      <p className="text-sm text-gray-600 mt-1">
                        Get analysis, your rights, and recommended actions
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-6 bg-amber-50 border border-amber-200 rounded-lg p-4">
                <h4 className="font-semibold text-amber-900 mb-2 flex items-center gap-2">
                  💡 Tips for best results
                </h4>
                <ul className="text-sm text-amber-800 space-y-1">
                  <li>• Ensure good lighting and clear text</li>
                  <li>• Avoid blurry or low-quality images</li>
                  <li>• Keep text horizontal and readable</li>
                  <li>• Use high-resolution images when possible</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Results */}
          {result && (
            <div className="mt-8">
              <h3 className="text-lg font-bold text-gray-900 mb-4">Analysis Result</h3>
              <ChatMessage message={result} />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
