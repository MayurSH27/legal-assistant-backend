import { useState, useEffect } from 'react';
import { History, MessageSquare, FileText, Image, Trash2, Eye, Calendar } from 'lucide-react';
import ChatMessage from '../components/ChatMessage';

export default function HistoryPage() {
  const [activeTab, setActiveTab] = useState('chat');
  const [chatHistory, setChatHistory] = useState([]);
  const [documentHistory, setDocumentHistory] = useState([]);
  const [photoHistory, setPhotoHistory] = useState([]);
  const [selectedItem, setSelectedItem] = useState(null);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = () => {
    setChatHistory(JSON.parse(localStorage.getItem('chatHistory') || '[]'));
    setDocumentHistory(JSON.parse(localStorage.getItem('documentHistory') || '[]'));
    setPhotoHistory(JSON.parse(localStorage.getItem('photoHistory') || '[]'));
  };

  const clearHistory = (type) => {
    if (window.confirm('Are you sure you want to clear this history?')) {
      localStorage.setItem(`${type}History`, '[]');
      loadHistory();
      setSelectedItem(null);
    }
  };

  const deleteItem = (type, id) => {
    const key = `${type}History`;
    const history = JSON.parse(localStorage.getItem(key) || '[]');
    const filtered = history.filter((item) => item.id !== id);
    localStorage.setItem(key, JSON.stringify(filtered));
    loadHistory();
    if (selectedItem?.id === id) {
      setSelectedItem(null);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const currentHistory =
    activeTab === 'chat'
      ? chatHistory
      : activeTab === 'documents'
      ? documentHistory
      : photoHistory;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-8 py-6 shadow-sm">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <History className="w-6 h-6 text-blue-600" />
              History & Archive
            </h1>
            <p className="text-sm text-gray-600 mt-1">
              View and manage your past interactions and analyses
            </p>
          </div>
          <button
            onClick={() => clearHistory(activeTab)}
            className="px-4 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 transition-colors flex items-center gap-2 text-sm font-medium"
          >
            <Trash2 className="w-4 h-4" />
            Clear {activeTab} History
          </button>
        </div>
      </header>

      {/* Tabs */}
      <div className="bg-white border-b border-gray-200 px-8">
        <div className="flex gap-1">
          <button
            onClick={() => setActiveTab('chat')}
            className={`px-6 py-3 font-medium transition-colors flex items-center gap-2 border-b-2 ${
              activeTab === 'chat'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-blue-600'
            }`}
          >
            <MessageSquare className="w-4 h-4" />
            Chat ({chatHistory.length})
          </button>
          <button
            onClick={() => setActiveTab('documents')}
            className={`px-6 py-3 font-medium transition-colors flex items-center gap-2 border-b-2 ${
              activeTab === 'documents'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-blue-600'
            }`}
          >
            <FileText className="w-4 h-4" />
            Documents ({documentHistory.length})
          </button>
          <button
            onClick={() => setActiveTab('photos')}
            className={`px-6 py-3 font-medium transition-colors flex items-center gap-2 border-b-2 ${
              activeTab === 'photos'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-blue-600'
            }`}
          >
            <Image className="w-4 h-4" />
            Photos ({photoHistory.length})
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-hidden flex">
        {/* List */}
        <div className="w-1/3 border-r border-gray-200 overflow-y-auto bg-gray-50">
          {currentHistory.length === 0 ? (
            <div className="p-8 text-center">
              <div className="w-16 h-16 bg-gray-200 rounded-full flex items-center justify-center mx-auto mb-4">
                <History className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-gray-600">No history available</p>
              <p className="text-sm text-gray-500 mt-1">
                Your {activeTab} history will appear here
              </p>
            </div>
          ) : (
            <div className="p-4 space-y-2">
              {currentHistory.map((item) => (
                <div
                  key={item.id}
                  className={`bg-white border rounded-lg p-4 cursor-pointer transition-all hover:shadow-md ${
                    selectedItem?.id === item.id ? 'border-blue-500 shadow-md' : 'border-gray-200'
                  }`}
                  onClick={() => setSelectedItem(item)}
                >
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <p className="text-sm font-medium text-gray-900 line-clamp-2">
                      {item.query || item.filename || 'Analysis'}
                    </p>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        deleteItem(activeTab, item.id);
                      }}
                      className="text-red-500 hover:text-red-700 flex-shrink-0"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                  <div className="flex items-center gap-2 text-xs text-gray-500">
                    <Calendar className="w-3 h-3" />
                    {formatDate(item.timestamp)}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Detail */}
        <div className="flex-1 overflow-y-auto bg-white p-8">
          {selectedItem ? (
            <div>
              <div className="mb-6 pb-6 border-b border-gray-200">
                <div className="flex items-center justify-between mb-2">
                  <h2 className="text-xl font-bold text-gray-900">
                    {selectedItem.query || selectedItem.filename}
                  </h2>
                  <div className="flex items-center gap-2 text-sm text-gray-500">
                    <Calendar className="w-4 h-4" />
                    {formatDate(selectedItem.timestamp)}
                  </div>
                </div>
                {selectedItem.query && (
                  <p className="text-gray-600 mt-2">{selectedItem.query}</p>
                )}
              </div>
              <ChatMessage
                message={{
                  id: selectedItem.id,
                  type: 'ai',
                  content: selectedItem.response,
                  timestamp: new Date(selectedItem.timestamp),
                }}
              />
            </div>
          ) : (
            <div className="h-full flex items-center justify-center">
              <div className="text-center">
                <Eye className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                <p className="text-gray-600">Select an item to view details</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
