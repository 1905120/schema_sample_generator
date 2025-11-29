// ============================================
// CONFIGURATION - UPDATE THESE URLs
// ============================================
const CONFIG = {
    getFilesUrl: '/api/files',              // GET: Returns list of files
    getFileContentUrl: '/api/files/',       // GET: Returns file content (append filename)
    createSampleUrl: '/api/create-sample'   // POST: Create sample endpoint
};

// State
let currentFile = null;
let currentFileContent = '';
let files = [];

// DOM Elements
var fileList;
var fileName;
var fileContent;
var createSampleBtn;
var responseContent;
var responseStatus;
var refreshBtn;
var menuToggle;
var sidebar;
var content;

// Initialize
document.addEventListener('DOMContentLoaded', function () {
    // Get DOM elements after page loads
    fileList = document.getElementById('fileList');
    fileName = document.getElementById('fileName');
    fileContent = document.getElementById('fileContent');
    createSampleBtn = document.getElementById('createSampleBtn');
    responseContent = document.getElementById('responseContent');
    responseStatus = document.getElementById('responseStatus');
    refreshBtn = document.getElementById('refreshBtn');
    menuToggle = document.getElementById('menuToggle');
    sidebar = document.querySelector('.sidebar');
    content = document.querySelector('.content');
    
    // Load files
    loadFiles();

    // Event Listeners
    if (createSampleBtn) {
        createSampleBtn.addEventListener('click', createSample);
    }
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadFiles);
    }
    if (menuToggle) {
        menuToggle.addEventListener('click', toggleMenu);
    }
});

// Toggle menu visibility
function toggleMenu() {
    if (sidebar && content) {
        sidebar.classList.toggle('hidden');
        content.classList.toggle('expanded');
    }
}

// Load files from directory
function loadFiles() {
    fileList.innerHTML = '<div class="loading">Loading files...</div>';
    
    // XMLHttpRequest for file list
    var xhr = new XMLHttpRequest();
    xhr.open('GET', CONFIG.getFilesUrl, true);
    
    xhr.onload = function() {
        if (xhr.status >= 200 && xhr.status < 300) {
            try {
                files = JSON.parse(xhr.responseText);
                
                if (files.length === 0) {
                    fileList.innerHTML = '<div class="placeholder">No files found</div>';
                    return;
                }
                
                renderFileList(files);
            } catch (error) {
                console.error('Error parsing files:', error);
                fileList.innerHTML = '<div class="error-message">Error parsing file list</div>';
            }
        } else {
            fileList.innerHTML = '<div class="error-message">Error loading files</div>';
        }
    };
    
    xhr.onerror = function() {
        fileList.innerHTML = '<div class="error-message">Network error loading files</div>';
    };
    
    xhr.send();
}

// Build tree structure from file paths
function buildTree(files) {
    var tree = {};
    
    for (var i = 0; i < files.length; i++) {
        var path = files[i];
        var parts = path.split(/[\/\\]/); // Split by / or \
        var current = tree;
        
        for (var j = 0; j < parts.length; j++) {
            var part = parts[j];
            if (!current[part]) {
                current[part] = {};
            }
            
            // If this is the last part, it's a file
            if (j === parts.length - 1) {
                current[part].__isFile = true;
                current[part].__fullPath = path;
            }
            
            current = current[part];
        }
    }
    
    return tree;
}

// Check if node has children (is a folder)
function hasChildren(node) {
    for (var key in node) {
        if (!key.startsWith('__')) {
            return true;
        }
    }
    return false;
}

// Render tree structure
function renderTree(tree, container, level) {
    level = level || 0;
    
    var keys = Object.keys(tree).sort();
    
    for (var i = 0; i < keys.length; i++) {
        var key = keys[i];
        if (key.startsWith('__')) continue; // Skip metadata
        
        var node = tree[key];
        var isFile = node.__isFile;
        var fullPath = node.__fullPath;
        var isFolder = hasChildren(node);
        
        if (isFile && !isFolder) {
            // Render file (leaf node)
            var fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.style.paddingLeft = (15 + level * 20) + 'px';
            fileItem.setAttribute('data-filename', fullPath);
            fileItem.innerHTML = '<span class="file-icon">📄</span><span>' + escapeHtml(key) + '</span>';
            
            (function(path) {
                fileItem.addEventListener('click', function() {
                    loadFileContent(path);
                });
            })(fullPath);
            
            container.appendChild(fileItem);
        } else if (isFolder) {
            // Render folder - use closure to capture correct folderContent
            (function(currentNode, currentKey, currentLevel) {
                var folderItem = document.createElement('div');
                folderItem.className = 'folder-item';
                folderItem.style.paddingLeft = (15 + currentLevel * 20) + 'px';
                folderItem.innerHTML = '<span class="folder-icon">📁</span><span class="folder-name">' + escapeHtml(currentKey) + '</span>';
                
                var folderContent = document.createElement('div');
                folderContent.className = 'folder-content';
                folderContent.style.display = 'none';
                
                folderItem.addEventListener('click', function(e) {
                    e.stopPropagation();
                    var icon = this.querySelector('.folder-icon');
                    if (folderContent.style.display === 'none') {
                        folderContent.style.display = 'block';
                        icon.textContent = '📂';
                    } else {
                        folderContent.style.display = 'none';
                        icon.textContent = '📁';
                    }
                });
                
                container.appendChild(folderItem);
                container.appendChild(folderContent);
                
                // Recursively render children
                renderTree(currentNode, folderContent, currentLevel + 1);
            })(node, key, level);
        }
    }
}

