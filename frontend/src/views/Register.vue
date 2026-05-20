<template>
  <div class="auth-page">
    <div class="orbs" aria-hidden="true">
      <div class="orb orb-1"></div>
      <div class="orb orb-2"></div>
      <div class="orb orb-3"></div>
    </div>

    <div class="auth-card">
      <div class="brand">
        <div class="brand-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
            <path d="M12 1L3 5v6c0 5.25 3.75 10.15 9 11.35C17.25 21.15 21 16.25 21 11V5l-9-4z" fill="url(#shieldGrad2)"/>
            <defs>
              <linearGradient id="shieldGrad2" x1="3" y1="1" x2="21" y2="23">
                <stop offset="0%" stop-color="#6366f1"/>
                <stop offset="100%" stop-color="#a78bfa"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <span class="brand-name">SecureShare</span>
      </div>

      <h1>Create account</h1>
      <p class="subtitle">Start sharing files securely today</p>

      <form @submit.prevent="handleRegister" class="form">
        <div class="field" :class="{ focused: focusedField === 'username' }">
          <label>Username</label>
          <div class="input-wrap">
            <svg class="input-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
              <circle cx="12" cy="7" r="4"/>
            </svg>
            <input
              v-model="username"
              type="text"
              placeholder="Choose a username"
              required
              autocomplete="username"
              @focus="focusedField = 'username'"
              @blur="focusedField = ''"
            />
          </div>
        </div>

        <div class="field" :class="{ focused: focusedField === 'password' }">
          <label>Password</label>
          <div class="input-wrap">
            <svg class="input-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
              <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
            </svg>
            <input
              v-model="password"
              type="password"
              placeholder="Choose a strong password"
              required
              autocomplete="new-password"
              @focus="focusedField = 'password'"
              @blur="focusedField = ''"
            />
          </div>
        </div>

        <Transition name="toast">
          <div v-if="error" class="alert alert-error">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>
            </svg>
            {{ error }}
          </div>
        </Transition>
        <Transition name="toast">
          <div v-if="success" class="alert alert-success">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
            Account created! Redirecting to login…
          </div>
        </Transition>

        <button type="submit" class="btn-primary" :disabled="loading">
          <span v-if="loading" class="spinner"></span>
          <span v-else>Create Account</span>
        </button>
      </form>

      <p class="switch-link">
        Already have an account?
        <router-link to="/login">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { authApi } from '../api/auth';

const router = useRouter();
const username = ref('');
const password = ref('');
const error = ref('');
const loading = ref(false);
const success = ref(false);
const focusedField = ref('');

