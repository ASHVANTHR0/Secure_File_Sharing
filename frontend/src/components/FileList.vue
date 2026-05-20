<template>
  <div class="file-list">
    <!-- Toast notification -->
    <Transition name="toast">
      <div v-if="toast.show" class="toast" :class="toast.type">
        <svg v-if="toast.type === 'success'" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
        <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
        {{ toast.message }}
      </div>
    </Transition>

    <!-- Empty state -->
    <div v-if="!files.length" class="empty-state">
      <div class="empty-icon">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>
          <polyline points="13 2 13 9 20 9"/>
        </svg>
      </div>
      <p class="empty-title">{{ isOwner ? 'No files yet' : 'No shared files' }}</p>
      <p class="empty-sub">{{ isOwner ? 'Upload a file to get started' : 'Files shared with you will appear here' }}</p>
    </div>

    <!-- File rows -->
    <TransitionGroup v-else name="file-list" tag="div" class="file-rows">
      <div v-for="file in files" :key="file.id" class="file-row">
        <!-- File type icon -->
        <div class="file-icon" :style="{ background: fileColor(file).bg, borderColor: fileColor(file).border }">
          <span class="file-ext">{{ fileExt(file.original_name) }}</span>
        </div>

        <!-- File info -->
        <div class="file-info">
          <span class="file-name">{{ file.original_name }}</span>
          <span class="file-size">{{ formatSize(file.size) }}</span>
        </div>

        <!-- Actions -->
        <div class="file-actions">
          <!-- Download -->
          <button class="action-btn download-btn" @click="downloadFile(file)" title="Download">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
              <polyline points="7 10 12 15 17 10"/>
              <line x1="12" y1="15" x2="12" y2="3"/>
            </svg>
            <span>Download</span>
          </button>

          <!-- Delete (owner only) -->
          <template v-if="isOwner">
            <button
              class="action-btn delete-btn"
              :class="{ confirming: deleteConfirm[file.id] }"
              @click="handleDelete(file)"
              title="Delete"
            >
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"/>
                <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
                <path d="M10 11v6M14 11v6"/>
                <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
              </svg>
              <span>{{ deleteConfirm[file.id] ? 'Confirm?' : 'Delete' }}</span>
            </button>
          </template>

          <!-- Share (owner only) -->
          <template v-if="isOwner">
            <button
              class="action-btn share-btn"
              :class="{ active: shareOpen[file.id] }"
              @click="toggleShare(file.id)"
              title="Share"
            >
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="18" cy="5" r="3"/>
                <circle cx="6" cy="12" r="3"/>
                <circle cx="18" cy="19" r="3"/>
                <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/>
                <line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
              </svg>
              <span>Share</span>
            </button>

            <Transition name="expand">
              <div v-if="shareOpen[file.id]" class="share-panel" @click.stop>
                <input
                  v-model="shareUsernames[file.id]"
                  type="text"
                  placeholder="Enter username…"
                  class="share-input"
                  @keyup.enter="shareFile(file)"
                  :ref="el => { if (el && shareOpen[file.id]) el.focus() }"
                />
                <button class="share-submit" @click="shareFile(file)">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <line x1="22" y1="2" x2="11" y2="13"/>
                    <polygon points="22 2 15 22 11 13 2 9 22 2"/>
                  </svg>
                </button>
              </div>
            </Transition>
          </template>
        </div>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { fileApi } from '../api/files';

const props = defineProps({ files: Array, isOwner: Boolean });
const emit = defineEmits(['refresh']);

const shareUsernames = reactive({});
const shareOpen = reactive({});
const deleteConfirm = reactive({});
const deleteTimers = {};
let toastTimer = null;

const toast = ref({ message: '', type: 'success', show: false });

const showToast = (message, type = 'success') => {
  if (toastTimer) clearTimeout(toastTimer);
  toast.value = { message, type, show: true };
  toastTimer = setTimeout(() => { toast.value.show = false; }, 3000);
};

const toggleShare = (fileId) => {
  shareOpen[fileId] = !shareOpen[fileId];
  if (!shareOpen[fileId]) shareUsernames[fileId] = '';
};

