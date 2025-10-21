import { User, Bot } from 'lucide-react';

export default function ChatMessage({ message }) {
  const cleanText = (text) => {
    if (!text) return '';
    return String(text)
      .replace(/\*+/g, '')
      .replace(/^[•\-*]+\s*/gm, '')
      .replace(/^\d+\.\s*/gm, '')
      .replace(/^[•\-*]\s*$/gm, '')
      .replace(/^\s*\*+\s*$/gm, '')
      .trim();
  };

  if (message.type === 'user') {
    return (
      <div className="flex justify-end mb-4 animate-slideIn">
        <div className="flex items-start gap-3 max-w-2xl">
          <div className="bg-blue-600 text-white px-6 py-3 rounded-2xl rounded-tr-sm shadow-lg">
            <p className="text-sm leading-relaxed">{message.content}</p>
          </div>
          <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
            <User className="w-5 h-5 text-blue-600" />
          </div>
        </div>
      </div>
    );
  }

  if (message.type === 'error') {
    return (
      <div className="mb-4">
        <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-lg">
          <p className="text-red-700 font-medium">❌ {message.content.error}</p>
        </div>
      </div>
    );
  }

  const data = message.content;

  return (
    <div className="flex justify-start mb-4 animate-slideIn">
      <div className="flex items-start gap-3 max-w-3xl">
        <div className="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center flex-shrink-0">
          <Bot className="w-5 h-5 text-white" />
        </div>
        <div className="bg-white rounded-2xl rounded-tl-sm shadow-xl p-6 space-y-4 border border-gray-100">
          {/* Summary */}
          {data.summary && (
            <div>
              <h4 className="text-sm font-bold text-gray-500 uppercase tracking-wide mb-2">
                📝 Summary
              </h4>
              <p className="text-gray-800 leading-relaxed">{cleanText(data.summary)}</p>
            </div>
          )}

          {/* Image Content */}
          {data.image_content && (
            <div>
              <h4 className="text-sm font-bold text-gray-500 uppercase tracking-wide mb-2">
                📸 Image Analysis
              </h4>
              <p className="text-gray-700 leading-relaxed">{cleanText(data.image_content)}</p>
            </div>
          )}

          {/* Rights */}
          {data.rights && data.rights.length > 0 && (
            <div className="bg-blue-50 rounded-lg p-4 border-l-4 border-blue-500">
              <h4 className="text-sm font-bold text-blue-900 uppercase tracking-wide mb-3 flex items-center gap-2">
                ⚖️ Your Rights
              </h4>
              <ul className="space-y-2">
                {data.rights.map((right, idx) => {
                  const cleaned = cleanText(right);
                  if (!cleaned) return null;
                  return (
                    <li key={idx} className="flex gap-2 text-gray-800">
                      <span className="text-blue-600 font-bold mt-1">•</span>
                      <span className="leading-relaxed">{cleaned}</span>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}

          {/* Next Steps */}
          {data.next_steps && data.next_steps.length > 0 && (
            <div className="bg-green-50 rounded-lg p-4 border-l-4 border-green-500">
              <h4 className="text-sm font-bold text-green-900 uppercase tracking-wide mb-3 flex items-center gap-2">
                ➡️ Next Steps
              </h4>
              <ul className="space-y-2">
                {data.next_steps.map((step, idx) => {
                  const cleaned = cleanText(step);
                  if (!cleaned) return null;
                  return (
                    <li key={idx} className="flex gap-2 text-gray-800">
                      <span className="text-green-600 font-bold mt-1">•</span>
                      <span className="leading-relaxed">{cleaned}</span>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}

          {/* Solution */}
          {data.solution && data.solution.length > 0 && (
            <div className="bg-purple-50 rounded-lg p-4 border-l-4 border-purple-500">
              <h4 className="text-sm font-bold text-purple-900 uppercase tracking-wide mb-3">
                🧩 Solution
              </h4>
              <ul className="space-y-2">
                {data.solution.map((sol, idx) => {
                  const cleaned = cleanText(sol);
                  if (!cleaned) return null;
                  return (
                    <li key={idx} className="flex gap-2 text-gray-800">
                      <span className="text-purple-600 font-bold mt-1">•</span>
                      <span className="leading-relaxed">{cleaned}</span>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}

          {/* Facts & References */}
          {data.facts && data.facts.length > 0 && (
            <div>
              <h4 className="text-sm font-bold text-gray-500 uppercase tracking-wide mb-3">
                📚 Facts & References
              </h4>
              <div className="space-y-2">
                {data.facts.map((fact, idx) => (
                  <div key={idx} className="bg-indigo-50 p-3 rounded-lg border border-indigo-100">
                    <p className="font-semibold text-gray-900 text-sm">{cleanText(fact.title)}</p>
                    <p className="text-xs text-gray-600 mt-1">{cleanText(fact.point)}</p>
                    <a
                      href={fact.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs text-blue-600 hover:underline mt-1 inline-block font-medium"
                    >
                      View Source →
                    </a>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Disclaimer */}
          {data.disclaimer && (
            <div className="border-t pt-4 mt-4">
              <div className="bg-amber-50 border border-amber-200 rounded-lg p-3">
                <p className="text-xs text-amber-900 flex items-start gap-2">
                  <span className="font-bold">⚠️</span>
                  <span>{data.disclaimer}</span>
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
