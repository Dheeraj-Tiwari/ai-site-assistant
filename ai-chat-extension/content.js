// === Create floating chat button ===
const chatButton = document.createElement("div");
chatButton.id = "ai-chat-button";
chatButton.innerText = "💬";
document.body.appendChild(chatButton);

// === Create chat window ===
const chatWindow = document.createElement("div");
chatWindow.id = "ai-chat-window";
chatWindow.innerHTML = `
  <div id="ai-chat-header">AI Assistant <span id="ai-close">×</span></div>
  <div id="ai-chat-body"></div>
  <div id="ai-input-section">
    <input type="text" id="ai-input" placeholder="Ask me something..." autocomplete="off" />
    <button id="ai-send">Send</button>
  </div>
`;
document.body.appendChild(chatWindow);

// === Styling ===
const style = document.createElement("style");
style.innerHTML = `
  #ai-chat-button {
    position: fixed;
    bottom: 20px;
    right: 20px;
    background-color: #0078ff;
    color: white;
    font-size: 24px;
    border-radius: 50%;
    width: 50px;
    height: 50px;
    display: flex;
    justify-content: center;
    align-items: center;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    z-index: 9999;
  }

  #ai-chat-window {
    position: fixed;
    bottom: 80px;
    right: 20px;
    width: 320px;
    height: 420px;
    background: white;
    border-radius: 10px;
    display: none;
    flex-direction: column;
    box-shadow: 0 2px 15px rgba(0,0,0,0.3);
    overflow: hidden;
    z-index: 9999;
    font-family: Arial, sans-serif;
  }

  #ai-chat-header {
    background-color: #0078ff;
    color: white;
    padding: 10px;
    text-align: center;
    font-weight: bold;
    position: relative;
  }

  #ai-close {
    position: absolute;
    right: 10px;
    top: 5px;
    cursor: pointer;
    font-size: 18px;
  }

  #ai-chat-body {
    flex: 1;
    padding: 10px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
  }

  #ai-chat-body .user, #ai-chat-body .bot {
    margin: 6px 0;
    padding: 8px 10px;
    border-radius: 8px;
    max-width: 80%;
    word-wrap: break-word;
  }

  .user {
    align-self: flex-end;
    background-color: #dcf8c6;
  }

  .bot {
    align-self: flex-start;
    background-color: #f1f0f0;
  }

  .bot.typing {
    font-style: italic;
    color: #777;
  }

  .error {
    color: red;
  }

  #ai-input-section {
    display: flex;
    border-top: 1px solid #ccc;
    padding: 5px;
  }

  #ai-input {
    flex: 1;
    padding: 10px;
    border: none;
    outline: none;
    font-size: 14px;
  }

  #ai-send {
    background: #0078ff;
    color: white;
    border: none;
    padding: 10px 15px;
    cursor: pointer;
    border-radius: 6px;
  }

  #ai-send:hover {
    background: #005fcc;
  }
`;
document.head.appendChild(style);

// === Toggle chat visibility ===
chatButton.onclick = () => {
  chatWindow.style.display =
    chatWindow.style.display === "none" ? "flex" : "none";
  document.getElementById("ai-input").focus();
};

document.getElementById("ai-close").onclick = () => {
  chatWindow.style.display = "none";
};

// === Send message function ===
async function sendMessage() {
  const input = document.getElementById("ai-input");
  const userMsg = input.value.trim();
  if (!userMsg) return;

  const chatBody = document.getElementById("ai-chat-body");

  // show user message immediately
  const userDiv = document.createElement("div");
  userDiv.className = "user";
  userDiv.innerText = userMsg;
  chatBody.appendChild(userDiv);
  input.value = "";

  // typing indicator
  const typingDiv = document.createElement("div");
  typingDiv.className = "bot typing";
  typingDiv.innerText = "Assistant is typing...";
  chatBody.appendChild(typingDiv);
  chatBody.scrollTop = chatBody.scrollHeight;

  try {
    const res = await fetch("http://127.0.0.1:8000/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: userMsg })
    });

    const data = await res.json();
    typingDiv.remove();

    const botDiv = document.createElement("div");
    botDiv.className = "bot";
    botDiv.innerText = data.answer || data.message || JSON.stringify(data);
    chatBody.appendChild(botDiv);
  } catch (err) {
    typingDiv.remove();
    const errorDiv = document.createElement("div");
    errorDiv.className = "bot error";
    errorDiv.innerText = "⚠️ Error: Cannot reach backend.";
    chatBody.appendChild(errorDiv);
  }

  chatBody.scrollTop = chatBody.scrollHeight;
}

// === Click on Send button ===
document.getElementById("ai-send").onclick = sendMessage;

// === Press Enter to send ===
document.getElementById("ai-input").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});
