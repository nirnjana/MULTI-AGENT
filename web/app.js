const messages = document.querySelector('#messages');
const form = document.querySelector('#chat-form');
const input = document.querySelector('#message');
const send = document.querySelector('#send');
let sessionId = localStorage.getItem('support-session');
let token = localStorage.getItem('support-token');
let currentUser = JSON.parse(localStorage.getItem('support-user') || 'null');

function authHeaders() { return token ? { Authorization: `Bearer ${token}` } : {}; }

function escapeHtml(value) {
  const node = document.createElement('div'); node.textContent = value; return node.innerHTML;
}

function addMessage(role, text, meta = '', sources = []) {
  document.querySelector('.suggestions')?.remove();
  const article = document.createElement('article');
  article.className = `message ${role}`;
  const sourceHtml = sources.length ? `<div class="source-list">${sources.map(s => `<span>${escapeHtml(s.file)}</span>`).join('')}</div>` : '';
  const rating = role === 'assistant' && sessionId && token ? `<div class="rating" aria-label="Rate answer">${[1,2,3,4,5].map(n=>`<button data-rating="${n}" title="${n} stars">☆</button>`).join('')}</div>` : '';
  article.innerHTML = `<div class="avatar">${role === 'user' ? 'YOU' : 'AI'}</div><div class="bubble"><p>${escapeHtml(text)}</p>${sourceHtml}${rating}<small>${escapeHtml(meta)}</small></div>`;
  article.querySelectorAll('[data-rating]').forEach(button => button.addEventListener('click', () => submitRating(Number(button.dataset.rating), article)));
  messages.append(article); messages.scrollTop = messages.scrollHeight;
  return article;
}

async function checkHealth() {
  try {
    const response = await fetch('/api/health'); const health = await response.json();
    document.querySelector('#status-dot').classList.add('online');
    document.querySelector('#status-label').textContent = 'Support online';
    document.querySelector('#status-detail').textContent = `${health.documents} documents · ${health.llm_enabled ? 'LLM enabled' : 'Local mode'}`;
  } catch { document.querySelector('#status-label').textContent = 'Service unavailable'; }
}

form.addEventListener('submit', async event => {
  event.preventDefault(); const message = input.value.trim(); if (!message) return;
  addMessage('user', message, 'Sent just now'); input.value = ''; send.disabled = true;
  const pending = addMessage('assistant', 'Finding the right specialist and searching the knowledge base…', 'Working');
  try {
    const response = await fetch('/api/chat', { method:'POST', headers:{'Content-Type':'application/json', ...authHeaders()}, body:JSON.stringify({message, session_id:sessionId}) });
    if (!response.ok) throw new Error('Request failed'); const result = await response.json();
    sessionId = result.session_id; localStorage.setItem('support-session', sessionId); pending.remove();
    addMessage('assistant', result.reply, `${result.agents.map(a=>a.toUpperCase()).join(' + ')} · ${result.sentiment} sentiment${result.escalated ? ' · Escalated' : ''}`, result.sources);
  } catch { pending.remove(); addMessage('assistant', 'The support service is unavailable. Please try again.', 'Error'); }
  finally { send.disabled = false; input.focus(); }
});

input.addEventListener('keydown', event => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); form.requestSubmit(); } });
input.addEventListener('input', () => { input.style.height = 'auto'; input.style.height = `${input.scrollHeight}px`; });
document.querySelectorAll('.suggestions button').forEach(button => button.addEventListener('click', () => { input.value = button.textContent; form.requestSubmit(); }));
document.querySelector('#new-chat').addEventListener('click', () => { localStorage.removeItem('support-session'); location.reload(); });
checkHealth();

async function submitRating(rating, article) {
  const response = await fetch('/api/feedback', {method:'POST', headers:{'Content-Type':'application/json',...authHeaders()}, body:JSON.stringify({session_id:sessionId,rating})});
  if (response.ok) { article.querySelector('.rating').innerHTML = '<small>Thanks for your feedback</small>'; }
}

const dialog = document.querySelector('#auth-dialog');
let registerMode = false;
function renderAccount() {
  document.querySelector('#account-name').textContent = currentUser?.name || 'Guest user';
  document.querySelector('#account-email').textContent = currentUser?.email || 'Sign in to save conversations';
  document.querySelector('#account-action').textContent = currentUser ? 'Sign out' : 'Sign in / Register';
}
document.querySelector('#account-action').addEventListener('click', () => {
  if (currentUser) { localStorage.removeItem('support-token'); localStorage.removeItem('support-user'); token=null; currentUser=null; renderAccount(); return; }
  dialog.showModal();
});
document.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
document.querySelector('#auth-mode').addEventListener('click', () => {
  registerMode=!registerMode; document.querySelector('#name-field').style.display=registerMode?'grid':'none';
  document.querySelector('#auth-title').textContent=registerMode?'Create account':'Sign in';
  document.querySelector('#auth-mode').textContent=registerMode?'Already registered? Sign in':'Need an account? Register';
});
document.querySelector('#auth-form').addEventListener('submit', async event => {
  event.preventDefault(); const payload={email:document.querySelector('#auth-email').value,password:document.querySelector('#auth-password').value};
  if(registerMode) payload.name=document.querySelector('#auth-name').value;
  const response=await fetch(`/api/auth/${registerMode?'register':'login'}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const result=await response.json(); if(!response.ok){document.querySelector('#auth-error').textContent=result.detail||'Authentication failed';return;}
  token=result.access_token; currentUser=result.user; localStorage.setItem('support-token',token);localStorage.setItem('support-user',JSON.stringify(currentUser));renderAccount();dialog.close();
});
document.querySelector('#name-field').style.display='none'; renderAccount();

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const voiceButton = document.querySelector('#voice');
if (SpeechRecognition) {
  const recognition = new SpeechRecognition(); recognition.lang = navigator.language || 'en-US'; recognition.interimResults = false;
  voiceButton.addEventListener('click', () => { voiceButton.textContent='●'; recognition.start(); });
  recognition.addEventListener('result', event => { input.value=event.results[0][0].transcript; input.dispatchEvent(new Event('input')); });
  recognition.addEventListener('end', () => { voiceButton.textContent='🎙'; input.focus(); });
  recognition.addEventListener('error', () => { voiceButton.textContent='🎙'; });
} else { voiceButton.hidden=true; }
