
<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-dark bg-success shadow-sm">
      <div class="container">
        <span class="navbar-brand fw-bold">🌿 TrekMate</span>

        <div class="d-flex gap-2">
          <button class="btn btn-light btn-sm" @click="router.push('/admin')">
            Dashboard
          </button>
          <button class="btn btn-light btn-sm" @click="logout">
            Logout
          </button>
        </div>
      </div>
    </nav>

    <div class="container py-4">

      <!-- Heading -->
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h2 class="fw-bold mb-1">Manage Staff</h2>
          <p class="text-muted mb-0">
            Add, manage and assign treks to staff members.
          </p>
        </div>

        <button
          v-if="!formVisible && !assignVisible"
          class="btn btn-success"
          @click="showAddForm"
        >
          + Add Staff
        </button>
      </div>

      <!-- Messages -->
      <div v-if="successMessage" class="alert alert-success">
        {{ successMessage }}
      </div>

      <div v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </div>

      <!-- Add / Edit Staff -->
      <div v-if="formVisible" class="card shadow-sm border-0 mb-4">
        <div class="card-body p-4">

          <h5 class="fw-bold mb-3">
            {{ editingId ? 'Edit Staff' : 'Add New Staff' }}
          </h5>

          <form @submit.prevent="saveStaff">
            <div class="row g-3">

              <div class="col-md-6">
                <label class="form-label">Full Name</label>
                <input
                  v-model="form.name"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Email Address</label>
                <input
                  v-model="form.email"
                  type="email"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Phone Number</label>
                <input
                  v-model="form.phone"
                  type="tel"
                  class="form-control"
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">
                  Password
                  <small v-if="editingId" class="text-muted">
                    (Leave blank to keep current)
                  </small>
                </label>
                <input
                  v-model="form.password"
                  type="password"
                  class="form-control"
                  :required="!editingId"
                  minlength="6"
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Experience (Years)</label>
                <input
                  v-model.number="form.experience"
                  type="number"
                  min="0"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Specialization</label>
                <input
                  v-model="form.specialization"
                  class="form-control"
                  placeholder="e.g. Mountain Trekking"
                />
              </div>
            </div>

            <div class="d-flex gap-2 mt-4">
              <button class="btn btn-success" :disabled="saving">
                {{ saving ? 'Saving...' : editingId ? 'Update Staff' : 'Create Staff' }}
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

      <!-- Assign Treks -->
      <div v-if="assignVisible" class="card shadow-sm border-0 mb-4">
        <div class="card-body p-4">

          <h5 class="fw-bold text-success">Assign Treks to Staff</h5>
          <p class="text-muted">
            Select treks for this staff member. Maximum 2 staff per trek.
          </p>

          <div class="mb-3">
            <label class="form-label">Selected Staff</label>
            <input
              :value="selectedStaff?.name"
              class="form-control"
              disabled
            />
          </div>

          <div v-if="loadingTreks" class="text-center py-4">
            Loading treks...
          </div>

          <div v-else-if="treks.length === 0" class="alert alert-info">
            No treks available.
          </div>

          <div v-else>
            <h6 class="mb-3">Available Treks</h6>

            <div
              v-for="trek in treks"
              :key="trek.id"
              class="border rounded p-3 mb-2"
            >
              <div class="form-check">
                <input
                  v-model="selectedTrekIds"
                  type="checkbox"
                  class="form-check-input"
                  :id="'trek-' + trek.id"
                  :value="trek.id"
                  :disabled="isFull(trek)"
                />

                <label
                  class="form-check-label"
                  :for="'trek-' + trek.id"
                >
                  <span class="fw-semibold">{{ trek.name }}</span>
                  <span class="text-muted ms-2">
                    ({{ trek.location }})
                  </span>

                  <span
                    v-if="isAssigned(trek, selectedStaff.id)"
                    class="badge bg-success ms-2"
                  >
                    Currently Assigned
                  </span>

                  <span
                    v-else-if="isFull(trek)"
                    class="badge bg-danger ms-2"
                  >
                    Full (2/2)
                  </span>

                  <span v-else class="badge bg-secondary ms-2">
                    {{ getStaffIds(trek).length }}/2 Staff
                  </span>
                </label>
              </div>

              <small class="text-muted">
                Difficulty: {{ trek.difficulty }}
                | Status: {{ trek.status }}
              </small>
            </div>

            <p class="text-muted mt-3">
              Selected Treks: {{ selectedTrekIds.length }}
            </p>

            <div class="d-flex gap-2">
              <button
                class="btn btn-success"
                :disabled="savingAssignments"
                @click="saveAssignments"
              >
                {{ savingAssignments ? 'Saving...' : 'Save Assignments' }}
              </button>

              <button
                class="btn btn-outline-secondary"
                :disabled="savingAssignments"
                @click="cancelAssign"
              >
                Cancel
              </button>
            </div>
          </div>

          <button
            v-if="treks.length === 0"
            class="btn btn-outline-secondary mt-3"
            @click="cancelAssign"
          >
            Back to Staff
          </button>
        </div>
      </div>

      <!-- Staff Table -->
      <div
        v-if="!formVisible && !assignVisible"
        class="card shadow-sm border-0"
      >
        <div class="card-body">

          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="fw-bold mb-0">All Staff</h5>
            <button
              class="btn btn-outline-success btn-sm"
              :disabled="loading"
              @click="refreshData"
            >
              Refresh
            </button>
          </div>

          <input
            v-model="searchQuery"
            class="form-control mb-3"
            placeholder="Search staff by name or email..."
          />

          <div v-if="loading" class="text-center py-4">
            Loading staff...
          </div>

          <div v-else-if="filteredStaff.length === 0" class="text-center py-4 text-muted">
            No staff found.
          </div>

          <div v-else class="table-responsive">
            <table class="table table-hover align-middle">
              <thead class="table-light">
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Experience</th>
                  <th>Specialization</th>
                  <th>Assigned Treks</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="staff in filteredStaff" :key="staff.id">
                  <td class="fw-semibold">{{ staff.name }}</td>
                  <td>{{ staff.email }}</td>
                  <td>{{ staff.phone || '-' }}</td>
                  <td>{{ staff.experience ?? 0 }} years</td>
                  <td>{{ staff.specialization || '-' }}</td>

                  <td>
                    <span class="badge bg-primary">
                      {{ assignedCount(staff.id) }}
                    </span>
                  </td>

                  <td>
                    <span
                      class="badge"
                      :class="staff.active ? 'bg-success' : 'bg-danger'"
                    >
                      {{ staff.active ? 'Active' : 'Inactive' }}
                    </span>
                  </td>

                  <td>
                    <div class="d-flex gap-2 flex-wrap">
                      <button
                        class="btn btn-outline-primary btn-sm"
                        @click="editStaff(staff)"
                      >
                        Edit
                      </button>

                      <button
                        class="btn btn-outline-success btn-sm"
                        :disabled="!staff.active"
                        @click="showAssignForm(staff)"
                      >
                        Assign Treks
                      </button>

                      <button
                        class="btn btn-sm"
                        :class="staff.active ? 'btn-outline-warning' : 'btn-outline-success'"
                        @click="toggleStatus(staff)"
                      >
                        {{ staff.active ? 'Deactivate' : 'Activate' }}
                      </button>

                      <button
                        class="btn btn-outline-danger btn-sm"
                        @click="deleteStaff(staff.id)"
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
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const API = 'http://localhost:5000/api'

