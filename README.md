# File Viewer & Sample Creator UI

A clean web interface to view files from a directory and create samples via POST requests.

**Pure HTML, CSS, and JavaScript - No frameworks!**

## Features

- **Left Sidebar:** Lists all files from a system-defined directory
- **Right Top:** Displays selected file content with "Create Sample" button
- **Right Bottom:** Shows POST request response
- **Pure Vanilla JS:** No React, Vue, Angular, or any framework
- **XMLHttpRequest:** Classic AJAX calls, no fetch API dependencies

## Setup

### Option 1: Python Server (Recommended - No installation needed)

#### 1. Configure Directory (Optional)
Edit `simple_server.py` line 14:
```python
FILES_DIRECTORY = os.path.join(os.path.dirname(__file__), 'files')
```

Change to your directory:
```python
FILES_DIRECTORY = 'C:\\UTP\\UTP_LATEST\\Temenos\\log'
```

#### 2. Start Server
```cmd
python simple_server.py
```

#### 3. Open Browser
Navigate to: `http://localhost:8080`

### Option 2: Use Your Own Backend

Update the URLs in `script.js` (lines 4-6):
```javascript
const CONFIG = {
    getFilesUrl: '/api/files',              // Your GET files endpoint
    getFileContentUrl: '/api/files/',       // Your GET file content endpoint
    createSampleUrl: '/api/create-sample'   // Your POST endpoint
};
```

## Usage

1. **View Files:** Click any file in the left sidebar to view its content
2. **Create Sample:** Click the "Create Sample" button (top right) to send a POST request
3. **View Response:** The response appears in the bottom section
4. **Refresh:** Click the ↻ button to reload the file list

## Technology Stack

- **HTML5** - Structure
- **CSS3** - Styling (no Bootstrap, no Tailwind)
- **Vanilla JavaScript** - Logic (no jQuery, no frameworks)
- **XMLHttpRequest** - AJAX calls (classic approach)
- **Python HTTP Server** - Backend (optional, built-in Python)

## API Endpoints

### GET /api/files
Returns list of files in the directory
```json
["file1.txt", "file2.json", "file3.xml"]
```

### GET /api/files/:filename
Returns content of a specific file (plain text)

### POST /api/create-sample
Creates a sample with the current file content

**Request:**
```json
{
  "fileName": "sample.txt",
  "content": "file content here",
  "timestamp": "2025-11-20T12:00:00.000Z"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Sample created successfully",
  "data": {
    "fileName": "sample.txt",
    "processedAt": "2025-11-20T12:00:01.000Z",
    "contentLength": 100,
    "sampleId": "SAMPLE-1234567890",
    "status": "PROCESSED"
  }
}
```

## File Structure
```
.
├── index.html           # Main HTML file (pure HTML)
├── style.css            # Styling (pure CSS)
├── script.js            # Frontend logic (pure JavaScript)
├── simple_server.py     # Python backend server
├── README.md            # Documentation
└── files/               # Directory for files (auto-created)
    ├── sample1.txt
    ├── sample2.json
    ├── sample3.xml
    └── sample4.log
```

## Features

✅ No frameworks or libraries  
✅ Pure vanilla JavaScript  
✅ Works with any backend (Python, Java, Node.js, etc.)  
✅ Responsive design  
✅ Clean UI with color-coded sections  
✅ Error handling  
✅ Loading states  
✅ Status badges  

## Notes

- The Python server automatically creates a `files` directory with sample files
- Refresh button (↻) reloads the file list
- File content is displayed in a code block
- Response shows status badge (Success/Error/Loading)
- All JavaScript uses ES5 compatible syntax (no arrow functions, no async/await)