const formatSize = (bytes) => {
  if (!bytes) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
};

const fileExt = (name) => {
  const parts = name?.split('.') ?? [];
  return parts.length > 1 ? parts.pop().toUpperCase().slice(0, 4) : 'FILE';
};

const fileColor = (file) => {
  const ext = fileExt(file.original_name).toLowerCase();
  const map = {
    pdf:  { bg: 'rgba(239,68,68,.12)',   border: 'rgba(239,68,68,.25)' },
    doc:  { bg: 'rgba(59,130,246,.12)',  border: 'rgba(59,130,246,.25)' },
    docx: { bg: 'rgba(59,130,246,.12)',  border: 'rgba(59,130,246,.25)' },
    xls:  { bg: 'rgba(34,197,94,.12)',   border: 'rgba(34,197,94,.25)' },
    xlsx: { bg: 'rgba(34,197,94,.12)',   border: 'rgba(34,197,94,.25)' },
    png:  { bg: 'rgba(167,139,250,.12)', border: 'rgba(167,139,250,.25)' },
    jpg:  { bg: 'rgba(167,139,250,.12)', border: 'rgba(167,139,250,.25)' },
    jpeg: { bg: 'rgba(167,139,250,.12)', border: 'rgba(167,139,250,.25)' },
    gif:  { bg: 'rgba(167,139,250,.12)', border: 'rgba(167,139,250,.25)' },
    mp4:  { bg: 'rgba(251,146,60,.12)',  border: 'rgba(251,146,60,.25)' },
    mp3:  { bg: 'rgba(34,211,238,.12)',  border: 'rgba(34,211,238,.25)' },
    zip:  { bg: 'rgba(251,191,36,.12)',  border: 'rgba(251,191,36,.25)' },
    rar:  { bg: 'rgba(251,191,36,.12)',  border: 'rgba(251,191,36,.25)' },
    txt:  { bg: 'rgba(148,163,184,.1)',  border: 'rgba(148,163,184,.2)' },
  };
  return map[ext] ?? { bg: 'rgba(99,102,241,.12)', border: 'rgba(99,102,241,.25)' };
};

const handleDelete = async (file) => {
  if (!deleteConfirm[file.id]) {
    deleteConfirm[file.id] = true;
    deleteTimers[file.id] = setTimeout(() => { deleteConfirm[file.id] = false; }, 3000);
    return;
  }
  clearTimeout(deleteTimers[file.id]);
  deleteConfirm[file.id] = false;
  try {
    await fileApi.delete(file.id);
    showToast(`"${file.original_name}" deleted`);
    emit('refresh');
  } catch (err) {
    showToast(err.response?.data?.detail || 'Delete failed', 'error');
  }
};

const downloadFile = async (file) => {
  try {
    await fileApi.download(file.id, file.original_name);
    showToast(`"${file.original_name}" downloaded`);
  } catch (err) {
    showToast(err.response?.data?.detail || 'Download failed', 'error');
  }
};

const shareFile = async (file) => {
  const username = shareUsernames[file.id]?.trim();
  if (!username) return;
  try {
    await fileApi.share(file.id, username);
    showToast(`Shared with ${username}`);
    shareUsernames[file.id] = '';
    shareOpen[file.id] = false;
    emit('refresh');
  } catch (err) {
    showToast(err.response?.data?.detail || 'Sharing failed', 'error');
  }
};
</script>

<style scoped>
.file-list { position: relative; }

