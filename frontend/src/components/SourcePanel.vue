<script setup>
defineProps({
  sources: Array
});
</script>

<template>
  <aside class="w-80 border-l border-slate-800 p-4">

    <h2 class="font-semibold mb-4">Sources</h2>

    <div v-if="!sources.length" class="text-slate-500 text-sm">
      No sources yet
    </div>

    <div class="space-y-3">

      <div
        v-for="(s, i) in sources"
        :key="i"
        class="bg-slate-900 border border-slate-800 p-3 rounded"
      >
        <div class="text-sm text-slate-300">
          {{ s.filename }}
        </div>

        <div class="text-xs text-slate-400 mt-1">
          Similarity: {{ s.distance?.toFixed(3) }}
        </div>

      </div>

    </div>

  </aside>
</template>