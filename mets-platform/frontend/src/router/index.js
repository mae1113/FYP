import { createRouter, createWebHistory } from 'vue-router'
import IndexPage from '../pages/index.vue'
import TransformationPage from '../pages/transformation.vue'
import SelectionPage from '../pages/selection.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: IndexPage },
    { path: '/transformation', component: TransformationPage },
    { path: '/selection', component: SelectionPage },
  ],
})