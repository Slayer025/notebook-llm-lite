<script setup>
import { ref } from "vue";

import Sidebar from "./components/Sidebar.vue";

import { sendMessage } from "./api/chat";

// =========================================================
// STATE
// =========================================================

const input = ref("");

const loading = ref(false);

const messages = ref([
  {
    role: "assistant",
    content: "Ask questions about uploaded documents.",
  },
]);

const sources = ref([]);

// =========================================================
// SEND MESSAGE
// =========================================================

async function handleSend() {

  if (!input.value.trim()) return;

  const userMessage = input.value;

  // add user message
  messages.value.push({
    role: "user",
    content: userMessage,
  });

  input.value = "";

  loading.value = true;

  try {

    const response = await sendMessage(userMessage);

    // AI response
    messages.value.push({
      role: "assistant",
      content: response.answer,
    });

    // IMPORTANT
    sources.value = response.matches || [];

  } catch (error) {

    console.error(error);

    messages.value.push({
      role: "assistant",
      content: "Something went wrong.",
    });

  } finally {

    loading.value = false;

  }
}
</script>

<template>

  <div class="h-screen flex bg-slate-950 text-white">

    <!-- SIDEBAR -->

    <Sidebar />

    <!-- CHAT -->

    <main class="flex-1 flex flex-col">

      <!-- MESSAGES -->

      <div class="flex-1 overflow-auto p-6">

        <div class="max-w-4xl mx-auto space-y-6">

          <div
            v-for="(message, index) in messages"
            :key="index"
            class="flex"
            :class="
              message.role === 'user'
                ? 'justify-end'
                : 'justify-start'
            "
          >

            <div
              class="max-w-2xl px-5 py-4 rounded-2xl whitespace-pre-wrap"
              :class="
                message.role === 'user'
                  ? 'bg-blue-600'
                  : 'bg-slate-800'
              "
            >

              {{ message.content }}

            </div>

          </div>

          <!-- LOADING -->

          <div
            v-if="loading"
            class="text-slate-400"
          >
            Thinking...
          </div>

        </div>

      </div>

      <!-- INPUT -->

      <div class="border-t border-slate-800 p-4">

        <div class="max-w-4xl mx-auto flex gap-3">

          <input
            v-model="input"
            @keyup.enter="handleSend"
            type="text"
            placeholder="Ask something..."
            class="flex-1 bg-slate-900 border border-slate-700
                   rounded-xl px-4 py-4 outline-none
                   focus:border-blue-500"
          />

          <button
            @click="handleSend"
            class="bg-blue-600 hover:bg-blue-700
                   px-6 rounded-xl"
          >
            Send
          </button>

        </div>

      </div>

    </main>

    <!-- SOURCES -->

    <aside class="w-80 border-l border-slate-800 p-4">

      <h2 class="text-lg font-semibold mb-4">
        Sources
      </h2>

      <!-- EMPTY -->

      <div
        v-if="sources.length === 0"
        class="text-sm text-slate-500"
      >
        No sources yet
      </div>

      <!-- SOURCES LIST -->

      <div class="space-y-4">

        <div
          v-for="source in sources"
          :key="source.id"
          class="bg-slate-900 border border-slate-800
                 rounded-xl p-4"
        >

          <!-- FILE -->

          <div class="text-sm text-blue-400 mb-2">

            {{ source.filename }}

          </div>

          <!-- PAGE -->

          <div class="text-xs text-slate-500 mb-3">

            Page:
            {{ source.page_number || "Unknown" }}

          </div>

          <!-- CONTENT -->

          <p class="text-sm leading-relaxed text-slate-200">

            {{ source.content }}

          </p>

          <!-- DISTANCE -->

          <div class="mt-3 text-xs text-slate-500">

            Similarity:
            {{ Number(source.distance).toFixed(4) }}

          </div>

        </div>

      </div>

    </aside>

  </div>

</template>