const API = (window.ARYA_UNIVERSITY_API || 'http://127.0.0.1:8000/api/v1').replace(/\/$/, '');

const app = document.getElementById('app');


/* =========================================================
   SECURITY / HELPERS
========================================================= */

const esc = s=> String(s ?? '').replace(/[&<>"']/g, c => ({
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#039;'
}[c]));

const token = () =>
  localStorage.getItem('arya_university_token') || '';

const currentRole = () => {
  try { const payload = token().split('.')[1]; return payload ? JSON.parse(decodeURIComponent(escape(atob(payload.replace(/-/g,'+').replace(/_/g,'/'))))).role || 'applicant' : ''; } catch { return ''; }
};

const formatINR = value =>
  Number(value || 0).toLocaleString('en-IN');

const safeArray = value =>
  Array.isArray(value) ? value : [];


/* =========================================================
   API
========================================================= */

async function api(path, opt = {}) {

  const headers =
    new Headers(opt.headers || {});


  if (
    opt.body &&
    !(opt.body instanceof FormData)
  ) {
    headers.set(
      'Content-Type',
      'application/json'
    );
  }


  const authToken =
    token();


  if (authToken) {

    headers.set(
      'Authorization',
      `Bearer ${authToken}`
    );

  }


  const response =
    await fetch(
      API + path,
      {
        ...opt,
        headers
      }
    );


  const data =
    await response
      .json()
      .catch(() => ({}));


  if (!response.ok) {
    if (response.status === 401 && authToken) { ['arya_university_token','token','access_token'].forEach(k=>localStorage.removeItem(k)); if (!path.includes('/assistant/chat')) location.hash = '#/login'; }
    const detail =
      typeof data.detail === 'string'
        ? data.detail
        : JSON.stringify(
            data.detail ||
            data.message ||
            'Request failed'
          );


    throw new Error(detail);
  }


  return data;
}