const handleRegister = async () => {
  loading.value = true;
  error.value = '';
  try {
    await authApi.register(username.value, password.value);
    success.value = true;
    setTimeout(() => router.push('/login'), 1200);
  } catch (err) {
    error.value = err.response?.data?.detail || 'Registration failed. Please try again.';
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
/* Shares same design as Login.vue */
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  position: relative;
  overflow: hidden;
  background: var(--bg);
}

.orbs { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
.orb {
  position: absolute; border-radius: 50%;
  filter: blur(80px); opacity: 0.18;
  animation: drift 10s ease-in-out infinite;
}
.orb-1 {
  width: 520px; height: 520px;
  background: radial-gradient(circle, #6366f1, transparent 70%);
  top: -180px; left: -180px; animation-duration: 12s;
}
.orb-2 {
  width: 380px; height: 380px;
  background: radial-gradient(circle, #a78bfa, transparent 70%);
  bottom: -100px; right: -120px; animation-duration: 9s; animation-delay: -4s;
}
.orb-3 {
  width: 260px; height: 260px;
  background: radial-gradient(circle, #22d3ee, transparent 70%);
  top: 45%; right: 22%; animation-duration: 14s; animation-delay: -7s;
}
@keyframes drift {
  0%, 100% { transform: translate(0,0) scale(1); }
  33%       { transform: translate(28px,-28px) scale(1.06); }
  66%       { transform: translate(-18px,18px) scale(0.94); }
}

.auth-card {
  position: relative; z-index: 1;
  width: 100%; max-width: 420px;
  background: rgba(12,18,32,.85);
  border: 1px solid var(--border-md);
  border-radius: var(--radius-xl);
  padding: 44px 40px 36px;
  backdrop-filter: blur(20px);
  box-shadow: var(--shadow-lg), inset 0 1px 0 rgba(255,255,255,.07);
}

.brand {
  display: flex; align-items: center; gap: 10px;
  margin-bottom: 28px;
}
.brand-icon {
  display: flex; align-items: center; justify-content: center;
  width: 44px; height: 44px; border-radius: 12px;
  background: rgba(99,102,241,.15);
  border: 1px solid rgba(99,102,241,.3);
}
.brand-name {
  font-size: 18px; font-weight: 700; letter-spacing: -0.3px;
  background: var(--gradient);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}

h1 { font-size: 26px; font-weight: 700; letter-spacing: -0.5px; color: var(--text); margin-bottom: 6px; }
.subtitle { font-size: 14px; color: var(--text-muted); margin-bottom: 28px; }

.form { display: flex; flex-direction: column; gap: 16px; }
.field { display: flex; flex-direction: column; gap: 6px; }
.field label { font-size: 13px; font-weight: 500; color: var(--text-muted); transition: color var(--t); }
.field.focused label { color: var(--primary-light); }

.input-wrap { position: relative; display: flex; align-items: center; }
.input-icon { position: absolute; left: 13px; color: var(--text-faint); pointer-events: none; transition: color var(--t); }
.field.focused .input-icon { color: var(--primary-light); }

.input-wrap input {
  width: 100%; padding: 11px 14px 11px 38px;
  background: rgba(255,255,255,.05); border: 1px solid var(--border);
  border-radius: var(--radius-sm); color: var(--text);
  font-size: 14px; font-family: inherit; outline: none;
  transition: border-color var(--t), background var(--t), box-shadow var(--t);
}
.input-wrap input::placeholder { color: var(--text-faint); }
.input-wrap input:focus {
  border-color: var(--primary); background: rgba(99,102,241,.06);
  box-shadow: 0 0 0 3px rgba(99,102,241,.15);
}

.alert {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 14px; border-radius: var(--radius-sm);
  font-size: 13px; font-weight: 500;
}
.alert-error { background: rgba(244,63,94,.1); border: 1px solid rgba(244,63,94,.25); color: #fda4af; }
.alert-success { background: rgba(34,197,94,.1); border: 1px solid rgba(34,197,94,.25); color: #86efac; }

.btn-primary {
  width: 100%; padding: 12px;
  background: var(--gradient); border: none;
  border-radius: var(--radius-sm); color: #fff;
  font-size: 15px; font-weight: 600; font-family: inherit;
  cursor: pointer; letter-spacing: 0.2px;
  transition: opacity var(--t), transform var(--t), box-shadow var(--t);
  display: flex; align-items: center; justify-content: center; gap: 8px;
  margin-top: 4px; box-shadow: var(--shadow-primary);
}
.btn-primary:hover:not(:disabled) { opacity: .88; transform: translateY(-1px); box-shadow: 0 12px 36px rgba(99,102,241,.5); }
.btn-primary:active:not(:disabled) { transform: translateY(0); }
.btn-primary:disabled { opacity: .5; cursor: not-allowed; transform: none; }

.spinner {
  width: 17px; height: 17px;
  border: 2.5px solid rgba(255,255,255,.3); border-top-color: #fff;
  border-radius: 50%; animation: spin .7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.switch-link { text-align: center; font-size: 13px; color: var(--text-muted); margin-top: 20px; }
.switch-link a { color: var(--primary-light); text-decoration: none; font-weight: 500; transition: color var(--t); }
.switch-link a:hover { color: var(--accent); }

/* Shared toast transition */
.toast-enter-active { transition: all .3s cubic-bezier(.34,1.56,.64,1); }
.toast-leave-active { transition: all .2s var(--ease); }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(6px) scale(.97); }
</style>
