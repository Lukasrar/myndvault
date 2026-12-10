import { createRouter, createWebHistory } from 'vue-router'
import RouteChat from './views/Chat.vue'
import RouteMemories from './views/Memories.vue'
import RouteImport from './views/ImportResume.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/import' },
    { path: '/import', component: RouteImport },
    { path: '/memories', component: RouteMemories },
    { path: '/chat', component: RouteChat },
    { path: '/:pathMatch(.*)*', redirect: '/import' },
  ],
})

export default router
