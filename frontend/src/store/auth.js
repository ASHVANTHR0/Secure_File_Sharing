import { reactive } from 'vue';

export const authStore = reactive({
  user: null,
  token: localStorage.getItem('token'),
  setToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('token', token);
    } else {
      localStorage.removeItem('token');
    }
  },
  setUser(user) {
    this.user = user;
  },
  logout() {
    this.setToken(null);
    this.setUser(null);
  }
});
