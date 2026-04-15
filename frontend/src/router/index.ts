import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layout/MainLayout.vue'
import DashboardView from '@/views/DashboardView.vue'
import ImportView from '@/views/ImportView.vue'
import CityView from '@/views/CityView.vue'
import SalaryView from '@/views/SalaryView.vue'
import SkillsView from '@/views/SkillsView.vue'
import AiView from '@/views/AiView.vue'
import AboutView from '@/views/AboutView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: MainLayout,
      children: [
        {
          path: '',
          name: 'dashboard',
          component: DashboardView,
        },
        {
          path: 'city',
          name: 'city',
          component: CityView,
        },
        {
          path: 'salary',
          name: 'salary',
          component: SalaryView,
        },
        {
          path: 'skills',
          name: 'skills',
          component: SkillsView,
        },
        {
          path: 'ai',
          name: 'ai',
          component: AiView,
        },
        {
          path: 'import',
          name: 'import',
          component: ImportView,
        },
        {
          path: 'about',
          name: 'about',
          component: AboutView,
        },
      ],
    },
  ],
})

export default router
