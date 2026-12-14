const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('somnusDesktop', {
  isElectron: true,
  loadDiskMirror: () => ipcRenderer.invoke('somnus:load-disk-mirror'),
  saveDiskMirror: (payload) => ipcRenderer.invoke('somnus:save-disk-mirror', payload),
  getStoragePath: () => ipcRenderer.invoke('somnus:get-storage-path')
});

function isSomnusStorageKey(k) {
  return typeof k === 'string' && /^(snoopuron_|somnus_|mouse_nrem_|somapup_|sleepsnoopy_)/.test(k);
}

// Automatically hydrate & mirror all Somnus localStorage keys (including multi-user AES-256-GCM vaults) to %APPDATA%/Somnus/
window.addEventListener('DOMContentLoaded', async () => {
  try {
    const disk = await ipcRenderer.invoke('somnus:load-disk-mirror');
    if (disk && typeof disk === 'object') {
      let hydrated = false;
      for (const [k, v] of Object.entries(disk)) {
        if (isSomnusStorageKey(k) && typeof v === 'string' && localStorage.getItem(k) === null) {
          localStorage.setItem(k, v);
          hydrated = true;
        }
      }
      if (hydrated && !sessionStorage.getItem('somnus_hydrated_once')) {
        sessionStorage.setItem('somnus_hydrated_once', '1');
        window.location.reload();
        return;
      }
    }
  } catch (e) {}

  let timer = null;
  const origSetItem = Storage.prototype.setItem;
  const origRemoveItem = Storage.prototype.removeItem;
  function scheduleFlush() {
    if (timer) clearTimeout(timer);
    timer = setTimeout(() => {
      const snapshot = {};
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (isSomnusStorageKey(k)) {
          snapshot[k] = localStorage.getItem(k);
        }
      }
      ipcRenderer.invoke('somnus:save-disk-mirror', snapshot).catch(() => {});
    }, 350);
  }
  Storage.prototype.setItem = function(k, v) {
    origSetItem.apply(this, arguments);
    if (isSomnusStorageKey(k)) scheduleFlush();
  };
  Storage.prototype.removeItem = function(k) {
    origRemoveItem.apply(this, arguments);
    if (isSomnusStorageKey(k)) scheduleFlush();
  };
});
