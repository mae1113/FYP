<script setup>
defineProps({
  stage: {
    type: Object,
    required: true,
  },
  unlocked: {
    type: Boolean,
    default: false,
  },
  completed: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['select'])
</script>

<template>
  <article
    class="border border-gray-200 rounded-2xl p-6 flex flex-col bg-white transition-shadow hover:shadow-sm"
    :class="{ 'opacity-65': !unlocked }"
  >
    <div class="flex items-center justify-between mb-5">
      <div
        class="w-11 h-11 rounded-xl flex items-center justify-center font-bold text-lg"
        :class="stage.badgeClass"
      >
        {{ stage.badge }}
      </div>

      <div class="flex items-center gap-2">
        <span
          v-if="completed"
          class="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700"
        >
          Done
        </span>
        <span class="text-xs font-semibold tracking-wider text-gray-400">
          {{ stage.label }}
        </span>
      </div>
    </div>

    <h3 class="text-lg font-bold mb-2">{{ stage.title }}</h3>
    <p class="text-sm text-gray-500 mb-6 flex-1">
      {{ stage.description }}
    </p>

    <button
      type="button"
      :disabled="!unlocked"
      @click="emit('select', stage)"
      class="w-full flex items-center justify-between px-4 py-3 rounded-lg text-sm font-semibold transition-colors"
      :class="
        unlocked
          ? 'bg-[#6344f5] hover:bg-[#5132e0] text-white cursor-pointer'
          : 'bg-gray-100 text-gray-400 cursor-not-allowed'
      "
    >
      <span>{{ unlocked ? stage.cta : `Complete Stage 0${stage.step - 1} first` }}</span>
      <span aria-hidden="true">{{ unlocked ? '→' : '🔒' }}</span>
    </button>
  </article>
</template>