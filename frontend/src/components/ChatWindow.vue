<script setup>
import { ref } from "vue";
import { sendMessage } from "../api/chat";

const input = ref("");

const messages = ref([
  {
    role: "assistant",
    content: "Upload PDFs and ask questions.",
  },
]);

const sources = ref([]);
const loading = ref(false);

async function send() {
  if (!input.value.trim()) return;

  const msg = input.value;

  messages.value.push({
    role: "user",
    content: msg,
  });

  input.value = "";
  loading.value = true;

  try {
    const res = await sendMessage(msg);

    messages.value.push({
      role: "assistant",
      content: res.answer,
    });

    sources.value = res.matches || [];
  } catch (err) {
    console.error(err);
    messages.value.push({
      role: "assistant",
      content: "Error occurred.",
    });
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="flex-1 flex flex-col">

    <!-- CHAT -->
    <div class="flex-1 overflow-y-auto p-6 space-y-4">

      <div
        v-for="(m, i) in messages"
        :key="i"
        class="flex"
        :class="m.role === 'user' ? 'justify-end' : 'justify-start'"
      >
        <div
          class="max-w-xl px-4 py-3 rounded-xl"
          :class="m.role === 'user'
            ? 'bg-blue-600'
            : 'bg-slate-800'"
        >
          {{ m.content }}
        </div>
      </div>

      <div v-if="loading" class="text-slate-400">
        Thinking...
      </div>

    </div>

    <!-- INPUT -->
    <div class="border-t border-slate-800 p-4 flex gap-2">

      <input
        v-model="input"
        @keyup.enter="send"
        placeholder="Ask something..."
        class="flex-1 bg-slate-900 p-3 rounded border border-slate-700"
      />

      <button
        @click="send"
        class="bg-blue-600 px-4 rounded"
      >
        Send
      </button>

    </div>

  </div>
</template>