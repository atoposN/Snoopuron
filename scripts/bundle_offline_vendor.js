#!/usr/bin/env node
/**
 * Caches frontend UI libraries (Tailwind CSS, Chart.js, Lucide Icons) into build/vendor/
 * before packaging the Electron Windows .exe so the installed desktop app works 100% offline.
 */
const fs = require('fs');
const https = require('https');
const path = require('path');

const VENDOR_DIR = path.join(__dirname, '..', 'build', 'vendor');
fs.mkdirSync(VENDOR_DIR, { recursive: true });

const ASSETS = [
  {
    name: 'tailwind-3.4.17.js',
    urls: ['https://cdn.tailwindcss.com/3.4.17']
  },
  {
    name: 'chart-4.4.1.min.js',
    urls: [
      'https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js',
      'https://unpkg.com/chart.js@4.4.1/dist/chart.umd.min.js'
    ]
  },
  {
    name: 'katex-0.16.11.min.js',
    urls: ['https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js']
  },
  {
    name: 'katex-auto-render-0.16.11.min.js',
    urls: ['https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js']
  },
  {
    name: 'lucide-0.460.0.min.js',
    urls: [
      'https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js',
      'https://cdn.jsdelivr.net/npm/lucide@0.460.0/dist/umd/lucide.min.js'
    ]
  }
];

function fetchUrl(url, redirectsLeft = 5) {
  return new Promise((resolve, reject) => {
    const req = https.get(url, { timeout: 15000, headers: { 'User-Agent': 'Somnus-Desktop-Builder/2.1' } }, (res) => {
      if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
        if (redirectsLeft <= 0) return reject(new Error('Too many redirects'));
        const nextUrl = new URL(res.headers.location, url).toString();
        res.resume();
        return resolve(fetchUrl(nextUrl, redirectsLeft - 1));
      }
      if (res.statusCode !== 200) {
        res.resume();
        return reject(new Error('HTTP ' + res.statusCode + ' for ' + url));
      }
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve(Buffer.concat(chunks)));
    });
    req.on('error', reject);
    req.on('timeout', () => {
      req.destroy();
      reject(new Error('Timeout fetching ' + url));
    });
  });
}

(async () => {
  for (const asset of ASSETS) {
    const dest = path.join(VENDOR_DIR, asset.name);
    if (fs.existsSync(dest) && fs.statSync(dest).size > 1024) {
      console.log('[Vendor] Cached:', asset.name);
      continue;
    }
    let ok = false;
    for (const u of asset.urls) {
      try {
        console.log('[Vendor] Downloading', asset.name, 'from', u);
        const buf = await fetchUrl(u);
        if (buf.length > 1024) {
          fs.writeFileSync(dest, buf);
          console.log('[Vendor] Saved', asset.name, '(' + buf.length + ' bytes)');
          ok = true;
          break;
        }
      } catch (err) {
        console.warn('[Vendor] Mirror warning:', err.message);
      }
    }
    if (!ok) {
      console.warn('[Vendor] Could not pre-bundle', asset.name, '— desktop app will fall back to live CDN when online.');
    }
  }
})();
