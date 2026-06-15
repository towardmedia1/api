// ========== PRODUCTION TERABOX VIDEO PLAYER SERVER ==========
// Designed for public deployment with cookie-based authentication

const express = require('express');
const axios = require('axios');
const cheerio = require('cheerio');
const cors = require('cors');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// ========== MIDDLEWARE ==========
app.use(cors());
app.use(express.json());
app.use(express.static('public'));

// ========== CONFIGURATION ==========

// TeraBox account cookies from environment variables or config
// Format: "COOKIE_NAME=value; COOKIE_NAME2=value2"
const TERABOX_COOKIES = process.env.TERABOX_COOKIES || '';

// User-Agent rotation pool
const USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0'
];

// Request counter for user-agent rotation
let requestCount = 0;

// ========== UTILITY FUNCTIONS ==========

/**
 * Get rotating user agent
 */
function getRotatingUserAgent() {
    const agent = USER_AGENTS[requestCount % USER_AGENTS.length];
    requestCount++;
    return agent;
}

/**
 * Build production-grade browser headers with cookies
 */
function buildProductionHeaders(url = '', includeCookies = true) {
    const userAgent = getRotatingUserAgent();
    
    const headers = {
        'User-Agent': userAgent,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache',
        'DNT': '1'
    };

    // Add cookies if available and requested
    if (includeCookies && TERABOX_COOKIES) {
        headers['Cookie'] = TERABOX_COOKIES;
    }

    // Add referer if URL provided
    if (url) {
        headers['Referer'] = 'https://www.terabox.com/';
        headers['Origin'] = 'https://www.terabox.com';
    }

    return headers;
}

/**
 * Normalize TeraBox URL to main domain
 */
function normalizeTeraBoxUrl(url) {
    const mirrorDomains = [
        'teraboxapp.com',
        '1024terabox.com',
        'terabox.tech',
        'teraboxlink.com',
        '4funbox.com',
        'mirrobox.com',
        'momerybox.com',
        'teraboxshare.com',
        '1024tera.com'
    ];
    
    let normalizedUrl = url;
    for (const domain of mirrorDomains) {
        const regex = new RegExp(`://${domain.replace('.', '\\.')}`, 'gi');
        normalizedUrl = normalizedUrl.replace(regex, '://www.terabox.com');
    }
    
    normalizedUrl = normalizedUrl.replace(/^http:/, 'https:');
    
    return normalizedUrl;
}

/**
 * Extract surl from TeraBox URL
 */
function extractSurl(url) {
    const patterns = [
        /\/s\/1([a-zA-Z0-9_-]+)/i,
        /\/s\/([a-zA-Z0-9_-]+)/i,
        /[?&]surl=([a-zA-Z0-9_-]+)/i,
        /\/wap\/share\/file\?surl=([a-zA-Z0-9_-]+)/i
    ];

    for (const pattern of patterns) {
        const match = url.match(pattern);
        if (match) {
            return match[1];
        }
    }

    return null;
}

/**
 * Validate session by checking if cookies are working
 */
async function validateSession() {
    if (!TERABOX_COOKIES) {
        return { valid: false, reason: 'No cookies configured' };
    }

    try {
        const response = await axios.get('https://www.terabox.com/', {
            headers: buildProductionHeaders('https://www.terabox.com/', true),
            timeout: 15000,
            maxRedirects: 5,
            validateStatus: (status) => status < 400
        });

        const isLoggedIn = response.data.includes('logout') || 
                          response.data.includes('user') ||
                          !response.data.includes('login');

        return {
            valid: isLoggedIn,
            reason: isLoggedIn ? 'Session active' : 'Session expired or invalid cookies'
        };
    } catch (error) {
        return {
            valid: false,
            reason: `Session validation error: ${error.message}`
        };
    }
}

/**
 * Extract video URL using authenticated API request
 */
