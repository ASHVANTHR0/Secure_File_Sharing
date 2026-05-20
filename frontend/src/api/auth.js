import client from './client';

export const authApi = {
  login(username, password) {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    return client.post('/auth/login', formData);
  },
  register(username, password) {
    return client.post('/auth/register', { username, password });
  },
  getMe() {
    return client.get('/auth/me');
  },
  listUsers() {
    return client.get('/auth/users');
  },
  addUser(username, password, role = 'user') {
    return client.post('/auth/users', { username, password, role });
  }
};
