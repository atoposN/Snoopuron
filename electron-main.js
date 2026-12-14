const { app, BrowserWindow, shell, protocol, net, ipcMain } = require('electron');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

// Register privileged 'app://somnus' scheme BEFORE app is ready so WebCrypto (AES-256-GCM),
// localStorage, and live scholarly HTTPS fetches operate inside a true Secure Context.
protocol.registerSchemesAsPrivileged([
  {
    scheme: 'app',
    privileges: {
      standard: true,
      secure: true,
      supportFetchAPI: true,
      corsEnabled: true,
      stream: true
    }
  }
]);

function getMirrorFilePath() {
  return path.join(app.getPath('userData'), 'somnus_desktop_storage.json');
}

ipcMain.handle('somnus:get-storage-path', () => getMirrorFilePath());

ipcMain.handle('somnus:load-disk-mirror', () => {
  try {
    const p = getMirrorFilePath();
    if (fs.existsSync(p)) {
      return JSON.parse(fs.readFileSync(p, 'utf8'));
    }
  } catch (e) {}
  return null;
});

ipcMain.handle('somnus:save-disk-mirror', (_event, payload) => {
  try {
    const p = getMirrorFilePath();
    fs.mkdirSync(path.dirname(p), { recursive: true });
    fs.writeFileSync(p, JSON.stringify(payload, null, 2), 'utf8');
    return { ok: true, path: p };
  } catch (e) {
    return { ok: false, error: String(e) };
  }
});

function createWindow() {
  const iconPath = process.platform === 'win32'
    ? path.join(__dirname, 'build', 'icon.ico')
    : path.join(__dirname, 'build', 'icon.png');

  const win = new BrowserWindow({
    width: 1420,
    height: 920,
    minWidth: 960,
    minHeight: 640,
    title: 'Somnus — Global Neuroscience & PhD Research Commons',
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    backgroundColor: '#FAF9F6',
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, 'electron-preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      spellcheck: false
    }
  });

  win.setMenuBarVisibility(false);
  win.loadURL('app://somnus/index.html');

  // Open external scholarly / DOI / textbook URLs in the user's default system browser
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (url && /^https?:\/\//i.test(url)) {
      shell.openExternal(url);
    }
    return { action: 'deny' };
  });

  win.webContents.on('will-navigate', (event, url) => {
    if (url && !url.startsWith('app://somnus')) {
      event.preventDefault();
      if (/^https?:\/\//i.test(url)) {
        shell.openExternal(url);
      }
    }
  });
}

app.whenReady().then(() => {
  const docsRoot = path.resolve(__dirname, 'docs');
  const vendorRoot = path.resolve(__dirname, 'build', 'vendor');
  const VENDOR_REWRITES = [
    ['https://cdn.tailwindcss.com/3.4.17', 'tailwind-3.4.17.js'],
    ['https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js', 'chart-4.4.1.min.js'],
    ['https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js', 'lucide-0.460.0.min.js'],
    ['https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js', 'katex-0.16.11.min.js'],
    ['https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js', 'katex-auto-render-0.16.11.min.js']
  ];

  protocol.handle('app', (request) => {
    const u = new URL(request.url);
    let relPath = decodeURIComponent(u.pathname || '/index.html');
    if (relPath.startsWith('/__vendor/')) {
      const vName = path.basename(relPath);
      const vFile = path.join(vendorRoot, vName);
      if (fs.existsSync(vFile)) {
        return new Response(fs.readFileSync(vFile), {
          headers: { 'Content-Type': 'application/javascript; charset=utf-8' }
        });
      }
      return new Response('Not found', { status: 404 });
    }
    if (relPath === '/' || relPath === '') relPath = '/index.html';
    if (relPath === '/index.html') {
      let html = fs.readFileSync(path.join(docsRoot, 'index.html'), 'utf8');
      for (const [remoteUrl, localName] of VENDOR_REWRITES) {
        if (fs.existsSync(path.join(vendorRoot, localName))) {
          html = html.replace(remoteUrl, 'app://somnus/__vendor/' + localName);
        }
      }
      return new Response(html, {
        headers: { 'Content-Type': 'text/html; charset=utf-8' }
      });
    }
    const safeTarget = path.resolve(docsRoot, '.' + relPath);
    if (!safeTarget.startsWith(docsRoot)) {
      return new Response('Forbidden', { status: 403 });
    }
    const finalFile = fs.existsSync(safeTarget) ? safeTarget : path.join(docsRoot, 'index.html');
    return net.fetch(pathToFileURL(finalFile).toString());
  });

  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
