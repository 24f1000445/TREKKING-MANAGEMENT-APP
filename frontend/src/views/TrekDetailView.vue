
<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter, RouterLink } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

const trek = ref(null)
const loading = ref(false)
const errorMessage = ref('')
const bookingMessage = ref('')
const bookingLoading = ref(false)

const userDetails = JSON.parse(
  localStorage.getItem('userDetails') || 'null'
)

async function loadTrekDetails() {
  if (!userDetails?.auth_token) {
    router.push('/login')
    return
  }

  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      `http://localhost:5000/api/treks/${route.params.id}`,
      {
        headers: {
          Authorization: userDetails.auth_token
        }
      }
    )

    trek.value = response.data
  } catch (error) {
    console.error('Trek details error:', error)

    errorMessage.value =
      error.response?.data?.message ||
      'Could not load trek details.'
  } finally {
    loading.value = false
  }
}

async function bookTrek() {
  if (!userDetails?.auth_token) {
    router.push('/login')
    return
  }

  bookingLoading.value = true
  bookingMessage.value = ''

  try {
    const response = await axios.post(
      'http://localhost:5000/api/bookings',
      {
        trek_id: Number(route.params.id)
      },
      {
        headers: {
          Authorization: userDetails.auth_token
        }
      }
    )

    bookingMessage.value = response.data.message
    await loadTrekDetails()

  } catch (error) {
    bookingMessage.value =
      error.response?.data?.message ||
      'Booking failed. Please try again.'
  } finally {
    bookingLoading.value = false
  }
}

function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(loadTrekDetails)
</script>

<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-success shadow-sm">
      <div class="container">

        <RouterLink class="navbar-brand fw-bold" to="/home">
          🌿 TrekMate
        </RouterLink>

        <div class="ms-auto d-flex align-items-center gap-3">
          <RouterLink class="nav-link text-white" to="/home">
            Home
          </RouterLink>

          <button class="btn btn-light btn-sm" @click="logout">
            Logout
          </button>
        </div>

      </div>
    </nav>

    <!-- Trek Details -->
    <div class="container py-4">

      <RouterLink to="/home" class="btn btn-outline-success mb-4">
        ← Back to Dashboard
      </RouterLink>

      <div v-if="loading" class="text-center py-5">
        Loading trek details...
      </div>

      <div v-else-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
        <button
          class="btn btn-sm btn-outline-danger ms-2"
          @click="loadTrekDetails"
        >
          Retry
        </button>
      </div>

      <div v-else-if="trek" class="row justify-content-center">

        <div class="col-lg-8">

          <div class="card shadow-sm border-0">
            <div class="card-body p-4">

              <span class="badge bg-success mb-3">
                {{ trek.status }}
              </span>

              <h2 class="text-success fw-bold mb-3">
                {{ trek.name }}
              </h2>

              <p class="text-muted">
                📍 {{ trek.location }}
              </p>

              <hr />

              <h5>About this Trek</h5>

              <p>
                {{ trek.description || 'No description available.' }}
              </p>

              <hr />

              <div class="row g-3">

                <div class="col-md-6">
                  <strong>Difficulty</strong>
                  <p>{{ trek.difficulty }}</p>
                </div>

                <div class="col-md-6">
                  <strong>Duration</strong>
                  <p>{{ trek.duration }} days</p>
                </div>

                <div class="col-md-6">
                  <strong>Total Slots</strong>
                  <p>{{ trek.total_slots }}</p>
                </div>

                <div class="col-md-6">
                  <strong>Available Slots</strong>
                  <p>{{ trek.available_slots }}</p>
                </div>

                <div class="col-md-6">
                  <strong>Start Date</strong>
                  <p>{{ trek.start_date }}</p>
                </div>

                <div class="col-md-6">
                  <strong>End Date</strong>
                  <p>{{ trek.end_date }}</p>
                </div>

              </div>

              <hr />

              <div
                v-if="bookingMessage"
                class="alert alert-info"
              >
                {{ bookingMessage }}
              </div>

              <button
                class="btn btn-success w-100"
                :disabled="
                  trek.status !== 'Open' ||
                  trek.available_slots <= 0 ||
                  bookingLoading
                "
                @click="bookTrek"
              >
                {{ bookingLoading ? 'Booking...' : 'Book This Trek' }}
              </button>

              <p
                v-if="trek.status !== 'Open'"
                class="text-danger text-center mt-2"
              >
                This trek is not open for booking.
              </p>

            </div>
          </div>

        </div>
      </div>

    </div>
  </div>
</template>
