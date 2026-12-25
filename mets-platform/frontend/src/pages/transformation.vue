<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { onMounted } from 'vue'
import { useSession } from '../composables/useSession'

const router = useRouter()

const { API_BASE, sessionId, completedStages, initSession } = useSession()

onMounted(async () => {
  await initSession()
  // Then run your fetch(`${API_BASE}/sessions/${sessionId.value}/...`) calls
})

// Filter tabs for Element Bank
const categories = ['All', 'Matter', 'Affair', 'Relation']
const activeCategory = ref('All')

// Sample elements carried over from Stage 2 (Extension)
// Replace with API/store data when connected to your backend
const elements = ref([
  {
    id: 'el-1',
    type: 'Matter',
    title: 'Recycled PETG',
    description: 'Renewable material',
  },
  {
    id: 'el-2',
    type: 'Affair',
    title: 'Fold to store',
    description: 'Space-saving action',
  },
  {
    id: 'el-3',
    type: 'Relation',
    title: 'Hinged connection',
    description: 'Fixed rotation point',
  },
  {
    id: 'el-4',
    type: 'Matter',
    title: 'Magnetic insert',
    description: 'Snaps into position',
  },
])

// Selected elements & transformation rule
const selectedElementIds = ref(['el-1', 'el-3'])
const selectedRule = ref('Substitution')
const conceptsCount = ref(0)

const rules = [
  { id: 'Substitution', label: 'Substitution' },
  { id: 'Increase / decrease', label: 'Increase / decrease' },
  { id: 'Expansion / contraction', label: 'Expansion / contraction' },
  { id: 'Decomposition', label: 'Decomposition' },
  { id: 'Duplication', label: 'Duplication' },
]

// AI Coach hints that cycle on click
const aiHints = [
  'Swap the rigid joint for a hinge so it can fold flat when not in use.',
  'Replace the standard plastic body with Recycled PETG for a lighter, sustainable build.',
  'Add a Magnetic insert to snap the folded frame securely together.',
]
const hintIndex = ref(0)
const currentHint = computed(() => aiHints[hintIndex.value])

const nextHint = () => {
  hintIndex.value = (hintIndex.value + 1) % aiHints.length
}

const filteredElements = computed(() => {
  if (activeCategory.value === 'All') return elements.value
  return elements.value.filter((el) => el.type === activeCategory.value)
})

const selectedElements = computed(() =>
  elements.value.filter((el) => selectedElementIds.value.includes(el.id))
)

const toggleElement = (id) => {
  const idx = selectedElementIds.value.indexOf(id)
  if (idx === -1) {
    selectedElementIds.value.push(id)
  } else {
    selectedElementIds.value.splice(idx, 1)
  }
}

const typeBadgeClass = (type) => {
  if (type === 'Matter') return 'text-violet-700 bg-violet-50'
  if (type === 'Affair') return 'text-amber-700 bg-amber-50'
  return 'text-sky-700 bg-sky-50'
}