// Render file list
function renderFileList(files) {
    fileList.innerHTML = '';
    
    var tree = buildTree(files);
    renderTree(tree, fileList, 0);
    syncSiderBarWidths();
}

function syncSiderBarWidths() {
    document.querySelector('.sidebar-header').style.width = document.querySelector('.file-list').offsetWidth + 'px';
}


// Load file content
function loadFileContent(file) {
    currentFile = file;
    currentFileContent = '';
    
    // Update UI
    fileName.textContent = file;
    fileContent.innerHTML = '<div class="loading">Loading content...</div>';
    createSampleBtn.disabled = false;
    
    // Update active state
    var allItems = document.querySelectorAll('.file-item');
    for (var i = 0; i < allItems.length; i++) {
        allItems[i].classList.remove('active');
        if (allItems[i].getAttribute('data-filename') === file) {
            allItems[i].classList.add('active');
        }
    }
    
    // XMLHttpRequest for file content
    var xhr = new XMLHttpRequest();
    xhr.open('GET', CONFIG.getFileContentUrl + encodeURIComponent(file), true);
    
    xhr.onload = function() {
        if (xhr.status >= 200 && xhr.status < 300) {
            currentFileContent = xhr.responseText;
            fileContent.innerHTML = '<pre>' + escapeHtml(currentFileContent) + '</pre>';
        } else {
            fileContent.innerHTML = '<div class="error-message">Error loading file content</div>';
        }
    };
    
    xhr.onerror = function() {
        fileContent.innerHTML = '<div class="error-message">Network error loading file</div>';
    };
    
    xhr.send();
}

// Create sample - POST request
function createSample() {
    if (!currentFile) {
        return;
    }
    
    // Update UI
    responseStatus.textContent = 'Loading...';
    responseStatus.className = 'status-badge loading';
    responseContent.innerHTML = '<div class="loading">Sending request...</div>';
    createSampleBtn.disabled = true;
    
    // Prepare POST data
    var postData = JSON.stringify({
        fileName: currentFile,
        content: currentFileContent,
        timestamp: new Date().toISOString()
    });
    
    // XMLHttpRequest for POST
    var xhr = new XMLHttpRequest();
    xhr.open('POST', CONFIG.createSampleUrl, true);
    xhr.setRequestHeader('Content-Type', 'application/json');
    
    xhr.onload = function() {
        createSampleBtn.disabled = false;
        
        if (xhr.status >= 200 && xhr.status < 300) {
            // Success
            responseStatus.textContent = 'Success (' + xhr.status + ')';
            responseStatus.className = 'status-badge success';
            
            try {
                var data = JSON.parse(xhr.responseText);
                responseContent.innerHTML = '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
            } catch (error) {
                responseContent.innerHTML = '<pre>' + escapeHtml(xhr.responseText) + '</pre>';
            }
        } else {
            // Error
            responseStatus.textContent = 'Error (' + xhr.status + ')';
            responseStatus.className = 'status-badge error';
            
            try {
                var data = JSON.parse(xhr.responseText);
                responseContent.innerHTML = '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
            } catch (error) {
                responseContent.innerHTML = '<div class="error-message">Error: ' + escapeHtml(xhr.responseText) + '</div>';
            }
        }
    };
    
    xhr.onerror = function() {
        createSampleBtn.disabled = false;
        responseStatus.textContent = 'Error';
        responseStatus.className = 'status-badge error';
        responseContent.innerHTML = '<div class="error-message">Network error</div>';
    };
    
    xhr.send(postData);
}

// Utility function to escape HTML
function escapeHtml(text) {
    var div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

window.addEventListener('resize', syncSiderBarWidths);


const header = document.querySelector('.sidebar-header');

const ro = new ResizeObserver(entries => {
    for (let entry of entries) {
        const newWidth = entry.contentRect.width;
        header.style.width = newWidth + 'px';     // sync width
        console.log("Width changed:", newWidth);
    }
});
if (fileList){
    ro.observe(fileList);
}
