# Legal Rights Assistant - Merged Full-Stack Application

A complete full-stack AI-powered legal assistant with user authentication, personalized dashboard, and comprehensive legal guidance features.

## 🎯 Overview

This project merges two applications:
- **legal_assistant_ver2**: Django REST API backend with AI legal assistant
- **lega_ass_dashbrd**: User authentication and dashboard features

The result is a unified web application with:
- ✅ User authentication (login/signup)
- ✅ Personalized user profiles with age-based legal guidance
- ✅ AI-powered legal chat assistant
- ✅ PDF document analysis
- ✅ Photo OCR and legal text analysis
- ✅ Modern React dashboard with protected routes
- ✅ Beautiful UI with TailwindCSS

---

## 🏗️ Architecture

### Backend (Django + Django REST Framework)
- **Authentication**: Token-based authentication with user profiles
- **User Model**: Extended with age groups for personalized legal guidance
- **API Endpoints**: Legal analysis, document processing, user management
- **Database**: SQLite (development) with migrations for User, UserProfile, and Token models

### Frontend (React + Vite)
- **Authentication Flow**: Login → Protected Dashboard → Logout
- **Context API**: Global auth state management
- **Protected Routes**: All main features require authentication
- **Modern UI**: Glass morphism, gradients, responsive design

---

## 📁 Project Structure

```
legal_assistant_ver2/
├── backend/                    # Django settings
├── api/                        # Django REST API app
│   ├── models.py              # UserProfile, Article, Source models
│   ├── serializers.py         # Auth + API serializers
│   ├── views.py               # Auth + Legal assistant endpoints
│   └── urls.py                # API routing
├── frontend/                   # React + Vite app
│   ├── src/
│   │   ├── context/           # AuthContext for global state
│   │   ├── components/        # Layout, ProtectedRoute
│   │   ├── pages/             # All page components
│   │   │   ├── LoginPage.jsx
│   │   │   ├── SignupPage.jsx
│   │   │   ├── ProfilePage.jsx
│   │   │   ├── ChatPage.jsx
│   │   │   ├── DocumentsPage.jsx
│   │   │   └── PhotosPage.jsx
│   │   └── App.jsx            # Main routing with AuthProvider
│   └── package.json
├── db.sqlite3                 # SQLite database
├── manage.py                  # Django CLI
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Step 1: Backend Setup

```bash
# Navigate to project root
cd legal_assistant_ver2

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install Python dependencies
pip install -r requirements.txt

# Configure environment variables in .env
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key
MODEL_PROVIDER=groq  # or ollama

# Run migrations (already done, but safe to run again)
python manage.py migrate

# Start Django server
python manage.py runserver
```

Backend will run at: **http://127.0.0.1:8000**

### Step 2: Frontend Setup

```bash
# Open a new terminal
cd legal_assistant_ver2/frontend

# Install Node dependencies
npm install

