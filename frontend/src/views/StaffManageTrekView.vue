
<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-dark bg-success shadow-sm">
      <div class="container">
        <span class="navbar-brand fw-bold">🌿 TrekMate</span>

        <button
          class="btn btn-light btn-sm"
          @click="router.push('/staff')"
        >
          Back to Dashboard
        </button>
      </div>
    </nav>

    <div class="container py-4">

      <div v-if="loading" class="text-center py-5">
        Loading trek details...
      </div>

      <template v-else-if="trek">

        <!-- Trek Heading -->
        <h2 class="fw-bold text-success mb-1">
          Manage Trek - {{ trek.name }}
        </h2>

        <p class="text-muted mb-4">
          {{ trek.location }} |
          {{ trek.difficulty }} |
          {{ trek.duration }} days
        </p>

        <div v-if="successMessage" class="alert alert-success">
          {{ successMessage }}
        </div>

        <div v-if="errorMessage" class="alert alert-danger">
          {{ errorMessage }}
        </div>

        <!-- Statistics -->
        <div class="row g-3 mb-4">

          <div class="col-md-4">
            <div class="card shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted">Total Slots</p>
                <h3>{{ trek.total_slots }}</h3>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted">Available Slots</p>
                <h3 class="text-success">
                  {{ trek.available_slots }}
                </h3>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted">Registered Participants</p>
                <h3 class="text-primary">{{ bookedCount }}</h3>
              </div>
            </div>
          </div>

        </div>

        <!-- Update Trek Slots -->
        <div class="card shadow-sm border-0 mb-4">
          <div class="card-body">

            <h5 class="fw-bold mb-3">Update Trek Slots</h5>

            <div class="row g-3 align-items-end">

              <div class="col-md-8">
                <label class="form-label">Total Slots</label>

                <input
                  v-model.number="totalSlots"
                  type="number"
                  min="1"
                  class="form-control"
                />
              </div>

              <div class="col-md-4">
                <button
                  class="btn btn-success w-100"
                  :disabled="savingSlots"
                  @click="updateSlots"
                >
                  {{ savingSlots ? 'Updating...' : 'Update Slots' }}
                </button>
              </div>

            </div>
          </div>
        </div>

        <!-- Update Trek Status -->
        <div class="card shadow-sm border-0 mb-4">
          <div class="card-body">

            <h5 class="fw-bold mb-3">Update Trek Status</h5>

            <p>
              Current Status:
              <span class="badge bg-success">
                {{ trek.status }}
              </span>
            </p>

            <div class="row g-3 align-items-end">

              <div class="col-md-8">
                <label class="form-label">New Status</label>

                <select
                  v-model="newStatus"
                  class="form-select"
                >
                  <option :value="trek.status">
                    {{ trek.status }}
                  </option>

                  <option
                    v-if="trek.status.toLowerCase() === 'open'"
                    value="Started"
                  >
                    Started
                  </option>

                  <option
                    v-if="trek.status.toLowerCase() === 'started'"
                    value="Completed"
                  >
                    Completed
                  </option>
                </select>
              </div>

              <div class="col-md-4">
                <button
                  class="btn btn-success w-100"
                  :disabled="
                    savingStatus ||
                    newStatus.toLowerCase() === trek.status.toLowerCase() ||
                    trek.status.toLowerCase() === 'completed'
                  "
                  @click="updateStatus"
                >
                  {{ savingStatus ? 'Updating...' : 'Update Status' }}
                </button>
              </div>

            </div>
          </div>
        </div>

        <!-- Registered Participants -->
        <div class="card shadow-sm border-0">
          <div class="card-body">

            <h5 class="fw-bold mb-3">
              Registered Participants
            </h5>

            <input
              v-model="search"
              type="text"
              class="form-control mb-3"
              placeholder="Search participant by name or email..."
            />

            <div
              v-if="filteredParticipants.length === 0"
              class="text-center text-muted py-4"
            >
              No participants found.
            </div>

            <div v-else class="table-responsive">
              <table class="table table-hover align-middle">

                <thead class="table-light">
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th>Booking Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  <tr
                    v-for="participant in filteredParticipants"
                    :key="participant.booking_id"
                  >
                    <td>{{ participant.name }}</td>
                    <td>{{ participant.email }}</td>
                    <td>{{ participant.phone || '-' }}</td>

                    <td>
                      <span
                        class="badge"
                        :class="
                          participant.booking_status.toLowerCase() === 'booked'
                            ? 'bg-success'
                            : 'bg-secondary'
                        "
                      >
                        {{ participant.booking_status }}
                      </span>
                    </td>

                    <td>
                      <button
                        v-if="
                          participant.booking_status.toLowerCase() === 'booked' &&
                          trek.status.toLowerCase() === 'open'
                        "
                        class="btn btn-outline-danger btn-sm"
                        :disabled="updatingBooking === participant.booking_id"
                        @click="cancelParticipant(participant.booking_id)"
                      >
                        {{ updatingBooking === participant.booking_id
                          ? 'Cancelling...'
                          : 'Cancel Booking' }}
                      </button>

                      <span v-else class="text-muted">-</span>
                    </td>
                  </tr>
                </tbody>

              </table>
            </div>

          </div>
        </div>

      </template>

      <div v-else-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const route = useRoute()

