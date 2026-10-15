
<template>
  <div class="min-vh-100 bg-light">
    <!-- Navbar -->
    <nav class="navbar navbar-dark bg-success shadow-sm">
      <div class="container">
        <span class="navbar-brand fw-bold">
          🌿TrekMate
        </span>

        <button class="btn btn-light btn-sm" @click="logout">
          Logout
        </button>
      </div>
    </nav>

    <div class="container py-4">
      <h2 class="fw-bold">Admin Dashboard</h2>
      <p class="text-muted">Manage your trekking activities here.</p>

      <p v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </p>

      <!-- Statistics -->
      <div class="row g-3 mt-2">
        <div class="col-md-3 col-sm-6">
          <div class="card shadow-sm border-0 p-3">
            <h6 class="text-muted">Total Treks</h6>
            <h2>{{ stats.total_treks }}</h2>
          </div>
        </div>

        <div class="col-md-3 col-sm-6">
          <div class="card shadow-sm border-0 p-3">
            <h6 class="text-muted">Total Users</h6>
            <h2>{{ stats.total_users }}</h2>
          </div>
        </div>

        <div class="col-md-3 col-sm-6">
          <div class="card shadow-sm border-0 p-3">
            <h6 class="text-muted">Total Staff</h6>
            <h2>{{ stats.total_staff }}</h2>
          </div>
        </div>

        <div class="col-md-3 col-sm-6">
          <div class="card shadow-sm border-0 p-3">
            <h6 class="text-muted">Total Bookings</h6>
            <h2>{{ stats.total_bookings }}</h2>
          </div>
        </div>
      </div>

      <!-- Management options -->
      <h4 class="mt-5 mb-3">Manage Application</h4>

      <div class="row g-3">
        <div class="col-md-4">
          <div class="card p-3 shadow-sm h-100">
            <h5>🥾 Manage Treks</h5>
            <p class="text-muted">Create, update and delete treks.</p>
            <button class="btn btn-success" @click="openSection('treks')">
              Manage Treks
            </button>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card p-3 shadow-sm h-100">
            <h5>👥 Manage Staff</h5>
            <p class="text-muted">View and add trekking staff.</p>
            <button class="btn btn-success" @click="openSection('staff')">
              Manage Staff
            </button>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card p-3 shadow-sm h-100">
            <h5>🧑‍🤝‍🧑 Manage Users</h5>
            <p class="text-muted">View and manage user accounts.</p>
            <button class="btn btn-success" @click="openSection('users')">
              Manage Users
            </button>
          </div>
        </div>
      </div>

      <p v-if="selectedSection" class="alert alert-info mt-4">
        {{ selectedSection }} section will be connected next.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const stats = ref({
  total_treks: 0,
  total_users: 0,
  total_staff: 0,
  total_bookings: 0
})

const errorMessage = ref('')
const selectedSection = ref('')

async function loadDashboard() {
  const userDetails = JSON.parse(
    localStorage.getItem('userDetails') || 'null'
  )

  if (!userDetails?.auth_token) {
    router.push('/login')
    return
  }

  if (!userDetails.roles?.includes('admin')) {
    router.push('/home')
    return
  }

  try {
    const response = await axios.get(
      'http://localhost:5000/api/admin/dashboard',
      {
        headers: {
          Authorization: userDetails.auth_token
        }
      }
    )

    stats.value = response.data
  } catch (error) {
    errorMessage.value =
      error.response?.data?.message ||
      'Could not load dashboard. Please check your login.'
  }
}

function openSection(section) {
  selectedSection.value = section
}

function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(loadDashboard)
</script>