# Start development server
npm run dev
```

Frontend will run at: **http://localhost:5173** (or the port Vite assigns)

---

## 🔐 Authentication Flow

### 1. **Sign Up** (`/signup`)
- Create account with email, password, name, and date of birth
- Date of birth determines age group for personalized legal guidance
- Auto-login after successful registration

### 2. **Sign In** (`/login`)
- Email and password authentication
- Token stored in localStorage
- Redirects to dashboard on success

### 3. **Protected Dashboard**
All main pages require authentication:
- Chat Assistant
- Documents
- Photo Analysis
- History
- Profile
- Settings

### 4. **Logout**
- Clears authentication token
- Redirects to login page

---

## 📡 API Endpoints

### Authentication Endpoints
- **POST** `/api/auth/register/` - Create new user account
- **POST** `/api/auth/login/` - Login with email/password
- **POST** `/api/auth/logout/` - Logout (requires token)
- **GET** `/api/auth/user/` - Get current user profile (requires token)

### Legal Assistant Endpoints
- **POST** `/api/analyze/` - Analyze legal situation
- **POST** `/api/summarize-pdf/` - Summarize PDF document
- **POST** `/api/analyze-photo/` - Analyze photo with OCR
- **GET** `/api/search/?q=query` - Search legal articles

---

## 🎨 Features

### User Profile
- **Personal Information**: Name, email, date of birth
- **Age Group Classification**: 
  - Minor (< 18)
  - Young Adult (18-29)
  - Adult (30-59)
  - Senior (60+)
- **Account Details**: Member since, username

### AI Legal Assistant
- Natural language legal questions
- Structured responses with:
  - Summary of situation
  - Your legal rights
  - Next steps
  - Fact verification with sources
- Age-appropriate legal guidance

### Document Analysis
- PDF upload and summarization
- Extract key legal points
- Rights and action steps

### Photo Analysis
- OCR text extraction from images
- Legal analysis of extracted text
- Document photos (contracts, notices, etc.)

---

## 🔧 Configuration

### Backend Settings (`backend/settings.py`)
- **CORS**: Allows all origins (development only)
- **Authentication**: Token + Session authentication
- **Database**: SQLite for development

### Frontend Auth Context (`src/context/AuthContext.jsx`)
- Manages user state globally
- Handles login, register, logout
- Token management with axios interceptors

### Environment Variables (`.env`)
```env
GEMINI_API_KEY=your_key
GROQ_API_KEY=your_key
MODEL_PROVIDER=groq  # or ollama
GROQ_MODEL=llama-3.1-8b-instant
OLLAMA_MODEL=llama3.2:3b
```

---

## 🎯 User Journey

1. **Visit App** → Redirected to `/login`
2. **Create Account** → `/signup` with personal details
3. **Auto Login** → Redirected to `/` (Chat page)
4. **Explore Features**:
   - Ask legal questions in Chat
   - Upload PDFs in Documents
   - Analyze photos in Photo Analysis
   - View profile with age group
5. **Logout** → Returns to login page

---

## 🛠️ Development Tips

### Adding New Protected Pages
1. Create page component in `frontend/src/pages/`
2. Add route in `App.jsx` inside the protected `<Route path="/">` block
3. Add navigation link in `Layout.jsx`

### Modifying User Profile
- Update `api/models.py` → UserProfile model
- Create migration: `python manage.py makemigrations`
- Apply migration: `python manage.py migrate`
- Update serializer in `api/serializers.py`

### Customizing AI Responses
- Edit `PROMPT_TEMPLATE` in `api/views.py`
- Modify response parsing logic in `LegalAssistantView`

---

## 📦 Dependencies

### Backend
- Django 4.2.7
- Django REST Framework
- djangorestframework-authtoken
- django-cors-headers
- PyMuPDF (PDF processing)
- Pytesseract (OCR)
- BeautifulSoup4 (Web scraping)
- requests, python-dotenv

### Frontend
- React 18
- React Router DOM
- Axios
- Lucide React (icons)
- TailwindCSS
- Vite

---

## 🔒 Security Notes

⚠️ **Development Mode**: 
- CORS allows all origins
- Debug mode enabled
- Default Django secret key (change for production)
- Passwords not encrypted in transit (use HTTPS in production)

✅ **Production Recommendations**:
- Set `DEBUG=False`
- Configure specific CORS origins
- Use environment variables for secrets
- Deploy with HTTPS (SSL/TLS)
- Use PostgreSQL or MySQL
- Implement rate limiting
- Add email verification

---

## 🎨 UI/UX Features

- **Glass Morphism**: Translucent cards with backdrop blur
- **Gradient Backgrounds**: Blue-indigo gradient themes
- **Responsive Design**: Works on mobile, tablet, desktop
- **Loading States**: Spinner animations during API calls
- **Error Handling**: User-friendly error messages
- **Smooth Animations**: Hover effects and transitions

---

## 🐛 Troubleshooting

### Backend Issues
```bash
# Port already in use
python manage.py runserver 8001

# Database locked
# Delete db.sqlite3 and run migrations again
python manage.py migrate

# Missing dependencies
pip install -r requirements.txt
```

### Frontend Issues
```bash
# Node modules issues
rm -rf node_modules package-lock.json
npm install

# Port conflict
# Vite will auto-assign new port

# CORS errors
# Ensure backend CORS_ALLOW_ALL_ORIGINS = True
```

### Authentication Issues
- Clear localStorage in browser DevTools
- Check token in Network tab (should have `Authorization: Token xxx`)
- Verify backend API is running at http://127.0.0.1:8000

---

## 📄 License

Educational/Personal Project

---

## 🤝 Contributing

This is a merged demonstration project. Feel free to fork and customize for your needs.

---

## ⚠️ Legal Disclaimer

This application provides general legal information and is NOT a substitute for professional legal advice. Always consult with a qualified attorney for specific legal matters.

---

## 📞 Support

For issues:
1. Check troubleshooting section
2. Review browser console for errors
3. Check Django server logs
4. Verify all dependencies are installed

---

**Built with Django REST Framework + React + Vite** 🚀
**Merged from legal_assistant_ver2 + lega_ass_dashbrd** 🔗
