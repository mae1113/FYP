<script setup>
import { useRouter } from 'vue-router'

defineProps({
  bgClass: {
    type: String,
    default: 'bg-white',
  },
  maxWidth: {
    type: String,
    default: 'max-w-5xl',
  },
})

const router = useRouter()
</script>

<template>
  <header :class="[bgClass, 'border-b border-gray-200/70']">
    <div :class="[maxWidth, 'mx-auto px-6 py-4 flex items-center justify-between']">
      <div class="flex items-center gap-4">
        <button
          type="button"
          @click="router.push('/')"
          class="font-extrabold text-xl tracking-tight text-[#6344f5] cursor-pointer"
        >
          METS
        </button>
        <span class="w-px h-5 bg-gray-300" aria-hidden="true"></span>
        <span class="text-sm text-gray-500">Innovation playground</span>
      </div>

      <!-- Optional right-side content (e.g. Demo mode toggle on index.vue) -->
      <div>
        <slot />
      </div>
    </div>
  </header>
</template>