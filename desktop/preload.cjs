const { contextBridge, ipcRenderer } = require('electron')

contextBridge.exposeInMainWorld('nexaplyx', {
  request: (action, payload) => ipcRenderer.invoke('nexaplyx:request', action, payload),
})