const staffList = ref([])
const treks = ref([])

const loading = ref(false)
const loadingTreks = ref(false)
const saving = ref(false)
const savingAssignments = ref(false)

const formVisible = ref(false)
const assignVisible = ref(false)

const editingId = ref(null)
const selectedStaff = ref(null)
const selectedTrekIds = ref([])

const searchQuery = ref('')
const errorMessage = ref('')
const successMessage = ref('')

const emptyForm = () => ({
  name: '',
  email: '',
  phone: '',
  password: '',
  experience: 0,
  specialization: ''
})

const form = ref(emptyForm())

function getHeaders() {
  const user = JSON.parse(localStorage.getItem('userDetails') || 'null')
  return { Authorization: user?.auth_token || '' }
}

// Assignment helpers
function getStaffIds(trek) {
  return Array.isArray(trek.staff_ids)
    ? trek.staff_ids.map(Number)
    : trek.staff_id != null
      ? [Number(trek.staff_id)]
      : []
}

function isAssigned(trek, staffId) {
  return getStaffIds(trek).includes(Number(staffId))
}

function isFull(trek) {
  return getStaffIds(trek).length >= 2 &&
    !isAssigned(trek, selectedStaff.value?.id)
}

function assignedCount(staffId) {
  return treks.value.filter(trek => isAssigned(trek, staffId)).length
}

