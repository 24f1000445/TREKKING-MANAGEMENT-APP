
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
          data-bs-target="#bookingNavbar"
          aria-controls="bookingNavbar"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="bookingNavbar">
          <ul class="navbar-nav ms-auto align-items-lg-center">

            <li class="nav-item">
              <RouterLink class="nav-link" to="/home">
                Home
              </RouterLink>
            </li>

            <li class="nav-item">
              <RouterLink class="nav-link active" to="/my-bookings">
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

    <div class="container py-4">

      <!-- Heading and Export -->
      <div class="d-flex justify-content-between align-items-center flex-wrap gap-3 mb-4">
        <div>
          <h2 class="text-success">My Bookings & Trekking History</h2>
          <p class="text-muted mb-0">
            Manage your upcoming treks.
          </p>
        </div>

        <div class="d-flex gap-2">
          <button
            class="btn btn-success"
            :disabled="exporting"
            @click="startExport"
          >
            {{ exporting ? 'Generating CSV...' : 'Export CSV' }}
          </button>

          <button
            v-if="exportReady"
            class="btn btn-outline-success"
            @click="downloadExport"
          >
            Download CSV
          </button>
        </div>
      </div>

      <!-- Statistics -->
      <div class="row g-3 mb-4">

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Total Bookings</p>
              <h3 class="mb-0">{{ totalBookings }}</h3>
            </div>
          </div>
        </div>

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Active Bookings</p>
              <h3 class="text-success mb-0">{{ activeBookings }}</h3>
            </div>
          </div>
        </div>

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Completed Treks</p>
              <h3 class="text-primary mb-0">{{ completedBookings }}</h3>
            </div>
          </div>
        </div>

        <div class="col-md-3 col-6">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">Cancelled</p>
              <h3 class="text-danger mb-0">{{ cancelledBookings }}</h3>
            </div>
          </div>
        </div>

      </div>

      <!-- Messages -->
      <div
        v-if="successMessage"
        class="alert alert-success alert-dismissible"
      >
        {{ successMessage }}
        <button
          type="button"
          class="btn-close"
          @click="successMessage = ''"
        ></button>
      </div>

      <div v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}

        <button
          class="btn btn-sm btn-outline-danger ms-2"
          @click="loadBookings"
        >
          Retry
        </button>
      </div>

      <!-- Main Card -->
      <div class="card shadow-sm">

        <div class="card-header bg-white pt-3">
          <ul class="nav nav-tabs">

            <li class="nav-item">
              <button
                class="nav-link"
                :class="{ active: activeTab === 'bookings' }"
                @click="changeTab('bookings')"
              >
                My Bookings
                <span class="badge bg-success ms-1">
                  {{ activeBookings }}
                </span>
              </button>
            </li>

            <li class="nav-item">
              <button
                class="nav-link"
                :class="{ active: activeTab === 'history' }"
                @click="changeTab('history')"
              >
                Trekking History
                <span class="badge bg-secondary ms-1">
                  {{ completedBookings + cancelledBookings }}
                </span>
              </button>
            </li>

          </ul>
        </div>

        <div class="card-body">

          <!-- Search and Filter -->
          <div class="row g-2 mb-4">

            <div class="col-md-7">
              <input
                v-model="search"
                type="text"
                class="form-control"
                placeholder="Search by trek name or location"
              />
            </div>

            <div class="col-md-3">
              <select v-model="selectedStatus" class="form-select">
                <option value="All">All Status</option>

                <template v-if="activeTab === 'bookings'">
                  <option value="Booked">Booked</option>
                </template>

                <template v-else>
                  <option value="Completed">Completed</option>
                  <option value="Cancelled">Cancelled</option>
                </template>
              </select>
            </div>

            <div class="col-md-2">
              <button
                class="btn btn-outline-success w-100"
                :disabled="loading"
                @click="loadBookings"
              >
                Refresh
              </button>
            </div>

          </div>

          <!-- Loading -->
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-success" role="status"></div>
            <p class="mt-2 text-muted">Loading bookings...</p>
          </div>

          <!-- Empty State -->
          <div
            v-else-if="filteredBookings.length === 0"
            class="text-center py-5"
          >
            <h5 class="text-muted">
              {{
                activeTab === 'bookings'
                  ? 'No active bookings found.'
                  : 'No trekking history found.'
              }}
            </h5>

            <p class="text-muted">
              {{
                activeTab === 'bookings'
                  ? 'Explore available treks and make your first booking.'
                  : 'Completed and cancelled treks will appear here.'
              }}
            </p>

            <RouterLink
              v-if="activeTab === 'bookings'"
              to="/home"
              class="btn btn-success"
            >
              Explore Treks
            </RouterLink>
          </div>

          <!-- Booking Table -->
          <div v-else class="table-responsive">
            <table class="table table-hover align-middle">

              <thead class="table-light">
                <tr>
                  <th>Booking ID</th>
                  <th>Trek Name</th>
                  <th>Location</th>
                  <th>Start Date</th>
                  <th>End Date</th>
                  <th>Booking Date</th>
                  <th>Status</th>
                  <th v-if="activeTab === 'bookings'">Action</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="booking in filteredBookings"
                  :key="booking.booking_id"
                >
                  <td>{{ booking.booking_id }}</td>

                  <td>
                    <RouterLink
                      :to="'/treks/' + booking.trek_id"
                      class="text-success text-decoration-none fw-semibold"
                    >
                      {{ booking.trek_name }}
                    </RouterLink>
                  </td>

                  <td>{{ booking.location }}</td>
                  <td>{{ formatDate(booking.start_date) }}</td>
                  <td>{{ formatDate(booking.end_date) }}</td>
                  <td>{{ formatDate(booking.booking_date) }}</td>

                  <td>
                    <span
                      class="badge"
                      :class="statusClass(booking.status)"
                    >
                      {{ booking.status }}
                    </span>
                  </td>

                  <td v-if="activeTab === 'bookings'">
                    <button
                      class="btn btn-sm btn-outline-danger"
                      :disabled="cancellingId === booking.booking_id"
                      @click="cancelBooking(booking.booking_id)"
                    >
                      {{
                        cancellingId === booking.booking_id
                          ? 'Cancelling...'
                          : 'Cancel'
                      }}
                    </button>
                  </td>
                </tr>
              </tbody>

            </table>
          </div>

        </div>
      </div>

      <!-- Back Button -->
      <div class="mt-4">
        <RouterLink to="/home" class="btn btn-outline-success">
          Back to Dashboard
        </RouterLink>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import axios from 'axios'