async function extractVideoWithAuth(surl) {
    try {
        // TeraBox API endpoint that requires authentication
        const apiUrl = `https://www.terabox.com/share/list?app_id=250528&shorturl=${surl}&root=1`;
        
        console.log('📡 Calling authenticated API:', apiUrl);
        
        const response = await axios.get(apiUrl, {
            headers: {
                ...buildProductionHeaders('https://www.terabox.com/', true),
                'X-Requested-With': 'XMLHttpRequest',
                'Accept': 'application/json, text/plain, */*'
            },
            timeout: 30000,
            validateStatus: (status) => status < 500
        });

        if (response.status === 200 && response.data) {
            const data = response.data;
            
            // Check for authentication requirement
            if (data.errno === -9) {
                return {
                    success: false,
                    error: 'Authentication required',
                    reason: 'Session expired or invalid cookies'
                };
            }

            // Parse file list
            if (data.list && Array.isArray(data.list) && data.list.length > 0) {
                const file = data.list[0];
                
                if (file.dlink) {
                    console.log('✅ Video URL extracted via authenticated API');
                    return {
                        success: true,
                        videoUrl: file.dlink,
                        filename: file.server_filename || 'video.mp4',
                        filesize: file.size || 0,
                        thumbnail: file.thumbs?.url3 || file.thumbs?.url2 || null,
                        method: 'Authenticated API'
                    };
                }
            }
        }

        return {
            success: false,
            error: 'No video URL in API response',
            reason: 'File may not be a video or requires special permissions'
        };

    } catch (error) {
        console.error('❌ Authenticated API extraction failed:', error.message);
        return {
            success: false,
            error: 'API request failed',
            reason: error.message
        };
    }
}

/**
 * Fallback: Extract from page HTML
 */
