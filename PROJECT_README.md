# Legal Rights Assistant v2

A full-stack AI-powered legal assistant application that helps users understand their legal rights and get actionable guidance.

## 🌟 Overview

This project combines a Django REST backend with a modern React frontend to provide:
- **AI Legal Guidance**: Get answers to legal questions in simple language
- **PDF Document Analysis**: Upload and summarize legal documents
- **Photo OCR**: Extract and analyze text from legal photos
- **Fact Verification**: Scrape and cite relevant legal sources
- **Multi-Model Support**: Groq API or local Ollama integration

## 📁 Project Structure

```
legal_assistant_ver2/
├── backend/              # Django settings and configuration
├── api/                  # Django REST API app
│   ├── views.py         # API endpoints
│   ├── models.py        # Database models
│   ├── services/        # Business logic (scraping, etc.)
│   └── scraper/         # Web scraping utilities
├── frontend/            # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx     # Main React component
│   │   └── index.css   # TailwindCSS styles
│   └── vite.config.js  # Vite configuration
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables (API keys)
```

## 🚀 Quick Start

### Backend (Django)

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment variables** in `.env`:
```env
GEMINI_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
MODEL_PROVIDER=groq  # or ollama
```

3. **Run migrations**:
```bash
python manage.py migrate
```

4. **Start Django server**:
```bash
python manage.py runserver
```

Backend runs at: **http://127.0.0.1:8000**

### Frontend (React)

1. **Navigate to frontend**:
```bash
cd frontend
```

2. **Install Node dependencies**:
```bash
npm install
```

3. **Start development server**:
```bash
npm run dev
```

Frontend runs at: **http://localhost:3000**

## 🎯 Features

### Chat Interface
- Ask legal questions in natural language
- Get structured responses with:
  - Summary of the situation
  - Your legal rights
  - Next steps to take
  - Verified facts and references
  - Legal disclaimer

### PDF Analysis
- Upload PDF legal documents
- AI extracts and summarizes content
- Provides rights, next steps, and solutions
- Supports up to 10,000 characters extraction

### Photo OCR
- Upload JPG/PNG images with legal text
- OCR extracts text using Pytesseract
- AI analyzes and provides legal guidance
- Ideal for contracts, notices, letters

### Web Scraping
- On-demand scraping of legal resources
- Cached articles for faster retrieval
- Automatic fact-checking and citation
- Supports multiple legal sources

## 🛠️ Tech Stack

### Backend
- **Django 4.2.7** - Web framework
- **Django REST Framework** - API development
- **PyMuPDF** - PDF processing
- **Pytesseract** - OCR for photos
- **BeautifulSoup4** - Web scraping
- **Google Generative AI / Groq** - AI models

### Frontend
- **React 18** - UI library
- **Vite** - Build tool
- **TailwindCSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

## 📡 API Endpoints

### POST /api/analyze/
Analyze a legal situation
```json
{
  "situation": "Someone is threatening me online..."
}
```

### POST /api/summarize-pdf/
Summarize PDF document
```
FormData: { file: <PDF file> }
```

### POST /api/analyze-photo/
Analyze photo with OCR
```
FormData: { file: <JPG/PNG file> }
```

### GET /api/search/?q=query
Search cached legal articles
```
Query parameter: q=keyword
```

## 🔧 Configuration

### AI Model Provider

Edit `.env` to choose your AI provider:

**Groq (Cloud)**:
```env
MODEL_PROVIDER=groq
GROQ_API_KEY=your_groq_key
GROQ_MODEL=llama-3.1-8b-instant
```

**Ollama (Local)**:
```env
MODEL_PROVIDER=ollama
OLLAMA_MODEL=llama3.2:3b
```

### CORS Configuration

Backend allows frontend at `http://localhost:3000` by default. Modify `backend/settings.py` to add more origins.

## 🎨 UI Features

- **Glass Morphism Design**: Modern, translucent UI elements
- **Gradient Backgrounds**: Beautiful blue-indigo gradients
- **Responsive Layout**: Works on desktop and mobile
- **Tab Navigation**: Switch between chat, PDF, and photo modes
- **Loading States**: Visual feedback during API calls
- **Error Handling**: User-friendly error messages
- **Smooth Animations**: Hover effects and transitions

## 📝 Usage Examples

### Example 1: Legal Question
**User**: "My landlord won't return my security deposit"

**AI Response**:
- Summary of the situation
- Rights: Tenant rights, security deposit laws
- Next Steps: Send written notice, contact tenant board
- Facts: Links to relevant tenant protection laws

### Example 2: PDF Summary
**Upload**: Rental agreement PDF

**AI Response**:
- Summary of key terms
- Your rights as tenant
- Important clauses to note
- Action steps and considerations

### Example 3: Photo Analysis
**Upload**: Photo of eviction notice

**AI Response**:
- Extracted text from image
- Legal analysis of the notice
- Your rights regarding eviction
- Immediate steps to take

## 🔒 Security Notes

- Never hardcode API keys
- Use environment variables for sensitive data
- CORS is configured for development only
- Implement authentication for production
- Sanitize user inputs
- Validate file uploads

## 🚀 Deployment

### Frontend
```bash
cd frontend
npm run build
# Deploy dist/ folder to hosting (Netlify, Vercel, etc.)
```

### Backend
- Configure production database (PostgreSQL recommended)
- Set `DEBUG=False` in Django settings
- Use gunicorn or uwsgi for production server
- Configure proper CORS and CSRF settings
- Use environment variables for all secrets

## 📄 License

Educational/Personal Project

## 🤝 Contributing

This is a personal project. Feel free to fork and customize for your needs.

## 📞 Support

For issues or questions, refer to the documentation or create an issue in the repository.

---

**⚠️ Important Disclaimer**: This application provides general legal information and is not a substitute for professional legal advice. Always consult with a qualified attorney for specific legal matters.
