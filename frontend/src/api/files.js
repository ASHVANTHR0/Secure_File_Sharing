import client from './client';

export const fileApi = {
  upload(file) {
    const formData = new FormData();
    formData.append('file', file);
    return client.post('/files/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  listFiles() {
    return client.get('/files/');
  },
  listSharedFiles() {
    return client.get('/files/shared');
  },
  download(fileId, filename) {
    return client.get(`/files/download/${fileId}`, {
      responseType: 'blob',
    }).then((response) => {
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
    });
  },
  share(fileId, username, permissionLevel = 'read') {
    return client.post(`/files/share/${fileId}`, {
      username,
      permission_level: permissionLevel,
    });
  },
  delete(fileId) {
    return client.delete(`/files/${fileId}`);
  }
};
