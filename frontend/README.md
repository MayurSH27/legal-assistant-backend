# Legal Rights Assistant - Frontend

A modern, beautiful React frontend for the Legal Rights Assistant AI application.

## Features

- 🎨 **Modern UI**: Built with React, TailwindCSS, and Lucide Icons
- 💬 **Chat Interface**: Interactive conversation with AI legal assistant
- 📄 **PDF Analysis**: Upload and summarize legal documents
- 📸 **Photo OCR**: Analyze images with legal text
- ⚡ **Fast & Responsive**: Powered by Vite for lightning-fast development
- 🔄 **Real-time Updates**: Instant feedback and loading states

## Tech Stack

- **React** - UI framework
- **Vite** - Build tool and dev server
- **TailwindCSS** - Utility-first CSS framework
- **Axios** - HTTP client for API calls
- **Lucide React** - Beautiful icon library

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- Django backend running on http://127.0.0.1:8000

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at **http://localhost:3000**

### Build for Production

```bash
npm run build
npm run preview
```

## Usage

### Ask a Question
1. Click on the "Ask Question" tab
2. Type your legal situation in the input field
3. Press Enter or click Send
4. View AI-generated response with rights, next steps, and references

### Summarize PDF
1. Click on the "PDF Summary" tab
2. Click to upload or drag a PDF file
3. Wait for analysis
4. View summary, rights, solution, and next steps

### Analyze Photo
1. Click on the "Photo Analysis" tab
2. Upload a JPG/PNG image with legal text
3. Wait for OCR and analysis
4. View extracted content and legal guidance

## API Integration

The frontend connects to the Django backend at `http://127.0.0.1:8000/api` with these endpoints:

- `POST /api/analyze/` - Analyze legal situation
- `POST /api/summarize-pdf/` - Summarize PDF document
- `POST /api/analyze-photo/` - Analyze photo with OCR

## Customization

### Changing API URL

Edit `src/App.jsx`:
```javascript
const API_BASE_URL = 'http://your-backend-url/api';
```

### Styling

TailwindCSS configuration is in `tailwind.config.js`. Custom styles can be added to `src/index.css`.

## License

Part of the Legal Rights Assistant project.
