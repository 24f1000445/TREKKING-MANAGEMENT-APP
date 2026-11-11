
<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-dark bg-success shadow-sm">
      <div class="container">
        <span class="navbar-brand fw-bold">🌿 TrekMate</span>

        <div class="d-flex gap-2">
          <button
            class="btn btn-light btn-sm"
            @click="router.push('/admin')"
          >
            Dashboard
          </button>

          <button class="btn btn-light btn-sm" @click="logout">
            Logout
          </button>
        </div>
      </div>
    </nav>

    <div class="container py-4">

      <!-- Page Heading -->
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h2 class="fw-bold mb-1">Manage Treks</h2>
          <p class="text-muted mb-0">
            Create and manage trekking activities.
          </p>
        </div>

        <button
          v-if="!formVisible"
          class="btn btn-success"
          @click="showAddForm"
        >
          + Add Trek
        </button>
      </div>

      <!-- Messages -->
      <div v-if="successMessage" class="alert alert-success">
        {{ successMessage }}
      </div>

      <div v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </div>

      <!-- Add / Edit Trek Form -->
      <div
        v-if="formVisible"
        class="card shadow-sm border-0 mb-4"
      >
        <div class="card-body p-4">

          <h5 class="fw-bold mb-3">
            {{ editingId ? 'Edit Trek' : 'Add New Trek' }}
          </h5>

          <form @submit.prevent="saveTrek">
            <div class="row g-3">

              <div class="col-md-6">
                <label class="form-label">Trek Name</label>
                <input
                  v-model="form.name"
                  type="text"
                  class="form-control"
                  placeholder="Enter trek name"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Location</label>
                <input
                  v-model="form.location"
                  type="text"
                  class="form-control"
                  placeholder="Enter location"
                  required
                />
              </div>

              <div class="col-12">
                <label class="form-label">Description</label>
                <textarea
                  v-model="form.description"
                  class="form-control"
                  rows="2"
                  placeholder="Enter trek description"
                ></textarea>
              </div>

              <div class="col-md-4">
                <label class="form-label">Difficulty</label>
                <select
                  v-model="form.difficulty"
                  class="form-select"
                  required
                >
                  <option value="" disabled>
                    Select difficulty
                  </option>
                  <option value="Easy">Easy</option>
                  <option value="Moderate">Moderate</option>
                  <option value="Hard">Hard</option>
                </select>
              </div>

              <div class="col-md-4">
                <label class="form-label">Duration (days)</label>
                <input
                  v-model.number="form.duration"
                  type="number"
                  min="1"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-4">
                <label class="form-label">Total Slots</label>
                <input
                  v-model.number="form.total_slots"
                  type="number"
                  min="1"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Start Date</label>
                <input
                  v-model="form.start_date"
                  type="date"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">End Date</label>
                <input
                  v-model="form.end_date"
                  type="date"
                  class="form-control"
                  required
                />
              </div>

            </div>

            <div class="mt-4 d-flex gap-2">
              <button
                type="submit"
                class="btn btn-success"
                :disabled="saving"
              >
                {{ saving ? 'Saving...' : (editingId ? 'Update Trek' : 'Create Trek') }}
              </button>

              <button
                type="button"
                class="btn btn-outline-secondary"
                @click="cancelForm"
              >
                Cancel
              </button>
            </div>
          </form>

        </div>
      </div>

      <!-- All Treks Table -->
      <!-- Hidden when Add/Edit form is open -->
      <div
        v-if="!formVisible"
        class="card shadow-sm border-0"
      >
        <div class="card-body">

          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="fw-bold mb-0">All Treks</h5>

            <button
              class="btn btn-outline-success btn-sm"
              @click="loadTreks"
              :disabled="loading"
            >
              Refresh
            </button>
          </div>

          <div v-if="loading" class="text-center py-4">
            Loading treks...
          </div>

          <div
            v-else-if="treks.length === 0"
            class="text-center text-muted py-4"
          >
            No treks available. Click Add Trek to create your first trek.
          </div>

          <div v-else class="table-responsive">
            <table class="table table-hover align-middle">

              <thead class="table-light">
                <tr>
                  <th>Trek Name</th>
                  <th>Location</th>
                  <th>Difficulty</th>
                  <th>Duration</th>
                  <th>Slots</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="trek in treks" :key="trek.id">

                  <td class="fw-semibold">
                    {{ trek.name }}
                  </td>

                  <td>{{ trek.location }}</td>

                  <td>{{ trek.difficulty }}</td>

                  <td>{{ trek.duration }} days</td>

                  <td>
                    {{ trek.available_slots }} / {{ trek.total_slots }}
                  </td>

                  <td>
                    <span
                      class="badge"
                      :class="trek.status === 'Open' ? 'bg-success' : 'bg-secondary'"
                    >
                      {{ trek.status }}
                    </span>
                  </td>

                  <td>
                    <div class="d-flex gap-2">

                      <button
                        class="btn btn-outline-primary btn-sm"
                        @click="editTrek(trek)"
                      >
                        Edit
                      </button>

                      <button
                        class="btn btn-sm"
                        :class="trek.status === 'Open' ? 'btn-outline-warning' : 'btn-outline-success'"
                        @click="toggleStatus(trek)"
                      >
                        {{ trek.status === 'Open' ? 'Close' : 'Open' }}
                      </button>

                      <button
                        class="btn btn-outline-danger btn-sm"
                        @click="deleteTrek(trek.id)"
                      >
                        Delete
                      </button>

                    </div>
                  </td>

                </tr>
              </tbody>

            </table>
          </div>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const treks = ref([])
