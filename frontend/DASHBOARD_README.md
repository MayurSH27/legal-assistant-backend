# Legal Rights Assistant - Dashboard Frontend

A complete professional dashboard for the Legal Rights Assistant with sidebar navigation, multiple pages, and advanced features.

## 🎯 Features

### **Multi-Page Dashboard**
- **Sidebar Navigation**: Collapsible sidebar with smooth transitions
- **Route-based Navigation**: React Router for seamless page switching
- **5 Main Pages**: Chat, Documents, Photos, History, Settings

### **Chat Assistant Page** (`/`)
- Real-time AI chat interface
- Clean message bubbles with user/AI distinction
- Structured AI responses with sections:
  - Summary
  - Your Rights
  - Next Steps
  - Solutions
  - Facts & References
  - Disclaimer
- Auto-save to localStorage for history
- Message counter in header
- Smooth animations

### **Documents Page** (`/documents`)
- Drag-and-drop PDF upload
- File browser integration
- Real-time analysis progress
- AI-powered document summarization
- Visual upload area with file info
- Auto-save results to history

### **Photo Analysis Page** (`/photos`)
- Image upload with preview
- OCR text extraction
- AI analysis of legal content
- Step-by-step how-it-works guide
- Tips for best results
- Support for JPG, JPEG, PNG

### **History Page** (`/history`)
- Tabbed interface for Chat/Documents/Photos
- View past conversations and analyses
- Delete individual items
- Clear entire history by category
- Detailed view panel
- Timestamp tracking

### **Settings Page** (`/settings`)
- API configuration display
- Data & Privacy toggles
- Storage usage monitoring
- Notification preferences
- About section with version info

## 🎨 UI/UX Highlights

### **Design System**
- **Color Palette**: Professional blue-indigo gradient theme
- **Typography**: System fonts with proper hierarchy
- **Spacing**: Consistent 8px grid system
- **Shadows**: Layered depth with multiple shadow levels

### **Components**
- **Layout**: Responsive sidebar with collapse/expand
- **ChatMessage**: Reusable message component with text cleaning
- **Glass Effect**: Frosted glass morphism design
- **Smooth Animations**: Slide-in and fade-in effects

### **Navigation**
- Active route highlighting
- Icon + label navigation
- Collapsible sidebar (64px collapsed, 256px expanded)
- Settings at bottom of sidebar

### **Responsive Design**
- Full-height layout (100vh)
- Overflow handling for long content
- Flexible grid systems
- Mobile-ready structure

## 📁 File Structure

```
frontend/src/
├── App.jsx                 # Router configuration
├── index.css              # Global styles + Tailwind
├── components/
│   ├── Layout.jsx         # Main layout with sidebar
│   └── ChatMessage.jsx    # Reusable message component
└── pages/
    ├── ChatPage.jsx       # Chat assistant interface
    ├── DocumentsPage.jsx  # PDF analysis page
    ├── PhotosPage.jsx     # Photo OCR page
    ├── HistoryPage.jsx    # History viewer
    └── SettingsPage.jsx   # Settings & preferences
```

## 🚀 Getting Started

### Run the Dashboard

```bash
cd frontend
npm run dev
```

Dashboard runs at: **http://localhost:3001**

### Navigate Between Pages

- **`/`** - Chat Assistant (Home)
- **`/documents`** - PDF Document Analysis
- **`/photos`** - Photo Analysis
- **`/history`** - View History
- **`/settings`** - Settings & Configuration

## 🔧 Technical Details

### **Dependencies**
- `react-router-dom` - Client-side routing
- `axios` - HTTP requests to Django backend
- `lucide-react` - Icon library
- `tailwindcss` - Utility-first CSS
- `clsx` - Conditional class names

### **State Management**
- React hooks (`useState`, `useEffect`, `useRef`)
- localStorage for persistence
- No external state library needed

### **API Integration**
All pages connect to Django backend at `http://127.0.0.1:8000/api`:
- `POST /analyze/` - Chat messages
- `POST /summarize-pdf/` - PDF uploads
- `POST /analyze-photo/` - Photo uploads

### **Data Persistence**
localStorage keys:
- `chatHistory` - Chat conversations (max 50)
- `documentHistory` - PDF analyses (max 50)
- `photoHistory` - Photo analyses (max 50)

## 🎨 Customization

### Change Theme Colors

Edit `tailwind.config.js`:
```javascript
colors: {
  primary: {
    600: '#your-color',
    700: '#your-darker-color',
  }
}
```

### Modify Sidebar

Edit `src/components/Layout.jsx`:
- Add/remove navigation items in `navItems` array
- Change sidebar width: `w-64` (expanded) / `w-20` (collapsed)
- Customize colors in gradient classes

### Add New Pages

1. Create page component in `src/pages/NewPage.jsx`
2. Import in `App.jsx`
3. Add route: `<Route path="new" element={<NewPage />} />`
4. Add nav item in `Layout.jsx`

## 📊 Features by Page

### Chat Page
✅ Real-time messaging  
✅ Auto-scroll to latest  
✅ Loading states  
✅ Error handling  
✅ Message counter  
✅ Save to history  

### Documents Page
✅ Drag & drop upload  
✅ File validation  
✅ Upload progress  
✅ Result display  
✅ Feature cards  
✅ Save to history  

### Photos Page
✅ Image preview  
✅ File size display  
✅ Clear/reset  
✅ How-it-works guide  
✅ Tips section  
✅ Save to history  

### History Page
✅ 3-tab interface  
✅ Item list with delete  
✅ Detail view panel  
✅ Clear all button  
✅ Timestamp display  
✅ Click to expand  

### Settings Page
✅ API config display  
✅ Connection status  
✅ Privacy toggles  
✅ Storage monitor  
✅ About section  

## 🔐 Security Notes

- All data stored in localStorage (client-side only)
- No authentication implemented (add if needed)
- API calls use Axios for error handling
- File upload validation on frontend
- CORS configured in backend

## 🚧 Future Enhancements

Potential additions:
- [ ] Dark mode toggle
- [ ] Export history to JSON
- [ ] Print conversation feature
- [ ] Advanced search in history
- [ ] User authentication
- [ ] Cloud sync for history
- [ ] Multi-language support
- [ ] Voice input for chat

## 📝 Code Quality

- **Clean Code**: Consistent formatting
- **Reusable Components**: DRY principle
- **PropTypes**: TypeScript recommended for production
- **Error Boundaries**: Add for production
- **Performance**: Optimized with React.memo if needed

## 🎯 Best Practices Used

✅ Component composition  
✅ Custom hooks potential  
✅ Semantic HTML  
✅ Accessibility considerations  
✅ Responsive design  
✅ Loading states  
✅ Error handling  
✅ Clean code structure  

## 📱 Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS/Android)

## 🐛 Troubleshooting

**Sidebar not showing icons?**
- Check Lucide React import
- Verify icon names are correct

**Routes not working?**
- Ensure React Router DOM is installed
- Check BrowserRouter wrapper in App.jsx

**Styles not applying?**
- Run `npm install` to ensure TailwindCSS is installed
- Check PostCSS config

**API errors?**
- Verify Django backend is running on port 8000
- Check CORS settings in Django

---

**Built with ❤️ for Legal Rights Assistant v2**
