
<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const dashboard = ref({
  total_treks: 0,
  open_treks: 0,
  completed_treks: 0,
  total_participants: 0,
  treks: []
})

const loading = ref(false)
const errorMessage = ref('')
const search = ref('')
const selectedStatus = ref('All')

function getUserDetails() {
  return JSON.parse(
    localStorage.getItem('userDetails') || 'null'
  )
}

const userName = getUserDetails()?.name || 'Trek Staff'

function getHeaders() {
  return {
    Authorization: getUserDetails()?.auth_token || ''
  }
}

const filteredTreks = computed(() => {
  return dashboard.value.treks.filter(trek => {

    const text = search.value.toLowerCase()

    const matchesSearch =
      (trek.name || '').toLowerCase().includes(text) ||
      (trek.location || '').toLowerCase().includes(text)

    const matchesStatus =
      selectedStatus.value === 'All' ||
      (trek.status || '').toLowerCase() ===
        selectedStatus.value.toLowerCase()

    return matchesSearch && matchesStatus
  })
})

function statusClass(status) {
  const value = (status || '').toLowerCase()

  if (value === 'open') return 'bg-success'
  if (value === 'completed') return 'bg-primary'
  if (value === 'cancelled') return 'bg-danger'
  if (value === 'pending') return 'bg-warning text-dark'

  return 'bg-secondary'
}

async function loadDashboard() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      'http://localhost:5000/api/staff/dashboard',
      {
        headers: getHeaders()
      }
    )

    dashboard.value = response.data

  } catch (error) {
    console.error('Staff dashboard error:', error)

    errorMessage.value =
      error.response?.data?.message ||
      'Could not load staff dashboard.'

  } finally {
    loading.value = false
  }
}

function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(() => {
  const user = getUserDetails()

  if (!user?.auth_token) {
    router.replace('/login')
    return
  }

  if (!user.roles?.includes('staff')) {
    router.replace(
      user.roles?.includes('admin') ? '/admin' : '/home'
    )
    return
  }

  loadDashboard()
})
</script>

<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-success shadow-sm">
      <div class="container">

        <span class="navbar-brand fw-bold">
          🌿 TrekMate
        </span>

        <div class="d-flex gap-2">
          <button
            class="btn btn-light btn-sm"
            @click="logout"
          >
            Logout
          </button>
        </div>

      </div>
    </nav>

    <div class="container py-4">

      <!-- Heading -->
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h2 class="text-success mb-1">
            Staff Dashboard
          </h2>

          <p class="text-muted mb-0">
            Welcome, {{ userName }}! Manage your assigned treks.
          </p>
        </div>

        <button
          class="btn btn-outline-success"
          :disabled="loading"
          @click="loadDashboard"
        >
          Refresh
        </button>
      </div>

      <!-- Statistics -->
      <div class="row g-3 mb-4">

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Assigned Treks</p>
              <h3 class="mb-0">
                {{ dashboard.total_treks }}
              </h3>
            </div>
          </div>
        </div>

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Open Treks</p>
              <h3 class="text-success mb-0">
                {{ dashboard.open_treks }}
              </h3>
            </div>
          </div>
        </div>

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Total Participants</p>
              <h3 class="text-primary mb-0">
                {{ dashboard.total_participants }}
              </h3>
            </div>
          </div>
        </div>

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Completed Treks</p>
              <h3 class="mb-0">
                {{ dashboard.completed_treks }}
              </h3>
            </div>
          </div>
        </div>

      </div>

      <!-- Error -->
      <div v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}

        <button
          class="btn btn-sm btn-outline-danger ms-2"
          @click="loadDashboard"
        >
          Retry
        </button>
      </div>

      <!-- Assigned Treks -->
      <div class="card shadow-sm">

        <div class="card-header bg-white py-3">
          <h5 class="text-success mb-0">
            My Assigned Treks
          </h5>
        </div>

        <div class="card-body">

          <!-- Search -->
          <div class="row g-2 mb-4">

            <div class="col-md-8">
              <input
                v-model="search"
                class="form-control"
                placeholder="Search trek name or location"
              />
            </div>

            <div class="col-md-4">
              <select
                v-model="selectedStatus"
                class="form-select"
              >
                <option value="All">All Status</option>
                <option value="Open">Open</option>
                <option value="Pending">Pending</option>
                <option value="Completed">Completed</option>
                <option value="Cancelled">Cancelled</option>
              </select>
            </div>

          </div>

          <!-- Loading -->
          <div v-if="loading" class="text-center py-5">
            <div
              class="spinner-border text-success"
              role="status"
            ></div>

            <p class="text-muted mt-2">
              Loading assigned treks...
            </p>
          </div>

          <!-- Empty -->
          <div
            v-else-if="filteredTreks.length === 0"
            class="text-center py-5"
          >
            <h5 class="text-muted">
              No assigned treks found.
            </h5>

            <p class="text-muted">
              Treks assigned by Admin will appear here.
            </p>
          </div>

          <!-- Trek Cards -->
          <div v-else class="row g-3">

            <div
              v-for="trek in filteredTreks"
              :key="trek.id"
              class="col-md-6 col-lg-4"
            >
              <div class="card h-100 shadow-sm">

                <div class="card-body d-flex flex-column">

                  <div class="d-flex justify-content-between align-items-center mb-2">
                    <h5 class="card-title mb-0">
                      {{ trek.name }}
                    </h5>

                    <span
                      class="badge"
                      :class="statusClass(trek.status)"
                    >
                      {{ trek.status }}
                    </span>
                  </div>

                  <p class="text-muted mb-2">
                    📍 {{ trek.location }}
                  </p>

                  <p class="small">
                    {{ trek.description || 'No description available.' }}
                  </p>

                  <p class="mb-1">
                    <strong>Difficulty:</strong>
                    {{ trek.difficulty }}
                  </p>

                  <p class="mb-1">
                    <strong>Duration:</strong>
                    {{ trek.duration }} days
                  </p>

                  <p class="mb-1">
                    <strong>Start Date:</strong>
                    {{ trek.start_date }}
                  </p>

                  <p class="mb-1">
                    <strong>Available Slots:</strong>
                    {{ trek.available_slots }} / {{ trek.total_slots }}
                  </p>

                  <p class="mb-3">
                    <strong>Participants:</strong>
                    {{ trek.participants }}
                  </p>

                  <button
                    class="btn btn-success w-100 mt-auto"
                    @click="router.push('/staff/treks/' + trek.id)"
                  >
                    Manage Trek
                  </button>

                </div>
              </div>
            </div>

          </div>

        </div>
      </div>

    </div>
  </div>
</template>