const trekId = route.params.id
const API = `http://localhost:5000/api/staff/treks/${trekId}`

const trek = ref(null)
const loading = ref(false)
const savingSlots = ref(false)
const savingStatus = ref(false)
const updatingBooking = ref(null)

const totalSlots = ref(0)
const newStatus = ref('')
const search = ref('')

const successMessage = ref('')
const errorMessage = ref('')

// Authentication
function getHeaders() {
  const user = JSON.parse(
    localStorage.getItem('userDetails') || 'null'
  )
  return { Authorization: user?.auth_token || '' }
}

// Search participants
const filteredParticipants = computed(() => {
  if (!trek.value) return []

  const text = search.value.toLowerCase()

  return trek.value.participants.filter(p =>
    (p.name || '').toLowerCase().includes(text) ||
    (p.email || '').toLowerCase().includes(text)
  )
})

// Count active bookings
const bookedCount = computed(() => {
  if (!trek.value) return 0

  return trek.value.participants.filter(
    p => (p.booking_status || '').toLowerCase() === 'booked'
  ).length
})

// Load trek
async function loadTrek() {
  loading.value = true

  try {
    const res = await axios.get(API, {
      headers: getHeaders()
    })

    trek.value = res.data
    totalSlots.value = res.data.total_slots
    newStatus.value = res.data.status

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not load trek details.'
  } finally {
    loading.value = false
  }
}

// Update slots
async function updateSlots() {
  errorMessage.value = ''
  successMessage.value = ''
  savingSlots.value = true

  try {
    const res = await axios.put(
      API,
      { total_slots: totalSlots.value },
      { headers: getHeaders() }
    )

    await loadTrek()
    successMessage.value = res.data.message

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not update slots.'
  } finally {
    savingSlots.value = false
  }
}

// Update trek status
async function updateStatus() {
  errorMessage.value = ''
  successMessage.value = ''
  savingStatus.value = true

  try {
    const res = await axios.put(
      API,
      { status: newStatus.value },
      { headers: getHeaders() }
    )

    await loadTrek()
    successMessage.value = res.data.message

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not update status.'
  } finally {
    savingStatus.value = false
  }
}

// Cancel participant booking
async function cancelParticipant(bookingId) {
  if (!confirm('Cancel this participant booking?')) return

  errorMessage.value = ''
  successMessage.value = ''
  updatingBooking.value = bookingId

  try {
    const res = await axios.put(
      `${API}/participants/${bookingId}`,
      { status: 'cancelled' },
      { headers: getHeaders() }
    )

    await loadTrek()
    successMessage.value = res.data.message

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not cancel booking.'
  } finally {
    updatingBooking.value = null
  }
}

// Check staff login
onMounted(() => {
  const user = JSON.parse(
    localStorage.getItem('userDetails') || 'null'
  )

  if (!user?.auth_token) {
    router.replace('/login')
    return
  }

  if (!user.roles?.includes('staff')) {
    router.replace('/home')
    return
  }

  loadTrek()
})
</script>