import { useRouter, RouterLink } from 'vue-router'

const router = useRouter()

const bookings = ref([])
const activeTab = ref('bookings')
const search = ref('')
const selectedStatus = ref('All')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const cancellingId = ref(null)

// CSV Export
const exporting = ref(false)
const exportReady = ref(false)
const exportTaskId = ref('')
let exportTimer = null
let checkingExport = false

function getUserDetails() {
  return JSON.parse(localStorage.getItem('userDetails') || 'null')
}

function getHeaders() {
  const user = getUserDetails()
  return {
    Authorization: user?.auth_token || ''
  }
}

// Statistics
const totalBookings = computed(() => bookings.value.length)

const activeBookings = computed(() =>
  bookings.value.filter(
    booking => booking.status?.toLowerCase() === 'booked'
  ).length
)

const completedBookings = computed(() =>
  bookings.value.filter(
    booking => booking.status?.toLowerCase() === 'completed'
  ).length
)

const cancelledBookings = computed(() =>
  bookings.value.filter(
    booking => booking.status?.toLowerCase() === 'cancelled'
  ).length
)

// Filtered bookings
const filteredBookings = computed(() => {
  return bookings.value.filter(booking => {
    const status = (booking.status || '').toLowerCase()

    const matchesTab = activeTab.value === 'bookings'
      ? status === 'booked'
      : status === 'completed' || status === 'cancelled'

    const searchText = search.value.toLowerCase()

    const matchesSearch =
      (booking.trek_name || '').toLowerCase().includes(searchText) ||
      (booking.location || '').toLowerCase().includes(searchText)

    const matchesStatus =
      selectedStatus.value === 'All' ||
      status === selectedStatus.value.toLowerCase()

    return matchesTab && matchesSearch && matchesStatus
  })
})

