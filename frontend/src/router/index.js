import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('../views/HomeView.vue')
  },
  {
    path: '/lobby/:code',
    name: 'lobby',
    component: () => import('../views/LobbyView.vue'),
    props: true
  },
  {
    path: '/game/:code',
    name: 'game',
    component: () => import('../views/GameView.vue'),
    props: true
  },
  {
    path: '/join/:code?',
    name: 'join',
    component: () => import('../views/HomeView.vue'),
    props: true
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
