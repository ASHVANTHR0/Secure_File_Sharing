<template>
  <div class="dashboard">

    <!-- ── Navbar ─────────────────────────────────────── -->
    <nav class="navbar">
      <div class="nav-inner">
        <div class="brand">
          <div class="brand-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M12 1L3 5v6c0 5.25 3.75 10.15 9 11.35C17.25 21.15 21 16.25 21 11V5l-9-4z"
                    fill="url(#navShield)"/>
              <defs>
                <linearGradient id="navShield" x1="3" y1="1" x2="21" y2="23">
                  <stop offset="0%" stop-color="#6366f1"/>
                  <stop offset="100%" stop-color="#a78bfa"/>
                </linearGradient>
              </defs>
            </svg>
          </div>
          <span class="brand-name">SecureShare</span>
        </div>

        <div class="nav-right">
          <div v-if="authStore.user" class="user-chip">
            <div class="avatar">{{ authStore.user.username[0].toUpperCase() }}</div>
            <span class="username">{{ authStore.user.username }}</span>
            <span v-if="authStore.user.role === 'admin'" class="role-badge">admin</span>
          </div>
          <button
            v-if="authStore.user && authStore.user.role === 'admin'"
            class="btn-add-user"
            @click="showAddUserModal = true"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
              <circle cx="9" cy="7" r="4"/>
              <line x1="19" y1="8" x2="19" y2="14"/>
              <line x1="22" y1="11" x2="16" y2="11"/>
            </svg>
            <span>Add User</span>
          </button>
          <button class="btn-logout" @click="handleLogout">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
              <polyline points="16 17 21 12 16 7"/>
              <line x1="21" y1="12" x2="9" y2="12"/>
            </svg>
            <span>Logout</span>
          </button>
        </div>
      </div>
    </nav>

    <!-- ── Add User Modal ───────────────────────────────── -->
    <div v-if="showAddUserModal" class="modal-overlay" @click.self="closeAddUserModal">
      <div class="modal">
        <div class="modal-header">
          <h3>Add New User</h3>
          <button class="modal-close" @click="closeAddUserModal">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <form class="modal-body" @submit.prevent="handleAddUser">
          <div class="field">
            <label>Username</label>
            <input
              v-model="newUser.username"
              type="text"
              placeholder="Enter username"
              autocomplete="off"
              required
            />
          </div>
          <div class="field">
            <label>Password</label>
            <input
              v-model="newUser.password"
              type="password"
              placeholder="Enter password"
              required
            />
          </div>
          <div class="field">
            <label>Role</label>
            <select v-model="newUser.role">
              <option value="user">User</option>
              <option value="admin">Admin</option>
            </select>
          </div>

          <p v-if="addUserError" class="modal-error">{{ addUserError }}</p>
          <p v-if="addUserSuccess" class="modal-success">{{ addUserSuccess }}</p>

          <div class="modal-actions">
            <button type="button" class="btn-cancel" @click="closeAddUserModal">Cancel</button>
            <button type="submit" class="btn-create" :disabled="addUserLoading">
              <span v-if="addUserLoading" class="spinner"></span>
              {{ addUserLoading ? 'Creating…' : 'Create User' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- ── Page body ──────────────────────────────────── -->
    <main class="main">
      <div class="container">

        <!-- Stats row -->
        <div class="stats-row">
          <div class="stat-card">
            <div class="stat-icon" style="background:rgba(99,102,241,.12);color:#818cf8">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>
                <polyline points="13 2 13 9 20 9"/>
              </svg>
            </div>
            <div>
              <p class="stat-value">{{ myFiles.length }}</p>
              <p class="stat-label">My Files</p>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon" style="background:rgba(167,139,250,.12);color:#a78bfa">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <circle cx="18" cy="5" r="3"/>
                <circle cx="6" cy="12" r="3"/>
                <circle cx="18" cy="19" r="3"/>
                <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/>
                <line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
              </svg>
            </div>
            <div>
              <p class="stat-value">{{ sharedFiles.length }}</p>
              <p class="stat-label">Shared with Me</p>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon" style="background:rgba(34,211,238,.12);color:#22d3ee">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M12 1L3 5v6c0 5.25 3.75 10.15 9 11.35C17.25 21.15 21 16.25 21 11V5l-9-4z"/>
              </svg>
            </div>
            <div>
              <p class="stat-value">AES-256</p>
              <p class="stat-label">Encryption</p>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon" style="background:rgba(34,197,94,.12);color:#22c55e">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
              </svg>
            </div>
            <div>
              <p class="stat-value">{{ totalSize }}</p>
              <p class="stat-label">Total Storage</p>
            </div>
          </div>
        </div>

        <!-- Upload section -->
        <section class="section">
          <div class="section-header">
            <h2>Upload File</h2>
            <p class="section-sub">Files are encrypted client-side before storage</p>
          </div>
          <FileUpload @uploaded="fetchFiles" />
        </section>

        <!-- Files section -->
        <section class="section">
          <div class="section-header">
            <h2>{{ currentTab === 'my' ? 'My Files' : 'Shared with Me' }}</h2>
          </div>

          <!-- Tabs -->
          <div class="tabs">
            <button
              class="tab"
              :class="{ active: currentTab === 'my' }"
              @click="currentTab = 'my'"
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>
                <polyline points="13 2 13 9 20 9"/>
              </svg>
              My Files
              <span class="tab-count">{{ myFiles.length }}</span>
            </button>
            <button
              class="tab"
              :class="{ active: currentTab === 'shared' }"
              @click="currentTab = 'shared'"
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="18" cy="5" r="3"/>
                <circle cx="6" cy="12" r="3"/>
                <circle cx="18" cy="19" r="3"/>
                <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/>
                <line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
              </svg>
              Shared with Me
              <span class="tab-count">{{ sharedFiles.length }}</span>
            </button>
          </div>

          <!-- File list card -->
          <div class="files-card">
            <div v-if="loading" class="loading-state">
              <span class="spinner"></span>
              <span>Loading files…</span>
            </div>
            <FileList
              v-else
              :files="currentTab === 'my' ? myFiles : sharedFiles"
              :is-owner="currentTab === 'my'"
              @refresh="fetchFiles"
            />
          </div>
        </section>

      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { authStore } from '../store/auth';
import { authApi } from '../api/auth';
import { fileApi } from '../api/files';
import FileUpload from '../components/FileUpload.vue';
import FileList from '../components/FileList.vue';

const router = useRouter();
const currentTab = ref('my');
const myFiles = ref([]);
const sharedFiles = ref([]);
const loading = ref(false);

const showAddUserModal = ref(false);
const addUserLoading = ref(false);
const addUserError = ref('');
const addUserSuccess = ref('');
const newUser = ref({ username: '', password: '', role: 'user' });

const closeAddUserModal = () => {
  showAddUserModal.value = false;
  addUserError.value = '';
  addUserSuccess.value = '';
  newUser.value = { username: '', password: '', role: 'user' };
};

const handleAddUser = async () => {
  addUserError.value = '';
  addUserSuccess.value = '';
  addUserLoading.value = true;
  try {
    await authApi.addUser(newUser.value.username, newUser.value.password, newUser.value.role);
    addUserSuccess.value = `User "${newUser.value.username}" created successfully.`;
    newUser.value = { username: '', password: '', role: 'user' };
  } catch (err) {
    addUserError.value = err.response?.data?.detail || 'Failed to create user.';
  } finally {
    addUserLoading.value = false;
  }
};

const totalSize = computed(() => {
  const bytes = myFiles.value.reduce((sum, f) => sum + (f.size || 0), 0);
  if (!bytes) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
});

const fetchFiles = async () => {
  loading.value = true;
  try {
    const [myRes, sharedRes] = await Promise.all([
      fileApi.listFiles(),
      fileApi.listSharedFiles(),
    ]);
    myFiles.value = myRes.data;
    sharedFiles.value = sharedRes.data;
  } catch (err) {
    console.error('Failed to fetch files', err);
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  authStore.logout();
  router.push('/login');
};

onMounted(async () => {
  try {
    const res = await authApi.getMe();
    authStore.setUser(res.data);
    fetchFiles();
  } catch {
    handleLogout();
  }
});
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  background: var(--bg);
  background-image:
    radial-gradient(ellipse at 15% 0%, rgba(99,102,241,.07) 0%, transparent 45%),
    radial-gradient(ellipse at 85% 100%, rgba(167,139,250,.05) 0%, transparent 45%);
}

/* ── Navbar ───────────────────────────────── */
.navbar {
  position: sticky; top: 0; z-index: 50;
  background: rgba(5,8,15,.85);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(16px);
}
.nav-inner {
  max-width: 1060px; margin: 0 auto;
  padding: 0 24px; height: 60px;
  display: flex; align-items: center; justify-content: space-between;
}

.brand { display: flex; align-items: center; gap: 10px; }
.brand-icon {
  width: 34px; height: 34px;
  border-radius: 9px;
  background: rgba(99,102,241,.14);
  border: 1px solid rgba(99,102,241,.25);
  display: flex; align-items: center; justify-content: center;
}
.brand-name {
  font-size: 16px; font-weight: 700; letter-spacing: -0.3px;
  background: var(--gradient);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}

.nav-right { display: flex; align-items: center; gap: 12px; }

.user-chip {
  display: flex; align-items: center; gap: 8px;
  padding: 5px 12px 5px 5px;
  background: var(--card); border: 1px solid var(--border);
  border-radius: 20px;
}
.avatar {
  width: 26px; height: 26px;
  border-radius: 50%; background: var(--gradient);
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 700; color: #fff;
}
.username { font-size: 13px; font-weight: 500; color: var(--text-muted); }

.btn-logout {
  display: flex; align-items: center; gap: 6px;
  padding: 7px 14px;
  background: rgba(255,255,255,.05); border: 1px solid var(--border);
  border-radius: var(--radius-sm); color: var(--text-muted);
  font-size: 13px; font-weight: 500; font-family: inherit;
  cursor: pointer; transition: all var(--t);
}
.btn-logout:hover { background: rgba(244,63,94,.1); border-color: rgba(244,63,94,.3); color: #fda4af; }

/* ── Main ─────────────────────────────────── */
.main { padding: 32px 24px 80px; }
.container { max-width: 1060px; margin: 0 auto; }

/* ── Stats ────────────────────────────────── */
.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  margin-bottom: 32px;
}
.stat-card {
  display: flex; align-items: center; gap: 14px;
  padding: 16px 20px;
  background: var(--card); border: 1px solid var(--border);
  border-radius: var(--radius);
  transition: border-color var(--t), background var(--t);
}
.stat-card:hover { background: var(--card-hover); border-color: var(--border-md); }
.stat-icon {
  flex-shrink: 0; width: 40px; height: 40px;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
}
.stat-value { font-size: 20px; font-weight: 700; color: var(--text); line-height: 1.2; }
.stat-label { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

/* ── Sections ─────────────────────────────── */
.section { margin-bottom: 32px; }
.section-header { margin-bottom: 16px; }
.section-header h2 { font-size: 17px; font-weight: 600; color: var(--text); margin-bottom: 2px; }
.section-sub { font-size: 12px; color: var(--text-muted); }

/* ── Tabs ─────────────────────────────────── */
.tabs { display: flex; gap: 4px; margin-bottom: 12px; }
.tab {
  display: flex; align-items: center; gap: 7px;
  padding: 8px 16px;
  background: transparent; border: 1px solid transparent;
  border-radius: var(--radius-sm); color: var(--text-muted);
  font-size: 13px; font-weight: 500; font-family: inherit;
  cursor: pointer; transition: all var(--t);
}
.tab:hover { color: var(--text); background: var(--card); }
.tab.active {
  color: var(--primary-light);
  background: rgba(99,102,241,.1);
  border-color: rgba(99,102,241,.25);
}
.tab-count {
  background: rgba(255,255,255,.08); color: var(--text-muted);
  padding: 1px 7px; border-radius: 12px;
  font-size: 11px; font-weight: 600;
}
.tab.active .tab-count { background: rgba(99,102,241,.2); color: var(--primary-light); }

/* ── Files card ───────────────────────────── */
.files-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 8px;
  min-height: 120px;
}

/* ── Loading ──────────────────────────────── */
.loading-state {
  display: flex; align-items: center; justify-content: center;
  gap: 10px; padding: 40px;
  color: var(--text-muted); font-size: 14px;
}
.spinner {
  width: 18px; height: 18px;
  border: 2px solid rgba(255,255,255,.1); border-top-color: var(--primary-light);
  border-radius: 50%; animation: spin .7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Role badge ───────────────────────────── */
.role-badge {
  font-size: 10px; font-weight: 700; letter-spacing: .5px;
  text-transform: uppercase;
  padding: 2px 7px; border-radius: 10px;
  background: rgba(99,102,241,.2); color: var(--primary-light);
  border: 1px solid rgba(99,102,241,.3);
}

/* ── Add User button ──────────────────────── */
.btn-add-user {
  display: flex; align-items: center; gap: 6px;
  padding: 7px 14px;
  background: rgba(99,102,241,.12); border: 1px solid rgba(99,102,241,.3);
  border-radius: var(--radius-sm); color: var(--primary-light);
  font-size: 13px; font-weight: 500; font-family: inherit;
  cursor: pointer; transition: all var(--t);
}
.btn-add-user:hover { background: rgba(99,102,241,.22); border-color: rgba(99,102,241,.5); }

/* ── Modal ────────────────────────────────── */
.modal-overlay {
  position: fixed; inset: 0; z-index: 200;
  background: rgba(0,0,0,.6);
  backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  padding: 24px;
}
.modal {
  width: 100%; max-width: 420px;
  background: var(--card); border: 1px solid var(--border-md);
  border-radius: var(--radius-lg);
  box-shadow: 0 24px 60px rgba(0,0,0,.5);
}
.modal-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 20px 24px 0;
}
.modal-header h3 { font-size: 16px; font-weight: 600; color: var(--text); }
.modal-close {
  background: none; border: none; cursor: pointer;
  color: var(--text-muted); padding: 4px;
  border-radius: 6px; transition: color var(--t), background var(--t);
}
.modal-close:hover { color: var(--text); background: rgba(255,255,255,.06); }

.modal-body { padding: 20px 24px 24px; display: flex; flex-direction: column; gap: 16px; }

.field { display: flex; flex-direction: column; gap: 6px; }
.field label { font-size: 12px; font-weight: 500; color: var(--text-muted); }
.field input, .field select {
  padding: 9px 12px;
  background: rgba(255,255,255,.04); border: 1px solid var(--border);
  border-radius: var(--radius-sm); color: var(--text);
  font-size: 14px; font-family: inherit;
  outline: none; transition: border-color var(--t);
}
.field input::placeholder { color: rgba(255,255,255,.2); }
.field input:focus, .field select:focus { border-color: rgba(99,102,241,.5); }
.field select option { background: #1a1d2e; }

.modal-error { font-size: 13px; color: #fda4af; margin: 0; }
.modal-success { font-size: 13px; color: #86efac; margin: 0; }

.modal-actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 4px; }
.btn-cancel {
  padding: 8px 16px;
  background: transparent; border: 1px solid var(--border);
  border-radius: var(--radius-sm); color: var(--text-muted);
  font-size: 13px; font-weight: 500; font-family: inherit;
  cursor: pointer; transition: all var(--t);
}
.btn-cancel:hover { border-color: var(--border-md); color: var(--text); }
.btn-create {
  display: flex; align-items: center; gap: 7px;
  padding: 8px 20px;
  background: var(--gradient); border: none;
  border-radius: var(--radius-sm); color: #fff;
  font-size: 13px; font-weight: 600; font-family: inherit;
  cursor: pointer; transition: opacity var(--t);
}
.btn-create:disabled { opacity: .5; cursor: not-allowed; }
.btn-create:not(:disabled):hover { opacity: .85; }
</style>