/* ── Toast ───────────────────────────────── */
.toast {
  position: fixed; bottom: 24px; right: 24px; z-index: 100;
  display: flex; align-items: center; gap: 8px;
  padding: 12px 18px; border-radius: var(--radius);
  font-size: 13px; font-weight: 500; backdrop-filter: blur(12px);
  box-shadow: var(--shadow-md);
}
.toast.success { background: rgba(20,40,20,.9); border: 1px solid rgba(34,197,94,.3); color: #86efac; }
.toast.error   { background: rgba(40,12,18,.9); border: 1px solid rgba(244,63,94,.3); color: #fda4af; }

/* ── Empty state ─────────────────────────── */
.empty-state {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  padding: 56px 24px; text-align: center;
}
.empty-icon {
  width: 60px; height: 60px;
  border-radius: var(--radius-lg);
  background: rgba(255,255,255,.04); border: 1px solid var(--border);
  display: flex; align-items: center; justify-content: center;
  color: var(--text-faint); margin-bottom: 16px;
}
.empty-title { font-size: 15px; font-weight: 600; color: var(--text); margin-bottom: 4px; }
.empty-sub   { font-size: 13px; color: var(--text-muted); }

/* ── File rows ───────────────────────────── */
.file-rows { display: flex; flex-direction: column; gap: 2px; }

.file-row {
  display: flex; align-items: center; gap: 14px;
  padding: 12px 16px; border-radius: var(--radius);
  border: 1px solid transparent;
  transition: background var(--t), border-color var(--t);
  flex-wrap: wrap;
}
.file-row:hover {
  background: var(--card-hover);
  border-color: var(--border);
}

.file-icon {
  flex-shrink: 0;
  width: 42px; height: 42px;
  border-radius: 10px; border: 1px solid;
  display: flex; align-items: center; justify-content: center;
}
.file-ext { font-size: 10px; font-weight: 700; letter-spacing: 0.3px; color: var(--text-muted); }

.file-info { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.file-name {
  font-size: 14px; font-weight: 500; color: var(--text);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.file-size { font-size: 12px; color: var(--text-muted); }

.file-actions { display: flex; align-items: center; gap: 8px; margin-left: auto; flex-wrap: wrap; }

/* ── Action buttons ──────────────────────── */
.action-btn {
  display: flex; align-items: center; gap: 6px;
  padding: 7px 13px;
  background: rgba(255,255,255,.05); border: 1px solid var(--border);
  border-radius: var(--radius-sm); color: var(--text-muted);
  font-size: 12px; font-weight: 500; font-family: inherit;
  cursor: pointer; white-space: nowrap;
  transition: all var(--t);
}

.download-btn:hover {
  background: rgba(34,197,94,.1); border-color: rgba(34,197,94,.3);
  color: #86efac;
}

.delete-btn:hover, .delete-btn.confirming {
  background: rgba(239,68,68,.1); border-color: rgba(239,68,68,.3);
  color: #fca5a5;
}

.share-btn:hover, .share-btn.active {
  background: rgba(99,102,241,.12); border-color: rgba(99,102,241,.3);
  color: var(--primary-light);
}

/* ── Share panel ─────────────────────────── */
.share-panel {
  display: flex; align-items: center; gap: 4px;
  overflow: hidden;
}

.share-input {
  width: 150px; padding: 7px 11px;
  background: rgba(255,255,255,.06); border: 1px solid var(--border-md);
  border-radius: var(--radius-sm); color: var(--text);
  font-size: 12px; font-family: inherit; outline: none;
  transition: border-color var(--t), box-shadow var(--t);
}
.share-input::placeholder { color: var(--text-faint); }
.share-input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 2px rgba(99,102,241,.15);
}

.share-submit {
  flex-shrink: 0; width: 30px; height: 30px;
  background: var(--gradient); border: none;
  border-radius: var(--radius-sm); color: #fff;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; transition: opacity var(--t);
}
.share-submit:hover { opacity: .85; }

/* ── File list enter/leave ───────────────── */
.file-list-enter-active, .file-list-leave-active { transition: all .25s var(--ease); }
.file-list-enter-from { opacity: 0; transform: translateY(-6px); }
.file-list-leave-to   { opacity: 0; transform: translateX(8px); }

/* ── Share panel expand ──────────────────── */
.expand-enter-active, .expand-leave-active { transition: all .22s var(--ease); }
.expand-enter-from, .expand-leave-to { opacity: 0; transform: scale(.96) translateX(-6px); }

/* ── Toast transition ────────────────────── */
.toast-enter-active { transition: all .3s cubic-bezier(.34,1.56,.64,1); }
.toast-leave-active { transition: all .2s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(10px); }
</style>
