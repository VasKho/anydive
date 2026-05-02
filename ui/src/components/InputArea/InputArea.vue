<script setup lang="ts">
import { Icon } from "@iconify/vue";
import { ref } from "vue";

const props = defineProps<{
  onSend?: (event: Event) => void;
}>();

const newMessage = ref("");
const inputField = ref(null);
</script>

<template>
  <div class="input-container">
    <div class="input-wrapper">
      <textarea
        v-model="newMessage"
        @keydown.enter.exact.prevent="onSend"
        @keydown.enter.shift.exact="newMessage += '\n'"
        placeholder="Send a message..."
        rows="8"
        ref="inputField"
      ></textarea>
      <button class="send-btn" @click="onSend" :disabled="!newMessage.trim()">
        <Icon icon="cil:send" width="20" height="20" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.input-container {
  padding-bottom: 2vh;
  background: #ffffff;
}

.input-wrapper {
  max-width: 80%;
  margin: 0 auto;
  display: flex;
  gap: 8px;
  background: #f3f4f6;
  border-radius: 2vh;
  padding: 8px 16px;
  border: 1px solid #e5e5e5;
  transition: border-color 0.2s;
  box-shadow: 0 0px 3px 0 rgba(0, 0, 0, 0.2);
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
</style>