// Search
const filteredStaff = computed(() => {
  const text = searchQuery.value.toLowerCase()
  return staffList.value.filter(staff =>
    staff.name.toLowerCase().includes(text) ||
    staff.email.toLowerCase().includes(text)
  )
})

// Load data
async function loadStaff() {
  loading.value = true
  try {
    const res = await axios.get(`${API}/staff`, {
      headers: getHeaders()
    })
    staffList.value = res.data
  } finally {
    loading.value = false
  }
}

async function loadTreks() {
  loadingTreks.value = true
  try {
    const res = await axios.get(`${API}/treks`, {
      headers: getHeaders()
    })
    treks.value = res.data
  } finally {
    loadingTreks.value = false
  }
}

async function refreshData() {
  try {
    await Promise.all([loadStaff(), loadTreks()])
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Could not load data.'
  }
}

// Add / Edit staff
function showAddForm() {
  editingId.value = null
  form.value = emptyForm()
  formVisible.value = true
  assignVisible.value = false
  errorMessage.value = ''
  successMessage.value = ''
}

function editStaff(staff) {
  editingId.value = staff.id
  form.value = {
    name: staff.name,
    email: staff.email,
    phone: staff.phone || '',
    password: '',
    experience: staff.experience ?? 0,
    specialization: staff.specialization || ''
  }
  formVisible.value = true
  assignVisible.value = false
  errorMessage.value = ''
  successMessage.value = ''
}

function cancelForm() {
  formVisible.value = false
  editingId.value = null
  form.value = emptyForm()
}

async function saveStaff() {
  saving.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const data = { ...form.value }
    if (editingId.value && !data.password) delete data.password

    const res = editingId.value
      ? await axios.put(`${API}/staff/${editingId.value}`, data, {
          headers: getHeaders()
        })
      : await axios.post(`${API}/staff`, data, {
          headers: getHeaders()
        })

    cancelForm()
    await loadStaff()
    successMessage.value = res.data.message || 'Staff saved successfully.'
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Could not save staff.'
  } finally {
    saving.value = false
  }
}

// Open assignment form
async function showAssignForm(staff) {
  selectedStaff.value = staff
  selectedTrekIds.value = []
  formVisible.value = false
  assignVisible.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    await loadTreks()
    selectedTrekIds.value = treks.value
      .filter(trek => isAssigned(trek, staff.id))
      .map(trek => trek.id)
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Could not load treks.'
  }
}

function cancelAssign() {
  assignVisible.value = false
  selectedStaff.value = null
  selectedTrekIds.value = []
}

// Save / Remove assignments
async function saveAssignments() {
  if (!selectedStaff.value) return

  savingAssignments.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const staffId = Number(selectedStaff.value.id)

    for (const trek of treks.value) {
      const assigned = isAssigned(trek, staffId)
      const selected = selectedTrekIds.value.map(Number).includes(Number(trek.id))
      const url = `${API}/treks/${trek.id}/assign-staff`

      if (selected && !assigned) {
        await axios.put(url, { staff_id: staffId }, {
          headers: getHeaders()
        })
      }

      if (!selected && assigned) {
        await axios.delete(url, {
          headers: getHeaders(),
          data: { staff_id: staffId }
        })
      }
    }

    await loadTreks()
    cancelAssign()
    successMessage.value = 'Assignments updated successfully.'

  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Assignment failed.'
    await loadTreks().catch(() => {})
  } finally {
    savingAssignments.value = false
  }
}

// Activate / Deactivate
async function toggleStatus(staff) {
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const res = await axios.put(
      `${API}/staff/${staff.id}`,
      { active: !staff.active },
      { headers: getHeaders() }
    )
    await loadStaff()
    successMessage.value = res.data.message || 'Status updated.'
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Status update failed.'
  }
}

// Delete staff
async function deleteStaff(staffId) {
  if (!window.confirm('Are you sure you want to delete this staff member?')) return

  errorMessage.value = ''
  successMessage.value = ''

  try {
    const res = await axios.delete(`${API}/staff/${staffId}`, {
      headers: getHeaders()
    })
    await refreshData()
    successMessage.value = res.data.message || 'Staff deleted successfully.'
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Could not delete staff.'
  }
}

// Logout
function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(() => {
  const user = JSON.parse(localStorage.getItem('userDetails') || 'null')

  if (!user?.auth_token) {
    router.replace('/login')
    return
  }

  if (!user.roles?.includes('admin')) {
    router.replace('/home')
    return
  }

  refreshData()
})
</script>
