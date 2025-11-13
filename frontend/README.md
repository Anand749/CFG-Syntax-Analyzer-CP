# CFG Parser Frontend

Modern, interactive web interface for the Context-Free Grammar Parser.

## Quick Start

### Option 1: Direct File Access
1. Start the backend server:
   ```bash
   # From project root
   start_server.bat
   ```
2. Open `index.html` directly in your web browser

### Option 2: Local Server (Recommended)
1. Start the backend server (see above)
2. Serve the frontend:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
3. Visit: http://localhost:8080

## Features

- **Interactive Expression Input** with real-time validation
- **Animated Parse Tree Visualization** using D3.js
- **Multiple Themes** (Default, Dark, Neon, Pastel)
- **Animation Controls** (Play, Pause, Reset, Speed adjustment)
- **Responsive Design** for all screen sizes
- **Keyboard Shortcuts** (Ctrl+Enter to parse)
- **Local Storage** for user preferences

## Browser Compatibility

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## Architecture

- **HTML5** with semantic structure
- **CSS3** with custom properties and animations
- **Vanilla JavaScript** with ES6+ features
- **D3.js v7** for data visualization
- **Font Awesome** for icons
- **Google Fonts** for typography