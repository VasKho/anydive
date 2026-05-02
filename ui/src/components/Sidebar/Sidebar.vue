<script setup lang="ts">
import { ref, onMounted, nextTick } from "vue";
import { Icon } from "@iconify/vue";
import { toast } from "vue3-toastify";
import "vue3-toastify/dist/index.css";

type Chat = { title: string; id: number; messages: Array<string>; createdAt: string };

const currentChat = defineModel<Chat | null>();

const { apiUrl } = defineProps<{ apiUrl: string }>();

const sidebarCollapsed = ref(false);
const chats = ref<Array<Chat>>([]);

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value;
};

const selectChat = async (chatId: number) => {
  try {
    let resp = await fetch(`${apiUrl}/api/chat/get/${chatId}`, {
      method: "GET",
    });
    if (!resp.ok) throw new Error("Unable to get chat information");
    const res = await resp.json();
    currentChat.value = res;
  } catch (error: any) {
    toast.error(error.message, {
      position: toast.POSITION.BOTTOM_RIGHT,
    });
  }
};

const getChats = async () => {
  try {
    let resp = await fetch(`${apiUrl}/api/chat/get/`, {
      method: "GET",
    });
    if (!resp.ok) throw new Error("Unable to get chat information");
    chats.value = await resp.json();
  } catch (error: any) {
    toast.error(error.message, {
      position: toast.POSITION.BOTTOM_RIGHT,
    });
    throw error;
  }
};

const createNewChat = async () => {
  try {
    let resp = await fetch(`${apiUrl}/api/chat/create`, {
      method: "POST",
    });
    if (!resp.ok) throw new Error("Unable to create new chat");
    const newChat = await resp.json();
    chats.value!.push(newChat);
    currentChat.value = newChat;
  } catch (error: any) {
    toast.error(error.message, {
      position: toast.POSITION.BOTTOM_RIGHT,
    });
  }
};

const deleteChat = async (chatId: number) => {
  try {
    let resp = await fetch(`${apiUrl}/api/chat/delete/${chatId}`, {
      method: "POST",
    });
    if (!resp.ok) throw new Error("Chat deletion failed");
    const index = chats.value!.findIndex((chat) => chat.id === chatId);
    if (index !== -1) {
      chats.value!.splice(index, 1);
      if (currentChat.value && currentChat.value.id === chatId) {
        currentChat.value = chats.value!.length > 0 ? chats.value![0] : null;
      }
    }
  } catch (error: any) {
    toast.error(error.message, {
      position: toast.POSITION.BOTTOM_RIGHT,
    });
  }
};

onMounted(() => {
  getChats().then(() => {
    if (chats.value?.length === 0) {
      createNewChat();
    }
  });
});
</script>

<template>
  <div class="sidebar" :class="{ collapsed: sidebarCollapsed }">
    <div class="sidebar-header">
      <button class="new-chat-btn" :class="{ collapsed: sidebarCollapsed }" @click="createNewChat">
        <Icon icon="ic:baseline-plus" class="icons" />
        <span v-if="!sidebarCollapsed">New Chat</span>
      </button>
      <button class="toggle-sidebar" @click="toggleSidebar">
        <Icon icon="material-symbols:chevron-left" class="icons" v-if="!sidebarCollapsed" />
        <Icon icon="material-symbols:chevron-right" class="icons" v-if="sidebarCollapsed" />
      </button>
    </div>

    <div class="chat-list" v-if="!sidebarCollapsed">
      <div
        v-for="chat in chats"
        :key="chat.id"
        class="chat-item"
        :class="{ active: currentChat && currentChat.id === chat.id }"
        @click="selectChat(chat.id)"
      >
        <div class="chat-item-content">
          <Icon icon="material-symbols:chat-outline" width="20" />
          <span class="chat-title">{{ chat.title || "New Chat" }}</span>
        </div>
        <button class="delete-chat-btn" @click.stop="deleteChat(chat.id)">
          <Icon icon="mi:delete" class="icons" />
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sidebar {
  display: flex;
  flex-direction: column;
  width: 20vw;
  background: #f7f7f8;
  border-right: 1px solid #e5e5e5;
  transition: width 0.3s ease;
}

.sidebar.collapsed {
  width: 9.5vw;
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  padding: 1vh;
  border-bottom: 1px solid #e5e5e5;
}

.new-chat-btn {
  display: flex;
  align-items: center;
  padding: 1vh;
  width: 77%;
  cursor: pointer;
  font-size: 16px;
  color: #111827;
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  white-space: nowrap;
  overflow: hidden;
  transition: all 0.2s;
}

.new-chat-btn.collapsed {
  width: unset;
}

.new-chat-btn:hover {
  background: #f3f4f6;
}

.toggle-sidebar {
  padding: 1vh;
  background: none;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  cursor: pointer;
  color: #6b7280;
  display: flex;
  align-items: center;
  justify-content: center;
}

.toggle-sidebar:hover {
  background: #f3f4f6;
}

.chat-list {
  flex: 1;
  overflow-y: auto;
  padding: 0.5vw;
}

.chat-item {
  display: flex;
  align-items: center;
  padding: 0.45vh 1vw;
  margin-bottom: 0.5vh;
  border-radius: 8px;
  cursor: pointer;
  color: #374151;
  transition: all 0.2s;
}

.chat-item:hover {
  background: #e5e7eb;
}

.chat-item.active {
  background: #e5e7eb;
}

.chat-item-content {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 0.75vw;
  min-width: 0;
}

.chat-title {
  font-size: 16px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.delete-chat-btn {
  padding: 0.25vh;
  background: none;
  border: none;
  cursor: pointer;
  color: #9ca3af;
  opacity: 0;
  transition: all 0.2s;
  border-radius: 4px;
}

.chat-item:hover .delete-chat-btn {
  opacity: 1;
}

.delete-chat-btn:hover {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
}

.icons {
  width: 24px;
  height: 24px;
}
</style>
