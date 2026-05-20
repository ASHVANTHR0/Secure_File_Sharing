<template>
  <div
    class="upload-zone"
    :class="{ dragging: isDragging, uploading }"
    @dragover.prevent="isDragging = true"
    @dragleave.prevent="isDragging = false"
    @drop.prevent="handleDrop"
    @click="!uploading && fileInput.click()"
  >
    <input type="file" ref="fileInput" @change="handleFileChange" style="display:none" />

    <div class="zone-content">
      <!-- Upload icon -->
      <div class="upload-icon" :class="{ active: selectedFile }">
        <svg v-if="!uploading" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <polyline points="16 16 12 12 8 16"/>
          <line x1="12" y1="12" x2="12" y2="21"/>
          <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/>
        </svg>
        <span v-else class="spinner-upload"></span>
      </div>

      <div class="zone-text">
        <template v-if="uploading">
          <p class="zone-title">Encrypting &amp; uploading…</p>
          <p class="zone-sub">{{ selectedFile?.name }}</p>
        </template>
        <template v-else-if="selectedFile">
          <p class="zone-title">Ready to upload</p>
          <p class="zone-sub file-name">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>
              <polyline points="13 2 13 9 20 9"/>
            </svg>
            {{ selectedFile.name }}
            <span class="size-badge">{{ formatSize(selectedFile.size) }}</span>
          </p>
        </template>
        <template v-else>
          <p class="zone-title">{{ isDragging ? 'Drop to upload' : 'Drop file here or click to browse' }}</p>
          <p class="zone-sub">Files are encrypted with AES-256-GCM before storage</p>
        </template>
      </div>

      <div class="zone-actions" v-if="!uploading">
        <button v-if="selectedFile" @click.stop="uploadFile" class="btn-upload">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <polyline points="16 16 12 12 8 16"/>
            <line x1="12" y1="12" x2="12" y2="21"/>
            <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/>
          </svg>
          Upload
        </button>
        <button v-if="selectedFile" @click.stop="clearFile" class="btn-clear">Clear</button>
      </div>
    </div>

    <Transition name="toast">
      <div v-if="error" class="upload-error">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>
        </svg>
        {{ error }}
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { fileApi } from '../api/files';

const emit = defineEmits(['uploaded']);
const fileInput = ref(null);
const selectedFile = ref(null);
const uploading = ref(false);
const isDragging = ref(false);
const error = ref('');

const formatSize = (bytes) => {
  if (!bytes) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
};

const handleFileChange = (e) => {
  selectedFile.value = e.target.files[0] || null;
  error.value = '';
};

const handleDrop = (e) => {
  isDragging.value = false;
  selectedFile.value = e.dataTransfer.files[0] || null;
  error.value = '';
};

const clearFile = () => {
  selectedFile.value = null;
  if (fileInput.value) fileInput.value.value = '';
  error.value = '';
};

const uploadFile = async () => {
  if (!selectedFile.value) return;
  uploading.value = true;
  error.value = '';
  try {
    await fileApi.upload(selectedFile.value);
    clearFile();
    emit('uploaded');
  } catch (err) {
    error.value = err.response?.data?.detail || 'Upload failed. Please try again.';
  } finally {
    uploading.value = false;
  }
};
</script>

<style scoped>
.upload-zone {
  position: relative;
  border: 2px dashed var(--border-md);
  border-radius: var(--radius-lg);
  padding: 32px 24px;
  background: var(--gradient-subtle);
  cursor: pointer;
  transition: border-color var(--t), background var(--t), transform var(--t);
  user-select: none;
}
.upload-zone:hover:not(.uploading) {
  border-color: var(--primary);
  background: rgba(99,102,241,.07);
}
.upload-zone.dragging {
  border-color: var(--primary-light);
  background: rgba(99,102,241,.12);
  transform: scale(1.01);
}
.upload-zone.uploading { cursor: default; }

.zone-content {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.upload-icon {
  flex-shrink: 0;
  width: 52px; height: 52px;
  border-radius: 14px;
  background: rgba(99,102,241,.12);
  border: 1px solid rgba(99,102,241,.2);
  display: flex; align-items: center; justify-content: center;
  color: var(--primary-light);
  transition: background var(--t), transform var(--t);
}
.upload-icon.active {
  background: rgba(99,102,241,.2);
  color: var(--accent);
}
.upload-zone:hover:not(.uploading) .upload-icon,
.upload-zone.dragging .upload-icon { transform: translateY(-2px); }

.zone-text { flex: 1; min-width: 200px; }
.zone-title { font-size: 14px; font-weight: 600; color: var(--text); margin-bottom: 2px; }
.zone-sub {
  font-size: 12px; color: var(--text-muted);
  display: flex; align-items: center; gap: 5px; flex-wrap: wrap;
}

.file-name { color: var(--primary-light); font-weight: 500; }
.size-badge {
  background: rgba(99,102,241,.15); color: var(--primary-light);
  padding: 1px 7px; border-radius: 20px; font-size: 11px; font-weight: 600;
}

.zone-actions { display: flex; gap: 8px; align-items: center; margin-left: auto; }

.btn-upload {
  display: flex; align-items: center; gap: 6px;
  padding: 8px 16px;
  background: var(--gradient); border: none;
  border-radius: var(--radius-sm); color: #fff;
  font-size: 13px; font-weight: 600; font-family: inherit;
  cursor: pointer; box-shadow: var(--shadow-primary);
  transition: opacity var(--t), transform var(--t);
}
.btn-upload:hover { opacity: .88; transform: translateY(-1px); }

.btn-clear {
  padding: 8px 14px;
  background: rgba(255,255,255,.06); border: 1px solid var(--border);
  border-radius: var(--radius-sm); color: var(--text-muted);
  font-size: 13px; font-family: inherit; cursor: pointer;
  transition: background var(--t), color var(--t);
}
.btn-clear:hover { background: rgba(255,255,255,.1); color: var(--text); }

.upload-error {
  position: absolute; bottom: -38px; left: 0;
  display: flex; align-items: center; gap: 6px;
  font-size: 12px; color: #fda4af;
}

.spinner-upload {
  width: 22px; height: 22px;
  border: 2.5px solid rgba(99,102,241,.25); border-top-color: var(--primary-light);
  border-radius: 50%; animation: spin .8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.toast-enter-active { transition: all .3s cubic-bezier(.34,1.56,.64,1); }
.toast-leave-active { transition: all .2s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(4px); }
</style>
