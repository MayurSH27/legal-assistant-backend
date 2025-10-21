import { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Sparkles } from 'lucide-react';
import axios from 'axios';
import ChatMessage from '../components/ChatMessage';

const API_BASE_URL = `${import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'}/api`;

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputText.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputText,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/analyze/`, {
        situation: inputText,
      });

      const aiMessage = {
        id: Date.now() + 1,
        type: 'ai',
        content: response.data,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, aiMessage]);
      
      // Save to localStorage for history
      const history = JSON.parse(localStorage.getItem('chatHistory') || '[]');
      history.unshift({
        id: Date.now(),
        query: inputText,
        response: response.data,
        timestamp: new Date().toISOString(),
      });
      localStorage.setItem('chatHistory', JSON.stringify(history.slice(0, 50)));
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: { error: error.response?.data?.error || 'Failed to get response' },
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-8 py-6 shadow-sm">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <Sparkles className="w-6 h-6 text-blue-600" />
              Legal Rights Assistant
            </h1>
            <p className="text-sm text-gray-600 mt-1">
              Ask questions about your legal rights and get instant guidance
            </p>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-xs text-gray-500">Conversations</p>
              <p className="text-lg font-bold text-blue-600">{messages.filter(m => m.type === 'user').length}</p>
            </div>
          </div>
        </div>
      </header>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-8 py-6 bg-gradient-to-b from-gray-50 to-white">
        {messages.length === 0 ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center max-w-2xl">
              <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center mx-auto mb-6">
                <Sparkles className="w-10 h-10 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-800 mb-4">
                Welcome to Legal Rights Assistant
              </h2>
              <p className="text-gray-600 mb-8 leading-relaxed">
                I'm here to help you understand your legal rights and provide actionable guidance.
                Describe your situation, and I'll provide you with:
              </p>
              <div className="grid grid-cols-2 gap-4 text-left">
                <div className="bg-blue-50 p-4 rounded-lg border border-blue-100">
                  <p className="font-semibold text-blue-900">⚖️ Your Rights</p>
                  <p className="text-sm text-blue-700 mt-1">Clear explanation of your legal rights</p>
                </div>
                <div className="bg-green-50 p-4 rounded-lg border border-green-100">
                  <p className="font-semibold text-green-900">➡️ Next Steps</p>
                  <p className="text-sm text-green-700 mt-1">Actionable steps you can take</p>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg border border-purple-100">
                  <p className="font-semibold text-purple-900">🧩 Solutions</p>
                  <p className="text-sm text-purple-700 mt-1">Practical solutions to your problem</p>
                </div>
                <div className="bg-indigo-50 p-4 rounded-lg border border-indigo-100">
                  <p className="font-semibold text-indigo-900">📚 References</p>
                  <p className="text-sm text-indigo-700 mt-1">Verified legal facts and sources</p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="max-w-5xl mx-auto">
            {messages.map((message) => (
              <ChatMessage key={message.id} message={message} />
            ))}
            {isLoading && (
              <div className="flex items-center gap-3 text-blue-600 mb-4">
                <Loader2 className="w-5 h-5 animate-spin" />
                <span className="text-sm">Analyzing your situation...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 px-8 py-6 shadow-lg">
        <div className="max-w-5xl mx-auto">
          <div className="flex gap-3">
            <textarea
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Describe your legal situation... (Press Enter to send)"
              className="flex-1 px-4 py-3 border border-gray-300 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-200 outline-none transition-all resize-none"
              rows="2"
              disabled={isLoading}
            />
            <button
              onClick={handleSendMessage}
              disabled={isLoading || !inputText.trim()}
              className="px-8 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl hover:from-blue-700 hover:to-indigo-700 disabled:from-gray-300 disabled:to-gray-300 disabled:cursor-not-allowed transition-all flex items-center gap-2 font-medium shadow-lg hover:shadow-xl"
            >
              <Send className="w-5 h-5" />
              Send
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-2">
            💡 Tip: Be specific about your situation for better guidance
          </p>
        </div>
      </div>
    </div>
  );
}
