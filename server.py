#!/usr/bin/env python3
"""
Video URL Extractor Server (Python + Flask)
This server bypasses CORS restrictions and extracts video URLs from file-hosting sites
"""

from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# ========== CONFIGURATION ==========
PORT = 3000
REQUEST_TIMEOUT = 15  # seconds

# ========== UTILITY FUNCTIONS ==========

def get_browser_headers():
    """Return realistic browser headers to avoid detection"""
    return {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0'
    }

def extract_video_url(html, page_url):
    """
    Extract video URL from HTML content using multiple strategies
    
    Args:
        html: The HTML content to parse
        page_url: The original page URL for context
        
    Returns:
        The extracted video URL or None
    """
    soup = BeautifulSoup(html, 'html.parser')
    
    # Strategy 1: Look for video/source tags
    video_tag = soup.find('video')
    if video_tag:
        src = video_tag.get('src') or (video_tag.find('source') and video_tag.find('source').get('src'))
        if src:
            print('✅ Found video in <video> tag')
            return urljoin(page_url, src)
    
    # Strategy 2: Search for video URLs in script tags
    script_tags = soup.find_all('script')
    
    patterns = [
        # Standard video URLs
        r'(https?://[^\s"\'<>]+\.(?:mp4|m3u8|webm|ogg)(?:\?[^\s"\'<>]*)?)',
        # File URLs in quotes
        r'["\']([^"\']*\.(?:mp4|m3u8|webm|ogg)(?:\?[^"\']*)?)["\']',
        # Source or file properties
        r'(?:source|file|src):\s*["\']([^"\']+)["\']',
        # Video URLs with common patterns
        r'(?:video_url|videoUrl|stream_url|streamUrl):\s*["\']([^"\']+)["\']'
    ]
    
    for script in script_tags:
        script_content = script.string or ''
        
        for pattern in patterns:
            matches = re.finditer(pattern, script_content, re.IGNORECASE)
            for match in matches:
                url = match.group(1) if match.lastindex else match.group(0)
                if url and ('.mp4' in url or '.m3u8' in url or '.webm' in url):
                    print(f'✅ Found video URL in script tag: {url}')
                    return urljoin(page_url, url)
    
    # Strategy 3: Look for data attributes
    data_video = (
        soup.find(attrs={'data-video': True}) or
        soup.find(attrs={'data-src': True}) or
        soup.find(attrs={'data-file': True})
    )
    
    if data_video:
        url = data_video.get('data-video') or data_video.get('data-src') or data_video.get('data-file')
        if url:
            print('✅ Found video in data attribute')
            return urljoin(page_url, url)
    
    # Strategy 4: Search entire HTML for video URLs
    html_patterns = [
        r'(https?://[^\s"\'<>]+\.mp4(?:\?[^\s"\'<>]*)?)',
        r'(https?://[^\s"\'<>]+\.m3u8(?:\?[^\s"\'<>]*)?)',
        r'(https?://[^\s"\'<>]+\.webm(?:\?[^\s"\'<>]*)?)'
    ]
    
    for pattern in html_patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            url = match.group(1)
            print(f'✅ Found video URL in HTML content: {url}')
            return url
    
    # Strategy 5: Look for iframe with video sources
    iframe = soup.find('iframe', src=re.compile(r'embed|player', re.IGNORECASE))
    if iframe and iframe.get('src'):
        print('⚠️ Found iframe embed, may need recursive extraction')
        return urljoin(page_url, iframe['src'])
    
    print('❌ No video URL found')
    return None

# ========== API ENDPOINTS ==========

@app.route('/')
def index():
    """Serve the main HTML file"""
    return send_from_directory('.', 'index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Video URL Extractor Server is running',
        'timestamp': time.time()
    })

@app.route('/api/extract', methods=['POST'])
def extract_video():
    """
    Extract video URL from a page
    POST /api/extract
    Body: { "url": "https://example.com/video-page" }
    """
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({
            'success': False,
            'error': 'URL is required'
        }), 400
    
    url = data['url']
    print(f'\n🔍 Extraction request received for: {url}')
    
    # Validate URL format
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError('Invalid URL')
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Invalid URL format'
        }), 400
    
    try:
        # Fetch the page
        print('📡 Fetching page content...')
        response = requests.get(
            url,
            headers=get_browser_headers(),
            timeout=REQUEST_TIMEOUT,
            allow_redirects=True
        )
        response.raise_for_status()
        
        html = response.text
        print(f'✅ Page fetched successfully ({len(html)} bytes)')
        
        # Extract video URL
        print('🔎 Searching for video URL...')
        video_url = extract_video_url(html, url)
        
        if video_url:
            print(f'✅ Video URL extracted: {video_url}')
            return jsonify({
                'success': True,
                'videoUrl': video_url,
                'method': 'extracted',
                'originalUrl': url
            })
        else:
            print('⚠️ No direct video URL found, returning embed fallback')
            return jsonify({
                'success': False,
                'error': 'Could not extract video URL',
                'fallback': 'embed',
                'embedUrl': url,
                'message': 'Try using iframe embed mode'
            })
    
    except requests.exceptions.Timeout:
        print('❌ Request timeout')
        return jsonify({
            'success': False,
            'error': 'Request timeout - website took too long to respond'
        }), 408
    
    except requests.exceptions.ConnectionError:
        print('❌ Connection error')
        return jsonify({
            'success': False,
            'error': 'Website not found or unreachable'
        }), 404
    
    except requests.exceptions.HTTPError as e:
        print(f'❌ HTTP error: {e}')
        return jsonify({
            'success': False,
            'error': f'HTTP error: {response.status_code}'
        }), response.status_code
    
    except Exception as e:
        print(f'❌ Extraction error: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Failed to extract video URL',
            'details': str(e)
        }), 500

@app.route('/api/proxy', methods=['GET'])
def proxy_video():
    """
    Proxy endpoint to stream video (helps with CORS on video files)
    GET /api/proxy?url=<video_url>
    """
    url = request.args.get('url')
    
    if not url:
        return 'URL parameter is required', 400
    
    try:
        print(f'🎥 Proxying video: {url}')
        
        # Get video stream
        parsed_url = urlparse(url)
        response = requests.get(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': f'{parsed_url.scheme}://{parsed_url.netloc}'
            },
            stream=True,
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        
        # Create streaming response
        def generate():
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    yield chunk
        
        # Set headers
        headers = {
            'Content-Type': response.headers.get('Content-Type', 'video/mp4'),
            'Accept-Ranges': 'bytes',
            'Cache-Control': 'public, max-age=3600'
        }
        
        if 'Content-Length' in response.headers:
            headers['Content-Length'] = response.headers['Content-Length']
        
        return Response(generate(), headers=headers)
    
    except Exception as e:
        print(f'❌ Proxy error: {str(e)}')
        return f'Failed to proxy video: {str(e)}', 500

# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

# ========== START SERVER ==========

if __name__ == '__main__':
    print('\n╔════════════════════════════════════════════════╗')
    print('║   🎬 Video URL Extractor Server Started       ║')
    print('╚════════════════════════════════════════════════╝')
    print(f'\n🌐 Server running at: http://localhost:{PORT}')
    print(f'📝 API endpoint: http://localhost:{PORT}/api/extract')
    print(f'🔗 Proxy endpoint: http://localhost:{PORT}/api/proxy?url=<video_url>')
    print(f'💻 Open your browser to: http://localhost:{PORT}\n')
    print('Press Ctrl+C to stop the server\n')
    
    app.run(host='0.0.0.0', port=PORT, debug=True)
