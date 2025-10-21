(function(){
  const chat = document.getElementById('chat');
  const form = document.getElementById('form');
  const input = document.getElementById('input');

  let sessionId = 'session-' + Date.now();
  let history = [];

  // Get user info from localStorage if available (optional)
  const userId = localStorage.getItem('userId') || 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11'; // Default sample user
  const userName = localStorage.getItem('userName');
  
  if (userName) {
    document.title = `Helios - ${userName}`;
  }

  function appendMessage(role, text, tags = []){
    const d = document.createElement('div');
    d.className = 'msg ' + (role === 'user' ? 'user' : 'assistant');
    d.textContent = text;

    // If assistant message and tags exist, display them
    if (role === 'assistant' && tags && tags.length > 0) {
      const tagsDiv = document.createElement('div');
      tagsDiv.className = 'msg-tags';
      tags.forEach(tag => {
        const tagSpan = document.createElement('span');
        tagSpan.className = 'tag ' + tag.toLowerCase().replace(/\s+/g, '-');
        tagSpan.textContent = tag;
        tagsDiv.appendChild(tagSpan);
      });
      d.appendChild(tagsDiv);
    }

    chat.appendChild(d);
    chat.scrollTop = chat.scrollHeight;
  }

  async function sendMessage(message){
    appendMessage('user', message);

    // Add user message to history
    history.push({ role: 'user', parts: [{ text: message }] });

    try{
      const res = await fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ 
            message, 
            session_id: sessionId,
            history: history,
            user_id: userId
          })
      });

      if(!res.ok){
        const err = await res.json().catch(()=>({error:'unknown'}));
          appendMessage('assistant', 'Error: ' + (err.error || 'Unable to connect to API'));
        return;
      }

      const data = await res.json();
        const reply = data.reply || '(No response)';
      const tags = data.tags || [];

      // Add assistant reply to history
      history.push({ role: 'model', parts: [{ text: reply }] });

      appendMessage('assistant', reply, tags);

    }catch(e){
      appendMessage('assistant', 'Network error: ' + e.message);
    }
  }

  form.addEventListener('submit', function(ev){
    ev.preventDefault();
    const v = input.value && input.value.trim();
    if(!v) return;
    input.value = '';
    sendMessage(v);
  });

  // Logout button handler
  const logoutBtn = document.getElementById('logoutBtn');
  const userDisplay = document.getElementById('userDisplay');
  
  if (userName && localStorage.getItem('userId')) {
    // User is logged in - show user info and logout button
    if (userDisplay) {
      userDisplay.textContent = `Welcome, ${userName}`;
    }
    if (logoutBtn) {
      logoutBtn.style.display = 'block';
      logoutBtn.addEventListener('click', function() {
        localStorage.removeItem('userId');
        localStorage.removeItem('userName');
        localStorage.removeItem('userEmail');
        window.location.reload();
      });
    }
  } else {
    // Guest user - hide logout button, show login link
    if (logoutBtn) {
      logoutBtn.style.display = 'none';
    }
    if (userDisplay) {
      userDisplay.innerHTML = '<a href="/auth" style="color: white; text-decoration: none;">Login / Register</a>';
    }
  }

  // Welcome message
  const welcomeName = userName || 'there';
  appendMessage('assistant', `Hello ${welcomeName} — I am Helios. I am here to listen and support you. Would you like to start by sharing what's on your mind today?`, ['normal']);
})();