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

// Evaluation criteria (weights sum to 100%)
const criteria = [
  { key: 'feasibility', label: 'Feasibility', description: 'Easy to build or 3D print', weight: 0.35 },
  { key: 'novelty', label: 'Novelty', description: 'Originality of the concept', weight: 0.3 },
  { key: 'impact', label: 'Conflict resolution', description: 'Solves the small-space problem', weight: 0.35 },
]

// Sample concepts carried over from Stage 03 (Transformation)
// Replace with API/store data when connected to your backend
const concepts = ref([
  {
    id: 'c-1',
    title: 'Fold-flat caddy',
    rule: 'Substitution',
    elements: ['Recycled PETG', 'Fold to store', 'Hinged connection'],
    summary: 'A collapsible desk organizer that folds flat when not in use.',
    scores: { feasibility: 4, novelty: 4, impact: 5 },
  },
  {
    id: 'c-2',
    title: 'Stackable tray',
    rule: 'Increase / decrease',
    elements: ['Recycled PETG', 'Magnetic insert'],
    summary: 'Modular vertical trays that snap together with magnets.',
    scores: { feasibility: 5, novelty: 3, impact: 4 },
  },
  {
    id: 'c-3',
    title: 'Minimal pen rack',
    rule: 'Decomposition',
    elements: ['Recycled PETG', 'Hinged connection'],
    summary: 'A detachable, lightweight rack that clips onto a desk edge.',
    scores: { feasibility: 5, novelty: 2, impact: 3 },
  },
])

const selectedConceptId = ref('c-1')
const isSubmitted = ref(false)
const finalNotes = ref('')

// Calculate weighted score out of 100
const getTotalScore = (scores) => {
  const weighted = criteria.reduce((sum, c) => sum + (scores[c.key] / 5) * c.weight, 0)
  return Math.round(weighted * 100)
}

// Ranked list sorted by highest score first
const rankedConcepts = computed(() =>
  [...concepts.value]
    .map((c) => ({ ...c, totalScore: getTotalScore(c.scores) }))
    .sort((a, b) => b.totalScore - a.totalScore)
)

const activeConcept = computed(() =>
  concepts.value.find((c) => c.id === selectedConceptId.value)
)

const winningConcept = computed(() => rankedConcepts.value[0])