const loading = ref(false)
const saving = ref(false)
const formVisible = ref(false)
const editingId = ref(null)

const errorMessage = ref('')
const successMessage = ref('')

const userDetails = JSON.parse(
  localStorage.getItem('userDetails') || 'null'
)

const form = ref({
  name: '',
  location: '',
  description: '',
  difficulty: '',
  duration: 1,
  total_slots: 1,
  start_date: '',
  end_date: ''
})

function getHeaders() {
  return {
    Authorization: userDetails.auth_token
  }
}

// Fetch all treks
async function loadTreks() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      'http://localhost:5000/api/treks',
      { headers: getHeaders() }
    )

    treks.value = response.data

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not load treks.'

  } finally {
    loading.value = false
  }
}

// Reset form
function resetForm() {
  form.value = {
    name: '',
    location: '',
    description: '',
    difficulty: '',
    duration: 1,
    total_slots: 1,
    start_date: '',
    end_date: ''
  }
}

// Open add form
function showAddForm() {
  editingId.value = null
  resetForm()
  formVisible.value = true
  errorMessage.value = ''
  successMessage.value = ''
}

// Edit existing trek
function editTrek(trek) {
  editingId.value = trek.id

  form.value = {
    name: trek.name || '',
    location: trek.location || '',
    description: trek.description || '',
    difficulty: trek.difficulty || '',
    duration: trek.duration,
    total_slots: trek.total_slots,
    start_date: trek.start_date,
    end_date: trek.end_date
  }

  formVisible.value = true
  errorMessage.value = ''
  successMessage.value = ''
}

// Close form
function cancelForm() {
  formVisible.value = false
  editingId.value = null
  resetForm()
}

// Create or update trek
async function saveTrek() {
  errorMessage.value = ''
  successMessage.value = ''

  if (form.value.end_date < form.value.start_date) {
    errorMessage.value = 'End date cannot be before start date.'
    return
  }

  saving.value = true

  try {
    if (editingId.value) {
      const response = await axios.put(
        `http://localhost:5000/api/treks/${editingId.value}`,
        form.value,
        { headers: getHeaders() }
      )

      successMessage.value =
        response.data.message || 'Trek updated successfully.'

    } else {
      const response = await axios.post(
        'http://localhost:5000/api/treks',
        form.value,
        { headers: getHeaders() }
      )

      successMessage.value =
        response.data.message || 'Trek created successfully.'
    }

    cancelForm()
    await loadTreks()

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not save trek.'

  } finally {
    saving.value = false
  }
}

// Open or close trek
async function toggleStatus(trek) {
  const newStatus = trek.status === 'Open' ? 'Closed' : 'Open'

  try {
    const response = await axios.put(
      `http://localhost:5000/api/treks/${trek.id}`,
      { status: newStatus },
      { headers: getHeaders() }
    )

    successMessage.value =
      response.data.message ||
      `Trek ${newStatus.toLowerCase()} successfully.`

    errorMessage.value = ''
    await loadTreks()

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message ||
      'Could not update trek status.'
  }
}

// Delete trek
async function deleteTrek(trekId) {
  if (!window.confirm('Are you sure you want to delete this trek?')) {
    return
  }

  try {
    const response = await axios.delete(
      `http://localhost:5000/api/treks/${trekId}`,
      { headers: getHeaders() }
    )

    successMessage.value =
      response.data.message || 'Trek deleted successfully.'

    errorMessage.value = ''
    await loadTreks()

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message || 'Could not delete trek.'
  }
}

// Logout
function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(() => {
  if (!userDetails?.auth_token) {
    router.push('/login')
    return
  }

  if (!userDetails.roles?.includes('admin')) {
    router.push('/home')
    return
  }

  loadTreks()
})
</script>

