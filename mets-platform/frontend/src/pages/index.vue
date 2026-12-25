<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// Tracks completed stages (swap with your API/store once backend is wired up)
const completedStages = ref([])
const demoMode = ref(false)

const stages = [
  {
    id: 'model',
    step: 1,
    badge: 'M',
    label: 'STAGE 01',
    title: 'Model',
    description: 'Explore an example and understand how it works using matter, affair, and relation elements.',
    cta: 'Play Model',
    route: '/model',
    badgeClass: 'bg-violet-100 text-violet-700',
  },
  {
    id: 'extension',
    step: 2,
    badge: 'E',
    label: 'STAGE 02',
    title: 'Extension',
    description: 'Build on an idea by adding new functions or features using extension analysis.',
    cta: 'Play Extension',
    route: '/extension',
    badgeClass: 'bg-lime-100 text-lime-800',
  },
  {
    id: 'transformation',
    step: 3,
    badge: 'T',
    label: 'STAGE 03',
    title: 'Transformation',
    description: 'Turn extended ideas into new product or service concepts with AI and 3D previews.',
    cta: 'Play Transformation',
    route: '/transformation',
    badgeClass: 'bg-amber-100 text-amber-800',
  },
  {
    id: 'selection',
    step: 4,
    badge: 'S',
    label: 'STAGE 04',
    title: 'Selection',
    description: 'Evaluate your concepts against criteria and choose the strongest solution.',
    cta: 'Play Selection',
    route: '/selection',
    badgeClass: 'bg-sky-100 text-sky-800',
  },
]

const isUnlocked = (step) => {
  if (demoMode.value || step === 1) return true
  return completedStages.value.includes(step - 1)
}

const isCompleted = (step) => completedStages.value.includes(step)

const goToStage = (stage) => {
  if (!isUnlocked(stage.step)) return
  router.push(demoMode.value ? `${stage.route}?demo=true` : stage.route)
}

const progressPercent = computed(() => (completedStages.value.length / stages.length) * 100)
</script>

<template>
  <div class="min-h-screen bg-white text-gray-900 flex flex-col">
    <!-- Header -->
    <header class="bg-[#f6f7fb] border-b border-gray-200/70">
      <div class="max-w-5xl mx-auto px-6 py-5 flex items-center justify-between">
        <div class="flex items-center gap-4">
          <span class="font-extrabold text-xl tracking-tight text-[#6344f5]">METS</span>
          <span class="w-px h-5 bg-gray-300" aria-hidden="true"></span>
          <span class="text-sm text-gray-500">Innovation playground</span>
        </div>

        <!-- Sandbox / Demo bypass for presentations -->
        <label class="flex items-center gap-2 text-xs text-gray-600 cursor-pointer select-none">
          <input
            v-model="demoMode"
            type="checkbox"
            class="rounded border-gray-300 text-[#6344f5] focus:ring-[#6344f5]"
          />
          Demo mode (unlock all stages)
        </label>
      </div>
    </header>

    <!-- Hero -->
    <section class="bg-[#f6f7fb]">
      <div class="max-w-5xl mx-auto px-6 pt-14 pb-16">
        <p class="text-xs font-bold tracking-widest text-[#6344f5] uppercase mb-3">
          Four stages. Endless possibilities.
        </p>
        <h1 class="text-4xl sm:text-5xl font-extrabold tracking-tight leading-tight text-gray-900">
          Think differently.<br />
          Make something new.
        </h1>

        <!-- Subtle progress bar -->
        <div v-if="completedStages.length > 0" class="mt-8 max-w-sm">
          <div class="flex justify-between text-xs text-gray-500 mb-1.5">
            <span>Progress</span>
            <span>{{ completedStages.length }} / 4 stages completed</span>
          </div>
          <div class="h-1.5 w-full bg-gray-200 rounded-full overflow-hidden">
            <div
              class="h-full bg-[#6344f5] transition-all duration-300"
              :style="{ width: `${progressPercent}%` }"
            />
          </div>
        </div>
      </div>
    </section>

    <!-- Stage Selection -->
    <main class="max-w-5xl w-full mx-auto px-6 py-12 flex-1">
      <h2 class="text-xl font-bold mb-6">Choose your stage</h2>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
        <article
          v-for="stage in stages"
          :key="stage.id"
          class="border border-gray-200 rounded-2xl p-6 flex flex-col bg-white transition-shadow hover:shadow-sm"
          :class="{ 'opacity-65': !isUnlocked(stage.step) }"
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
                v-if="isCompleted(stage.step)"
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
            :disabled="!isUnlocked(stage.step)"
            @click="goToStage(stage)"
            class="w-full flex items-center justify-between px-4 py-3 rounded-lg text-sm font-semibold transition-colors"
            :class="
              isUnlocked(stage.step)
                ? 'bg-[#6344f5] hover:bg-[#5132e0] text-white cursor-pointer'
                : 'bg-gray-100 text-gray-400 cursor-not-allowed'
            "
          >
            <span>{{ isUnlocked(stage.step) ? stage.cta : `Complete Stage 0${stage.step - 1} first` }}</span>
            <span aria-hidden="true">{{ isUnlocked(stage.step) ? '→' : '🔒' }}</span>
          </button>
        </article>
      </div>
    </main>

    <!-- Info Banner & Footer -->
    <footer class="max-w-5xl w-full mx-auto px-6 pb-12">
      <div class="bg-[#f6f7fb] rounded-xl px-5 py-3.5 text-sm text-gray-500 flex items-center gap-3 mb-8">
        <span class="w-5 h-5 rounded-full bg-gray-200 text-gray-700 text-xs font-bold flex items-center justify-center shrink-0">
          1
        </span>
        <p>
          <strong class="text-gray-900">New to METS?</strong>
          Start with Model and work through the four stages in order.
        </p>
      </div>

      <p class="text-xs text-gray-400">
        <strong class="text-gray-600">METS</strong> / Model · Extension · Transformation · Selection
      </p>
    </footer>
  </div>
</template>