const applyTransformation = async () => {
  if (selectedElements.value.length === 0) return
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/stage3/concepts`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      elements: selectedElements.value,
      rule: selectedRule.value,
    }),
  })
  if (res.ok) {
    const data = await res.json()
    conceptsCount.value = data.count
  }
}
</script>

<template>
  <div class="min-h-screen bg-[#f6f7fb] text-gray-900 flex flex-col">
    <!-- Top Header -->
    <header class="bg-white border-b border-gray-200/80">
      <div class="max-w-6xl mx-auto px-6 py-4 flex items-center gap-4">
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
    </header>

    <!-- Stage Header -->
    <section class="max-w-6xl w-full mx-auto px-6 pt-10 pb-6">
      <p class="text-[11px] font-bold tracking-widest text-amber-600 uppercase mb-2">
        Stage 03 / 04 · Challenge 01 / Small-space study
      </p>
      <div class="flex items-center gap-3.5 mb-2">
        <div class="w-10 h-10 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center font-bold text-lg">
          T
        </div>
        <h1 class="text-3xl font-extrabold tracking-tight">Transformation</h1>
      </div>
      <p class="text-sm text-gray-500">
        Combine extended elements and turn them into a new product or service concept.
      </p>
    </section>

    <!-- Main Workspace -->
    <main class="max-w-6xl w-full mx-auto px-6 pb-10 grid grid-cols-1 lg:grid-cols-12 gap-6 flex-1">
      <!-- Left Column: Element Bank -->
      <section class="lg:col-span-5 bg-white border border-gray-200 rounded-2xl p-6 flex flex-col">
        <p class="text-[10px] font-bold tracking-widest text-gray-400 uppercase mb-1">
          Source / Stage 02
        </p>
        <h2 class="text-lg font-bold mb-1">Element bank</h2>
        <p class="text-xs text-gray-500 mb-4">
          Select elements from your Extension stage.
        </p>

        <!-- Category Filter Pills -->
        <div class="flex flex-wrap gap-2 mb-5">
          <button
            v-for="cat in categories"
            :key="cat"
            type="button"
            @click="activeCategory = cat"
            class="px-3 py-1 rounded-full text-xs font-semibold transition-colors cursor-pointer"
            :class="
              activeCategory === cat
                ? 'bg-[#6344f5] text-white'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            "
          >
            {{ cat }}
          </button>
        </div>

        <!-- Element Cards -->
        <div class="space-y-3 flex-1">
          <button
            v-for="el in filteredElements"
            :key="el.id"
            type="button"
            @click="toggleElement(el.id)"
            class="w-full text-left p-4 rounded-xl border transition-all cursor-pointer"
            :class="
              selectedElementIds.includes(el.id)
                ? 'border-[#6344f5] bg-violet-50/40 ring-1 ring-[#6344f5]'
                : 'border-gray-200 bg-white hover:border-gray-300'
            "
          >
            <div class="flex items-center justify-between mb-1">
              <span
                class="text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider"
                :class="typeBadgeClass(el.type)"
              >
                {{ el.type }}
              </span>
              <span
                v-if="selectedElementIds.includes(el.id)"
                class="text-[11px] font-semibold text-[#6344f5]"
              >
                Selected
              </span>
            </div>
            <h3 class="text-sm font-bold text-gray-900">{{ el.title }}</h3>
            <p class="text-xs text-gray-500">{{ el.description }}</p>
          </button>
        </div>

        <!-- Helpful Tip -->
        <div class="mt-5 bg-violet-50/60 border border-violet-100 rounded-xl p-3.5 text-xs text-gray-600">
          <strong class="text-violet-700 block mb-0.5">What is it?</strong>
          Element bank is what you already have; mix two or more to invent a fresh direction.
        </div>
      </section>

      <!-- Right Column: Build a Transformation -->
      <section class="lg:col-span-7 bg-white border border-gray-200 rounded-2xl p-6 flex flex-col">
        <p class="text-[10px] font-bold tracking-widest text-gray-400 uppercase mb-1">
          Creation / Stage 03
        </p>
        <h2 class="text-lg font-bold mb-1">Build a transformation</h2>
        <p class="text-xs text-gray-500 mb-5">
          Combine elements, then apply one Extenics rule.
        </p>

        <!-- Step 01: Chosen Elements -->
        <div class="mb-6">
          <h3 class="text-xs font-bold text-gray-700 mb-2">01 · Chosen elements</h3>
          <div class="flex flex-wrap gap-2 min-h-[36px] p-2.5 bg-gray-50 border border-dashed border-gray-300 rounded-xl">
            <span
              v-for="el in selectedElements"
              :key="el.id"
              class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-white border border-gray-200 text-xs font-semibold text-gray-800 shadow-2xs"
            >
              {{ el.title }}
              <button
                type="button"
                @click="toggleElement(el.id)"
                class="text-gray-400 hover:text-gray-700 cursor-pointer"
                aria-label="Remove element"
              >
                ×
              </button>
            </span>
            <span v-if="selectedElements.length === 0" class="text-xs text-gray-400 self-center px-1">
              Click elements on the left to add them here.
            </span>
          </div>
        </div>

        <!-- Step 02: Apply a Rule -->
        <div class="mb-6">
          <h3 class="text-xs font-bold text-gray-700 mb-2">02 · Apply a rule</h3>
          <div class="space-y-2">
            <label
              v-for="rule in rules"
              :key="rule.id"
              class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl border cursor-pointer transition-colors"
              :class="
                selectedRule === rule.id
                  ? 'border-[#6344f5] bg-violet-50/50 text-[#6344f5] font-semibold'
                  : 'border-gray-200 hover:bg-gray-50 text-gray-700'
              "
            >
              <input
                v-model="selectedRule"
                type="radio"
                :value="rule.id"
                class="text-[#6344f5] focus:ring-[#6344f5]"
              />
              <span class="text-sm">{{ rule.label }}</span>
            </label>
          </div>
        </div>

        <!-- AI Coach Suggestion Box -->
        <div class="bg-[#f6f7fb] border border-gray-200/80 rounded-xl p-4 mb-5">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[10px] font-bold tracking-widest text-[#6344f5] uppercase">
              ✨ AI Coach · Suggested Hint
            </span>
          </div>
          <p class="text-sm font-medium text-gray-800 mb-3">
            {{ currentHint }}
          </p>
          <button
            type="button"
            @click="nextHint"
            class="text-xs font-semibold text-[#6344f5] hover:text-[#5132e0] cursor-pointer"
          >
            + Get another hint
          </button>
        </div>

        <!-- Applied Change Preview -->
        <div class="border-t border-gray-100 pt-4 mt-auto flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div class="text-xs text-gray-500">
            <span class="font-bold text-gray-700 uppercase tracking-wider block">
              Applied change · {{ selectedRule }}
            </span>
            <span>
              {{ selectedElements.map((e) => e.title).join(' + ') || 'Select elements to preview' }}
            </span>
          </div>

          <button
            type="button"
            :disabled="selectedElements.length === 0"
            @click="applyTransformation"
            class="px-5 py-2.5 rounded-lg text-sm font-semibold transition-colors whitespace-nowrap"
            :class="
              selectedElements.length > 0
                ? 'bg-[#6344f5] hover:bg-[#5132e0] text-white cursor-pointer'
                : 'bg-gray-100 text-gray-400 cursor-not-allowed'
            "
          >
            Save concept →
          </button>
        </div>
      </section>
    </main>

    <!-- Bottom Navigation Bar -->
    <footer class="bg-white border-t border-gray-200/80">
      <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between text-sm">
        <button
          type="button"
          @click="router.push('/extension')"
          class="font-semibold text-[#6344f5] hover:text-[#5132e0] cursor-pointer"
        >
          ← Back to Extension
        </button>

        <span class="text-xs text-gray-500">
          {{ conceptsCount }} concept{{ conceptsCount === 1 ? '' : 's' }} submitted · Auto-saved
        </span>

        <button
          type="button"
          @click="router.push('/selection')"
          class="font-semibold text-gray-700 hover:text-gray-900 cursor-pointer"
        >
          Next: Selection →
        </button>
      </div>
    </footer>
  </div>
</template>