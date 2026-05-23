<script setup>
import { ref, onMounted } from "vue";

import { uploadFile } from "../api/upload";
import { getDocuments } from "../api/documents";

// =========================================================
// STATE
// =========================================================

const uploading = ref(false);

const status = ref("");

const documents = ref([]);

// =========================================================
// LOAD DOCUMENTS
// =========================================================

async function loadDocuments() {

  try {

    const data = await getDocuments();

    documents.value = data;

  } catch (err) {

    console.error(err);

  }
}

// =========================================================
// HANDLE FILE UPLOAD
// =========================================================

async function handleUpload(event) {

  const file = event.target.files[0];

  if (!file) return;

  uploading.value = true;

  status.value = "Uploading document...";

  try {

    await uploadFile(file);

    // reload documents from backend
    await loadDocuments();

    status.value = "Upload successful";

  } catch (err) {

    console.error(err);

    status.value = "Upload failed";

  } finally {

    uploading.value = false;

  }
}

// =========================================================
// INITIAL LOAD
// =========================================================

onMounted(() => {

  loadDocuments();

});
</script>

<template>

  <aside class="w-72 border-r border-slate-800 p-4 bg-slate-950">

    <!-- HEADER -->

    <div>

      <h1 class="text-xl font-bold text-white">
        Notebook LLM Lite
      </h1>

      <p class="text-slate-400 text-sm mt-1">
        Multi-document RAG
      </p>

    </div>

    <!-- UPLOAD -->

    <div class="mt-8">

      <label class="block text-sm text-slate-300 mb-2">
        Upload PDF
      </label>

      <input
        type="file"
        accept="application/pdf"
        @change="handleUpload"
        class="w-full text-sm text-slate-300
               file:mr-4
               file:py-2
               file:px-4
               file:rounded-lg
               file:border-0
               file:bg-blue-600
               file:text-white
               hover:file:bg-blue-700"
      />

      <!-- STATUS -->

      <div
        v-if="uploading"
        class="text-blue-400 text-sm mt-3"
      >
        Uploading...
      </div>

      <div
        v-if="status"
        class="text-green-400 text-sm mt-2"
      >
        {{ status }}
      </div>

    </div>

    <!-- DOCUMENTS -->

    <div class="mt-8">

      <h2 class="text-sm font-semibold text-slate-300 mb-3">
        Documents
      </h2>

      <!-- EMPTY -->

      <div
        v-if="documents.length === 0"
        class="text-sm text-slate-500"
      >
        Upload PDFs and ask questions.
      </div>

      <!-- LIST -->

      <div class="space-y-3">

        <div
          v-for="doc in documents"
          :key="doc.id"
          class="bg-slate-900 border border-slate-800
                 rounded-xl p-3"
        >

          <div class="text-sm text-white break-words">
            {{ doc.filename }}
          </div>

          <div class="text-xs text-slate-400 mt-1">
            Uploaded document
          </div>

        </div>

      </div>

    </div>

  </aside>

</template>