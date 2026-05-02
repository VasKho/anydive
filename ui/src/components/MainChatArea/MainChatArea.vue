<script setup lang="ts">
import { Icon } from "@iconify/vue";
import { ref } from "vue";
import { VMarkdownView } from "vue3-markdown";
import "vue3-markdown/dist/vue3-markdown.css";
import { toast } from "vue3-toastify";
import "vue3-toastify/dist/index.css";
import { InputArea } from "@/components/InputArea";

type Message = { role: string; content: string };

type Chat = {
  title: string;
  id: number;
  messages: Array<Message>;
};

const currentChat = defineModel<Chat | null>();

const { apiUrl } = defineProps<{ apiUrl: string }>();

const messagesContainer = ref(null);

const setChatTitle = async (userMessage: Message) => {
  if (currentChat.value!.messages.length !== 1) return;
  const newTitle = userMessage.content.substring(0, 30) + (userMessage.content.length > 30 ? "..." : "");
  try {
    let resp = await fetch(`${apiUrl}/api/chat/set_title/${currentChat.value!.id}`, {
      method: "POST",
      body: newTitle,
    });
    if (!resp.ok) throw new Error("Failed to set chat title");
    currentChat.value!.title = newTitle;
  } catch (error: any) {
    toast.error(error.message, {
      position: toast.POSITION.BOTTOM_RIGHT,
    });
  }
};

const sendMessage = async (event: Event) => {
  const target = event.target as HTMLTextAreaElement;
  const userMessage = {
    role: "user",
    content: target.value.trim(),
  };
  target.value = "";
  currentChat.value!.messages.push(userMessage);
  setChatTitle(userMessage);

  try {
    const resp = await fetch(`${apiUrl}/api/chat/message/${currentChat.value!.id}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(userMessage),
    });
    if (!resp.ok) throw new Error("Something went wrong. Unable to get response");
    getResponseStream(resp);
  } catch (error: any) {
    toast.error(error.message, {
      position: toast.POSITION.BOTTOM_RIGHT,
    });
  }
};

const getResponseStream = async (resp: Response) => {
  const reader = resp.body!.getReader();
  const decoder = new TextDecoder();

  currentChat.value!.messages.push({ role: "assistant", content: "" });
  const last = currentChat.value!.messages.length - 1;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    if (currentChat.value?.messages[last]?.role === "assistant") {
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
        <div v-for="message in currentChat.messages" class="message" :class="message.role">
          <VMarkdownView v-if="message.content" class="message-content" mode="light" :content="message.content" />
        </div>
      </div>
    </div>

    <InputArea v-if="currentChat" :onSend="sendMessage" />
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
  padding: 2.25vh 1.5vw;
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

.message.user .message-content {
  flex: 1;
  max-width: 70%;
  background: #eee;
  color: #353535;
  padding: 12px 16px;
  border-radius: 12px 12px 0 12px;
}
</style>
