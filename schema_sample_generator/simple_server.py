#!/usr/bin/env python3
"""
Simple HTTP Server for File Viewer UI
Pure Python - No external dependencies needed
"""

import http.server
import socketserver
import json
import os
import urllib.parse
from pathlib import Path
from schema_sample_builder import generate_sample

PORT = 8080

# CONFIGURE THIS - Directory containing your files
FILES_DIRECTORY = os.path.join(os.path.dirname(__file__), 'files')


class FileViewerHandler(http.server.SimpleHTTPRequestHandler):
    
    def do_GET(self):
        # API: Get list of files
        if self.path == '/api/files':
            self.send_json_response(self.get_file_list())
        
        # API: Get file content
        elif self.path.startswith('/api/files/'):
            filename = urllib.parse.unquote(self.path.replace('/api/files/', ''))
            self.send_file_content(filename)
        
        # Serve static files (HTML, CSS, JS)
        else:
            super().do_GET()
    
    def do_POST(self):
        # API: Create sample
        if self.path == '/api/create-sample':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                response = self.create_sample(data)
                self.send_json_response(response)
            except Exception as e:
                self.send_json_response({'error': str(e)}, status=500)
        else:
            self.send_json_response({'error': 'Not found'}, status=404)
    
    def get_file_list(self):
        """Get list of files in the directory (including subdirectories)"""
        try:
            # Create directory if it doesn't exist
            if not os.path.exists(FILES_DIRECTORY):
                os.makedirs(FILES_DIRECTORY)
                # Create sample files
                self.create_sample_files()
            
            files = []
            for root, dirs, filenames in os.walk(FILES_DIRECTORY):
                for filename in filenames:
                    # Get relative path from FILES_DIRECTORY
                    full_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(full_path, FILES_DIRECTORY)
                    files.append(rel_path)
            
            print(f"Found {len(files)} files:")
            for f in sorted(files):
                print(f"  - {f}")
            
            return sorted(files)
        except Exception as e:
            print(f"Error reading files: {e}")
            return []
    
    def send_file_content(self, filename):
        """Send content of a specific file"""
        try:
            file_path = os.path.join(FILES_DIRECTORY, filename)
            
            # Security check - prevent directory traversal
            if not os.path.abspath(file_path).startswith(os.path.abspath(FILES_DIRECTORY)):
                self.send_json_response({'error': 'Access denied'}, status=403)
                return
            
            if not os.path.exists(file_path):
                self.send_json_response({'error': 'File not found'}, status=404)
                return
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
            
        except Exception as e:
            self.send_json_response({'error': str(e)}, status=500)
    
    def create_sample(self, data):
        """Handle create sample POST request"""
        import time
        
        # Simulate processing
        if "content" in data:
            time.sleep(0.5)
            if isinstance(data["content"], str):
                data["content"] = json.loads(data["content"])
            sample = generate_sample(data["content"])
            return sample
        else:
            raise Exception("Missing Schema")
        
    def send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def get_timestamp(self):
        """Get current timestamp in ISO format"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def create_sample_files(self):
        """Create sample files for testing"""
        samples = {
            'sample1.txt': 'This is sample file 1\nLine 2\nLine 3\nYou can edit this file!',
            'sample2.json': json.dumps({
                'message': 'Sample JSON file',
                'data': [1, 2, 3],
                'nested': {'key': 'value'}
            }, indent=2),
            'sample3.xml': '<?xml version="1.0"?>\n<root>\n  <item>Sample XML</item>\n  <item>Another item</item>\n</root>',
            'sample4.log': '2025-11-20 10:00:00 INFO Starting application\n2025-11-20 10:00:01 DEBUG Loading configuration\n2025-11-20 10:00:02 INFO Application started',
            'docs/readme.md': '# Documentation\n\nThis is a sample readme file in a subfolder.',
            'docs/guide.txt': 'User Guide\n\nStep 1: Open the application\nStep 2: Select a file',
            'config/settings.json': json.dumps({'port': 8080, 'debug': True}, indent=2),
            'logs/app.log': '2025-11-20 Application log\nINFO: Started\nDEBUG: Processing',
            'logs/error.log': 'ERROR: Sample error\nERROR: Another error'
        }
        
        for filename, content in samples.items():
            file_path = os.path.join(FILES_DIRECTORY, filename)
            # Create subdirectories if needed
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        print(f"Created sample files in {FILES_DIRECTORY}")


def run_server():
    """Start the HTTP server"""
    
    # Ensure files directory exists
    if not os.path.exists(FILES_DIRECTORY):
        os.makedirs(FILES_DIRECTORY)
        print(f"Created directory: {FILES_DIRECTORY}")
    
    with socketserver.TCPServer(("", PORT), FileViewerHandler) as httpd:
        print("=" * 50)
        print(f"Server running at http://localhost:{PORT}")
        print(f"Files directory: {FILES_DIRECTORY}")
        print("=" * 50)
        print("\nPress Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped")


if __name__ == "__main__":
    run_server()
