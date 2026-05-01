<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { Sidebar } from "@/components/Sidebar";
import { MainChatArea } from "@/components/MainChatArea";

const chats = ref([]);
const currentChat = ref(null);
const inputField = ref(null);

const ANYDIVE_API_URL = import.meta.env.ANYDIVE_API_URL ?? "http://localhost:8001";
</script>

<template>
  <div class="chat-app">
    <Sidebar v-model:chats="chats" v-model:currentChat="currentChat" :api-url="ANYDIVE_API_URL" />
    <MainChatArea v-model:currentChat="currentChat" v-model:inputFiled="inputField" :api-url="ANYDIVE_API_URL" />
  </div>
</template>

<style global>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.chat-app {
  display: flex;
  height: 100vh;
  background: #ffffff;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, sans-serif;
}
</style>
