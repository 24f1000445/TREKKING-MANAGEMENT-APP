
<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const treks = ref([])
const search = ref('')
const selectedDifficulty = ref('All')
const loading = ref(false)
const errorMessage = ref('')

const userDetails = JSON.parse(
  localStorage.getItem('userDetails') || 'null'
)

const userName = userDetails?.name || userDetails?.email || 'Trekker'

const userRole = userDetails?.roles || []

if (userRole.includes('admin')) {
  router.replace('/admin')
} else if (userRole.includes('staff')) {
  router.replace('/staff')
}

const filteredTreks = computed(() => {
  return treks.value.filter((trek) => {
    const matchesSearch =
      trek.name.toLowerCase().includes(search.value.toLowerCase()) ||
      trek.location.toLowerCase().includes(search.value.toLowerCase())

    const matchesDifficulty =
      selectedDifficulty.value === 'All' ||
      trek.difficulty === selectedDifficulty.value

    return matchesSearch && matchesDifficulty
  })
})

async function loadTreks() {
  if (!userDetails?.auth_token) {
    errorMessage.value = 'Please login to view treks.'
    return
  }

  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      'http://localhost:5000/api/treks',
      {
        headers: {
          'Authorization': userDetails.auth_token
        }
      }
    )

    // Show only Open treks to trekkers
    treks.value = response.data.filter(
      (trek) => trek.status === 'Open'
    )
  } catch (error) {
    console.error('Loading treks failed:', error)
    errorMessage.value =
      error.response?.data?.message ||
      'Could not load treks.'
  } finally {
    loading.value = false
  }
}

function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(loadTreks)
</script>


<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-success shadow-sm">
      <div class="container">
        <RouterLink class="navbar-brand fw-bold" to="/home">
          🌿TrekMate
        </RouterLink>

        <button
          class="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#trekNavbar"
          aria-controls="trekNavbar"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="trekNavbar">
          <ul class="navbar-nav ms-auto align-items-lg-center">
            <li class="nav-item">
              <RouterLink class="nav-link" to="/home">
                Home
              </RouterLink>
            </li>

            <li class="nav-item">
              <RouterLink class="nav-link" to="/my-bookings">
                My Bookings
              </RouterLink>
            </li>

            <li class="nav-item">
              <RouterLink class="nav-link" to="/profile">
                My Profile
              </RouterLink>
            </li>

            <li class="nav-item ms-lg-3">
              <button class="btn btn-light btn-sm" @click="logout">
                Logout
              </button>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <!-- Dashboard Content -->
    <div class="container py-4">
      <div class="mb-4">
        <h2 class="text-success">Trekking Dashboard</h2>
        <p>Welcome, {{ userName }}!</p>
      </div>

      <h4 class="mb-3">Explore Open Treks</h4>

      <!-- Search and Filter -->
      <div class="row g-2 mb-4">
        <div class="col-md-8">
          <input
            v-model="search"
            class="form-control"
            placeholder="Search by trek name or location"
          />
        </div>

        <div class="col-md-4">
          <select v-model="selectedDifficulty" class="form-select">
            <option value="All">All</option>
            <option value="Easy">Easy</option>
            <option value="Moderate">Moderate</option>
            <option value="Hard">Hard</option>
          </select>
        </div>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-4">
        Loading treks...
      </div>

      <!-- Error -->
      <div v-else-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
        <button
          class="btn btn-sm btn-outline-danger ms-2"
          @click="loadTreks"
        >
          Retry
        </button>
      </div>

      <!-- Empty State -->
      <div
        v-else-if="filteredTreks.length === 0"
      >
        No open treks found.
      </div>

      <!-- Trek Cards -->
      <div v-else class="row g-3">
        <div
          v-for="trek in filteredTreks"
          :key="trek.id"
          class="col-md-6 col-lg-4"
        >
          <div class="card h-100 shadow-sm">
            <div class="card-body">
              <span class="badge bg-success mb-2">
                {{ trek.status }}
              </span>

              <h5 class="card-title">{{ trek.name }}</h5>

              <p class="text-muted mb-2">
                📍 {{ trek.location }}
              </p>

              <p>
                {{ trek.description || 'No description available.' }}
              </p>

              <p class="mb-1">
                <strong>Difficulty:</strong> {{ trek.difficulty }}
              </p>

              <p class="mb-1">
                <strong>Duration:</strong> {{ trek.duration }} days
              </p>

              <p class="mb-1">
                <strong>Available slots:</strong>
                {{ trek.available_slots }}
              </p>

              <p class="mb-3">
                <strong>Start date:</strong> {{ trek.start_date }}
              </p>

              <button
                class="btn btn-success w-100"
                :disabled="trek.available_slots <= 0"
                @click="router.push('/treks/' + trek.id)"
              >
                View Trek Details
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