const finalizeSelection = () => {
  isSubmitted.value = true
  // TODO: POST winningConcept + finalNotes to your Flask/Node backend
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
      <p class="text-[11px] font-bold tracking-widest text-sky-600 uppercase mb-2">
        Stage 04 / 04 · Challenge 01 / Small-space study
      </p>
      <div class="flex items-center gap-3.5 mb-2">
        <div class="w-10 h-10 rounded-xl bg-sky-100 text-sky-700 flex items-center justify-center font-bold text-lg">
          S
        </div>
        <h1 class="text-3xl font-extrabold tracking-tight">Selection</h1>
      </div>
      <p class="text-sm text-gray-500">
        Evaluate your transformed concepts against criteria and choose the strongest solution.
      </p>
    </section>

    <!-- Main Workspace -->
    <main class="max-w-6xl w-full mx-auto px-6 pb-10 grid grid-cols-1 lg:grid-cols-12 gap-6 flex-1">
      <!-- Left Column: Concept List / Ranking -->
      <section class="lg:col-span-5 bg-white border border-gray-200 rounded-2xl p-6 flex flex-col">
        <p class="text-[10px] font-bold tracking-widest text-gray-400 uppercase mb-1">
          Source / Stage 03
        </p>
        <h2 class="text-lg font-bold mb-1">Ranked concepts</h2>
        <p class="text-xs text-gray-500 mb-5">
          Select a concept to adjust its scores. Rankings update automatically.
        </p>

        <div class="space-y-3 flex-1">
          <button
            v-for="(concept, index) in rankedConcepts"
            :key="concept.id"
            type="button"
            @click="selectedConceptId = concept.id"
            class="w-full text-left p-4 rounded-xl border transition-all cursor-pointer"
            :class="
              selectedConceptId === concept.id
                ? 'border-[#6344f5] bg-violet-50/40 ring-1 ring-[#6344f5]'
                : 'border-gray-200 bg-white hover:border-gray-300'
            "
          >
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-2">
                <span
                  class="text-[10px] font-bold px-2 py-0.5 rounded-full"
                  :class="
                    index === 0
                      ? 'bg-emerald-50 text-emerald-700'
                      : 'bg-gray-100 text-gray-600'
                  "
                >
                  #{{ index + 1 }}
                </span>
                <span class="text-[10px] font-semibold uppercase tracking-wider text-gray-400">
                  {{ concept.rule }}
                </span>
              </div>
              <span class="text-sm font-extrabold text-[#6344f5]">
                {{ concept.totalScore }} pts
              </span>
            </div>

            <h3 class="text-sm font-bold text-gray-900">{{ concept.title }}</h3>
            <p class="text-xs text-gray-500 mt-0.5">{{ concept.summary }}</p>
          </button>
        </div>
      </section>

      <!-- Right Column: Evaluation Rubric & Final Pick -->
      <section class="lg:col-span-7 bg-white border border-gray-200 rounded-2xl p-6 flex flex-col">
        <div v-if="activeConcept">
          <p class="text-[10px] font-bold tracking-widest text-gray-400 uppercase mb-1">
            Evaluation / Stage 04
          </p>
          <div class="flex items-start justify-between gap-4 mb-5">
            <div>
              <h2 class="text-lg font-bold">{{ activeConcept.title }}</h2>
              <p class="text-xs text-gray-500">{{ activeConcept.summary }}</p>
            </div>
            <span class="px-3 py-1 rounded-full bg-violet-50 text-[#6344f5] text-xs font-bold whitespace-nowrap">
              Score: {{ getTotalScore(activeConcept.scores) }} / 100
            </span>
          </div>

          <!-- Elements used -->
          <div class="flex flex-wrap gap-1.5 mb-6">
            <span
              v-for="el in activeConcept.elements"
              :key="el"
              class="px-2.5 py-1 rounded-lg bg-gray-100 text-gray-700 text-xs font-medium"
            >
              {{ el }}
            </span>
          </div>

          <!-- Sliders for Criteria -->
          <div class="space-y-5 mb-6">
            <div v-for="c in criteria" :key="c.key">
              <div class="flex items-center justify-between mb-1">
                <div>
                  <span class="text-sm font-semibold text-gray-800">{{ c.label }}</span>
                  <span class="text-xs text-gray-400 ml-2">({{ Math.round(c.weight * 100) }}% weight)</span>
                </div>
                <span class="text-sm font-bold text-[#6344f5]">
                  {{ activeConcept.scores[c.key] }} / 5
                </span>
              </div>
              <p class="text-xs text-gray-500 mb-2">{{ c.description }}</p>
              <input
                v-model.number="activeConcept.scores[c.key]"
                type="range"
                min="1"
                max="5"
                step="1"
                class="w-full accent-[#6344f5] cursor-pointer"
              />
            </div>
          </div>

          <!-- Decision Notes -->
          <div class="mb-6">
            <label for="final-notes" class="block text-xs font-bold text-gray-700 mb-2">
              Why choose this solution? (optional reflection)
            </label>
            <textarea
              id="final-notes"
              v-model="finalNotes"
              rows="3"
              placeholder="Summarize why your top-ranked concept best solves the conflict..."
              class="w-full rounded-xl border border-gray-200 px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#6344f5]/30 focus:border-[#6344f5]"
            ></textarea>
          </div>

          <!-- Winning Summary Bar -->
          <div class="border-t border-gray-100 pt-4 mt-auto flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div class="text-xs text-gray-500">
              <span class="font-bold text-emerald-700 uppercase tracking-wider block">
                Top-ranked concept
              </span>
              <span class="text-sm font-bold text-gray-900">
                {{ winningConcept.title }} ({{ winningConcept.totalScore }} / 100)
              </span>
            </div>

            <button
              type="button"
              @click="finalizeSelection"
              class="px-5 py-2.5 rounded-lg text-sm font-semibold transition-colors whitespace-nowrap cursor-pointer"
              :class="
                isSubmitted
                  ? 'bg-emerald-600 hover:bg-emerald-700 text-white'
                  : 'bg-[#6344f5] hover:bg-[#5132e0] text-white'
              "
            >
              {{ isSubmitted ? 'Selection saved ✓' : 'Confirm final selection' }}
            </button>
          </div>
        </div>
      </section>
    </main>

    <!-- Bottom Navigation Bar -->
    <footer class="bg-white border-t border-gray-200/80">
      <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between text-sm">
        <button
          type="button"
          @click="router.push('/transformation')"
          class="font-semibold text-[#6344f5] hover:text-[#5132e0] cursor-pointer"
        >
          ← Back to Transformation
        </button>

        <span class="text-xs text-gray-500">
          {{ isSubmitted ? 'Final concept locked in' : 'Auto-saved locally' }}
        </span>

        <button
          type="button"
          @click="router.push('/')"
          class="font-semibold text-gray-700 hover:text-gray-900 cursor-pointer"
        >
          Back to Home →
        </button>
      </div>
    </footer>
  </div>
</template>