<script setup lang="ts">
import { Icon } from "@iconify/vue";
import { ref, nextTick } from "vue";

const currentChat = defineModel("currentChat");
const inputField = defineModel("inputField");

const newMessage = ref("");
const messagesContainer = ref(null);

const setChatTitle = async (userMessage) => {
  if (currentChat.value.messages.length !== 1) {
    return;
  }
  const newTitle = userMessage.content.substring(0, 30) + (userMessage.content.length > 30 ? "..." : "");
  let resp = await fetch(`http://localhost:8000/api/chat/set_title/${currentChat.value.id}`, {
    method: "POST",
    body: newTitle,
  });
  if (!resp.ok) {
    return;
  }
  currentChat.value.title = newTitle;
};

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
  }
};

const autoResizeTextarea = () => {
  if (inputField.value) {
    inputField.value.style.height = "auto";
    inputField.value.style.height = inputField.value.scrollHeight + "px";
  }
};

const sendMessage = async () => {
  if (!newMessage.value.trim() || !currentChat.value) return;
  const userMessage = {
    role: "user",
    content: newMessage.value.trim(),
  };
  newMessage.value = "";
  currentChat.value.messages.push(userMessage);
  setChatTitle(userMessage);

  const response = await fetch(`http://localhost:8000/api/chat/message/${currentChat.value.id}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(userMessage),
  });
  if (!response.ok) return;

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  currentChat.value.messages.push({ role: "assistant", content: "" });
  const last = currentChat.value.messages.length - 1;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    if (currentChat.value.messages[last].role === "assistant") {
      currentChat.value.messages[last].content += chunk;
    }
  }
};
</script>

<template>
  <div class="main-chat">
    <div class="chat-header" v-if="currentChat">
      <h2>{{ currentChat.title || "New Chat" }}</h2>
    </div>

    <div class="messages-container" ref="messagesContainer">
      <div v-if="!currentChat" class="welcome-screen">
        <img src="/favicon.svg" />
        <h1>Anydive</h1>
        <p>Create new chat to start learning</p>
      </div>

      <div v-else class="messages">
        <div v-for="message in currentChat.messages" :key="message.id" class="message" :class="message.role">
          <div class="message-avatar">
            <div v-if="message.role === 'user'" class="avatar user-avatar">
              <Icon icon="mdi:user" width="24" height="24" />
            </div>
            <div v-else class="avatar bot-avatar">
              <Icon icon="garden:bot-sparkle-stroke-12" width="20" height="20" />
            </div>
          </div>
          <div class="message-content">
            <p v-if="message.content">{{ message.content }}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="input-container" v-if="currentChat">
      <div class="input-wrapper">
        <textarea
          v-model="newMessage"
          @keydown.enter.exact.prevent="sendMessage"
          @keydown.enter.shift.exact="newMessage += '\n'"
          placeholder="Send a message..."
          rows="8"
          ref="inputField"
        ></textarea>
        <button class="send-btn" @click="sendMessage" :disabled="!newMessage.trim()">
          <Icon icon="cil:send" width="20" height="20" />
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.main-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #ffffff;
}

.chat-header {
  padding: 2.6vh 1.5vw;
  border-bottom: 1px solid #e5e5e5;
}

.chat-header h2 {
  font-size: 18px;
  font-weight: 600;
  color: #111827;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.welcome-screen {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #6b7280;
}

.welcome-screen h1 {
  font-size: 32px;
  font-weight: 600;
  color: #111827;
  margin-bottom: 16px;
}

.welcome-screen p {
  font-size: 16px;
}

.messages {
  max-width: 800px;
  margin: 0 auto;
}

.message {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message.user {
  justify-content: flex-end;
}

.message-avatar {
  flex-shrink: 0;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-avatar {
  background: #3b82f6;
  color: white;
}

.bot-avatar {
  background: #10b981;
  color: white;
}

.message-content {
  flex: 1;
  max-width: 70%;
}

.message.user .message-content {
  background: #3b82f6;
  color: white;
  padding: 12px 16px;
  border-radius: 12px 12px 0 12px;
}

.message.assistant .message-content {
  background: #f3f4f6;
  color: #111827;
  padding: 12px 16px;
  border-radius: 12px 12px 12px 0;
}

.message-content p {
  line-height: 1.5;
  word-wrap: break-word;
}

/* Typing Indicator */
.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 4px 0;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #9ca3af;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%,
  60%,
  100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

/* Input Area */
.input-container {
  padding: 16px 24px;
  border-top: 1px solid #e5e5e5;
  background: #ffffff;
}

.input-wrapper {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  gap: 8px;
  background: #f3f4f6;
  border-radius: 12px;
  padding: 8px 16px;
  border: 1px solid #e5e5e5;
  transition: border-color 0.2s;
}

.input-wrapper:focus-within {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

textarea {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  resize: none;
  font-size: 18px;
  line-height: 1.5;
  max-height: 10vh;
  padding: 4px 0;
  font-family: inherit;
}

.send-btn {
  padding: 8px;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  align-self: flex-end;
}

.send-btn:hover:not(:disabled) {
  background: #2563eb;
  transform: scale(1.05);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Scrollbar Styles */
.messages-container::-webkit-scrollbar,
.chat-list::-webkit-scrollbar {
  width: 6px;
}

.messages-container::-webkit-scrollbar-track,
.chat-list::-webkit-scrollbar-track {
  background: transparent;
}

.messages-container::-webkit-scrollbar-thumb,
.chat-list::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
}

.messages-container::-webkit-scrollbar-thumb:hover,
.chat-list::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>
