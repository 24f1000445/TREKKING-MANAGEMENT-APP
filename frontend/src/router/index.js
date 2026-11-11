
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue')
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue')
    },
    {
      path: '/home',
      name: 'home',
      component: () => import('../views/HomeView.vue')
    },

    {
      path:'/admin',
      name:'admin',
      component: () => import('../views/AdminView.vue')
    },
    {
      path: '/admin/treks',
      name: 'manage-treks',
      component: () => import('../views/ManageTrekView.vue')
    },
    {
      path: '/treks/:id',
      name: 'trek-details',
      component: () => import('../views/TrekDetailView.vue')
    },
    {
      path: '/admin/staff',
      name: 'manage-staff',
      component: () => import('../views/ManageStaffView.vue')
    },
    {
      path: '/profile',
      name: 'user-profile',
      component: () => import('../views/UserProfileView.vue')
    },
    {
      path: '/my-bookings',
      name: 'my-bookings',
      component: () => import('../views/MyBookingView.vue')
    },
    {
      path: '/admin/users',
      name: 'manage-users',
      component: () => import('../views/ManageUserView.vue')
    },

    {
      path: '/staff',
      name: 'staff-dashboard',
      component: () => import('../views/Staff_DashboardView.vue')
    },
    {
      path: '/staff/treks/:id',
      name: 'StaffManageTrek',
      component: () => import('../views/StaffManageTrekView.vue')
    }
  ]
})

export default router