function changeTab(tab) {
  activeTab.value = tab
  search.value = ''
  selectedStatus.value = 'All'
}

function statusClass(status) {
  const value = (status || '').toLowerCase()

  if (value === 'booked') return 'bg-success'
  if (value === 'completed') return 'bg-primary'
  if (value === 'cancelled') return 'bg-danger'

  return 'bg-secondary'
}

function formatDate(date) {
  if (!date) return '-'

  const parsedDate = new Date(date)

  if (isNaN(parsedDate.getTime())) {
    return date
  }

  return parsedDate.toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  })
}

// Load Bookings
async function loadBookings() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      'http://localhost:5000/api/bookings',
      { headers: getHeaders() }
    )

    bookings.value = Array.isArray(response.data)
      ? response.data
      : []

  } catch (error) {
    console.error('Loading bookings failed:', error)

    errorMessage.value =
      error.response?.data?.message ||
      'Could not load bookings.'

  } finally {
    loading.value = false
  }
}

// Cancel Booking
async function cancelBooking(bookingId) {
  const confirmed = window.confirm(
    'Are you sure you want to cancel this booking?'
  )

  if (!confirmed) return

  cancellingId.value = bookingId
  errorMessage.value = ''
  successMessage.value = ''

  try {
    await axios.put(
      `http://localhost:5000/api/bookings/${bookingId}`,
      {},
      { headers: getHeaders() }
    )

    successMessage.value = 'Booking cancelled successfully.'
    await loadBookings()

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message ||
      'Could not cancel booking.'

  } finally {
    cancellingId.value = null
  }
}

// Start CSV Export
async function startExport() {
  exporting.value = true
  exportReady.value = false
  exportTaskId.value = ''
  errorMessage.value = ''
  successMessage.value = ''

  if (exportTimer) {
    clearInterval(exportTimer)
    exportTimer = null
  }

  try {
    const response = await axios.post(
      'http://localhost:5000/api/bookings/export',
      {},
      { headers: getHeaders() }
    )

    exportTaskId.value = response.data.task_id
    successMessage.value = 'CSV export started.'

    await checkExport()

    if (exporting.value) {
      exportTimer = setInterval(checkExport, 2000)
    }

  } catch (error) {
    exporting.value = false
    errorMessage.value =
      error.response?.data?.message ||
      'Could not start CSV export.'
  }
}

// Check Celery Task Status
async function checkExport() {
  if (!exportTaskId.value || checkingExport) return

  checkingExport = true

  try {
    const response = await axios.get(
      `http://localhost:5000/api/bookings/export/status/${exportTaskId.value}`,
      { headers: getHeaders() }
    )

    if (response.data.status === 'SUCCESS') {
      if (exportTimer) clearInterval(exportTimer)
      exportTimer = null

      exporting.value = false
      exportReady.value = true
      successMessage.value = 'CSV is ready to download.'
    }

    if (response.data.status === 'FAILURE') {
      throw new Error('Export failed')
    }

  } catch (error) {
    if (exportTimer) clearInterval(exportTimer)
    exportTimer = null

    exporting.value = false
    errorMessage.value = 'CSV export failed. Please try again.'

  } finally {
    checkingExport = false
  }
}

// Download CSV
async function downloadExport() {
  errorMessage.value = ''

  try {
    const response = await axios.get(
      `http://localhost:5000/api/bookings/export/download/${exportTaskId.value}`,
      {
        headers: getHeaders(),
        responseType: 'blob'
      }
    )

    const url = URL.createObjectURL(response.data)
    const link = document.createElement('a')

    link.href = url
    link.download = 'my_booking_history.csv'

    document.body.appendChild(link)
    link.click()
    link.remove()

    URL.revokeObjectURL(url)

  } catch (error) {
    errorMessage.value = 'Could not download CSV.'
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

  if (user.roles?.includes('admin')) {
    router.replace('/admin')
    return
  }

  if (user.roles?.includes('staff')) {
    router.replace('/staff')
    return
  }

  loadBookings()
})

onUnmounted(() => {
  if (exportTimer) clearInterval(exportTimer)
})
</script>