async function extractVideoFromPage(url) {
    try {
        console.log('🔍 Attempting page scraping fallback...');
        
        const response = await axios.get(url, {
            headers: buildProductionHeaders(url, true),
            timeout: 30000,
            maxRedirects: 5,
            validateStatus: (status) => status < 500
        });

        if (response.status !== 200) {
            return {
                success: false,
                error: `Page returned status ${response.status}`
            };
        }

        const html = response.data;
        const $ = cheerio.load(html);

        // Extract from scripts
        const scriptTags = $('script').toArray();
        
        const patterns = [
            /["']dlink["']\s*:\s*["']([^"']+)["']/gi,
            /downloadUrl["']\s*:\s*["']([^"']+)["']/gi,
            /(https?:\/\/[a-zA-Z0-9\-\.]+\.terabox\.com[^\s"'<>]+\.mp4[^\s"'<>]*)/gi,
            /list["']?\s*:\s*\[{[^}]*["']dlink["']?\s*:\s*["']([^"']+)["']/gi
        ];

        for (const script of scriptTags) {
            const scriptContent = $(script).html() || '';
            
            for (const pattern of patterns) {
                const matches = [...scriptContent.matchAll(pattern)];
                for (const match of matches) {
                    const videoUrl = match[1];
                    if (videoUrl && videoUrl.includes('terabox')) {
                        const cleanUrl = videoUrl.replace(/\\u002F/g, '/').replace(/\\/g, '');
                        console.log('✅ Video URL found via page scraping');
                        return {
                            success: true,
                            videoUrl: cleanUrl,
                            method: 'Page Scraping'
                        };
                    }
                }
            }
        }

        return {
            success: false,
            error: 'No video URL found in page HTML'
        };

    } catch (error) {
        return {
            success: false,
            error: `Page scraping failed: ${error.message}`
        };
    }
}

// ========== API ENDPOINTS ==========

/**
 * Health check
 */
app.get('/api/health', async (req, res) => {
    const sessionCheck = await validateSession();
    
    res.json({
        status: 'ok',
        timestamp: new Date().toISOString(),
        session: {
            configured: !!TERABOX_COOKIES,
            valid: sessionCheck.valid,
            reason: sessionCheck.reason
        },
        userAgents: USER_AGENTS.length
    });
});

/**
 * Main streaming endpoint - Production ready
 * POST /api/stream
 * Body: { "url": "https://terabox.com/s/..." }
 */
app.post('/api/stream', async (req, res) => {
    const startTime = Date.now();
    const { url } = req.body;
    
    console.log('\n🎬 ========================================');
    console.log('🎬 STREAM REQUEST');
    console.log('🎬 ========================================');
    console.log('🔗 URL:', url);
    console.log('⏰ Time:', new Date().toISOString());
    console.log('🔑 Cookies:', TERABOX_COOKIES ? 'Configured' : 'Not configured');

    // Validation
    if (!url) {
        return res.status(400).json({
            success: false,
            error: 'URL is required'
        });
    }

    // Validate TeraBox URL
    const isTeraBox = /terabox\.com|teraboxapp\.com|1024terabox\.com/i.test(url);
    if (!isTeraBox) {
        return res.status(400).json({
            success: false,
            error: 'Invalid TeraBox URL'
        });
    }

    try {
        // Normalize URL
        const normalizedUrl = normalizeTeraBoxUrl(url);
        console.log('📌 Normalized:', normalizedUrl);

        // Extract surl
        const surl = extractSurl(normalizedUrl);
        if (!surl) {
            return res.status(400).json({
                success: false,
                error: 'Could not extract surl from URL',
                message: 'The URL format is not recognized. Please use a valid TeraBox share link.'
            });
        }

        console.log('📌 Surl:', surl);

        // Method 1: Try authenticated API (if cookies configured)
        if (TERABOX_COOKIES) {
            console.log('🔐 Method 1: Authenticated API extraction...');
            const authResult = await extractVideoWithAuth(surl);
            
            if (authResult.success) {
                const duration = Date.now() - startTime;
                console.log('✅ SUCCESS via Authenticated API');
                console.log('⏱️  Duration:', duration + 'ms');
                
                return res.json({
                    success: true,
                    videoUrl: authResult.videoUrl,
                    filename: authResult.filename,
                    filesize: authResult.filesize,
                    thumbnail: authResult.thumbnail,
                    method: authResult.method,
                    duration: duration
                });
            } else if (authResult.reason === 'Session expired or invalid cookies') {
                console.log('⚠️  Session expired - cookies need refresh');
                return res.status(401).json({
                    success: false,
                    error: 'Session expired',
                    message: 'Authentication cookies have expired. Please update TERABOX_COOKIES in environment variables.',
                    code: 'SESSION_EXPIRED'
                });
            }
            
            console.log('⚠️  Authenticated API failed, trying fallback...');
        }

        // Method 2: Fallback to page scraping
        console.log('🔍 Method 2: Page scraping fallback...');
        const scrapingResult = await extractVideoFromPage(normalizedUrl);
        
        if (scrapingResult.success) {
            const duration = Date.now() - startTime;
            console.log('✅ SUCCESS via Page Scraping');
            console.log('⏱️  Duration:', duration + 'ms');
            
            return res.json({
                success: true,
                videoUrl: scrapingResult.videoUrl,
                method: scrapingResult.method,
                duration: duration
            });
        }

        // All methods failed
        const duration = Date.now() - startTime;
        console.log('❌ FAILED - All extraction methods exhausted');
        console.log('⏱️  Duration:', duration + 'ms');
        
        return res.status(404).json({
            success: false,
            error: 'Unable to extract video URL',
            message: TERABOX_COOKIES 
                ? 'Video extraction failed. The video may require special permissions or the link may be invalid.'
                : 'Video extraction failed. For better results, configure TERABOX_COOKIES in environment variables.',
            details: [
                authResult?.error || scrapingResult.error
            ],
            code: 'EXTRACTION_FAILED'
        });

    } catch (error) {
        console.error('❌ CRITICAL ERROR:', error.message);
        console.error('📚 Stack:', error.stack);
        
        return res.status(500).json({
            success: false,
            error: 'Server error',
            message: error.message,
            code: 'SERVER_ERROR'
        });
    }
});

/**
 * Proxy video stream (optional, for CORS issues)
 */
app.get('/api/proxy', async (req, res) => {
    const { url } = req.query;
    
    if (!url) {
        return res.status(400).send('URL parameter required');
    }

    try {
        const response = await axios({
            method: 'GET',
            url: url,
            responseType: 'stream',
            headers: buildProductionHeaders('https://www.terabox.com/', false),
            timeout: 60000
        });

        res.set({
            'Content-Type': response.headers['content-type'] || 'video/mp4',
            'Accept-Ranges': 'bytes',
            'Cache-Control': 'public, max-age=3600',
            'Access-Control-Allow-Origin': '*'
        });

        if (response.headers['content-length']) {
            res.set('Content-Length', response.headers['content-length']);
        }

        response.data.pipe(res);

    } catch (error) {
        console.error('Proxy error:', error.message);
        res.status(500).json({
            success: false,
            error: 'Proxy failed',
            message: error.message
        });
    }
});

// ========== START SERVER ==========
app.listen(PORT, () => {
    console.log('\n╔════════════════════════════════════════════════╗');
    console.log('║   🎬 TeraBox Video Player - PRODUCTION       ║');
    console.log('╚════════════════════════════════════════════════╝');
    console.log(`\n🌐 Server: http://localhost:${PORT}`);
    console.log(`📝 Stream API: POST /api/stream`);
    console.log(`🔗 Proxy API: GET /api/proxy?url=<video_url>`);
    console.log(`💚 Health: GET /api/health\n`);
    console.log('🔑 Authentication:');
    console.log(`   Cookies: ${TERABOX_COOKIES ? '✅ Configured' : '⚠️  Not configured'}`);
    console.log(`   User-Agents: ${USER_AGENTS.length} in rotation\n`);
    console.log('🚀 Ready for production deployment!');
    console.log('Press Ctrl+C to stop\n');
});

// Error handlers
process.on('uncaughtException', (error) => {
    console.error('❌ Uncaught Exception:', error);
});

process.on('unhandledRejection', (error) => {
    console.error('❌ Unhandled Rejection:', error);
});
