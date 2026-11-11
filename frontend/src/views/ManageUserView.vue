
<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useRouter, RouterLink } from 'vue-router'

const router = useRouter()

const users = ref([])
const search = ref('')
const selectedStatus = ref('All')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const updatingId = ref(null)

function getUserDetails() {
  return JSON.parse(
    localStorage.getItem('userDetails') || 'null'
  )
}

function getHeaders() {
  const userDetails = getUserDetails()

  return {
    Authorization: userDetails?.auth_token || ''
  }
}

// Statistics
const totalUsers = computed(() => users.value.length)

const activeUsers = computed(() => {
  return users.value.filter(user => user.active).length
})

const inactiveUsers = computed(() => {
  return users.value.filter(user => !user.active).length
})

// Search and filter
const filteredUsers = computed(() => {
  return users.value.filter(user => {

    const text = search.value.toLowerCase()

    const matchesSearch =
      (user.name || '').toLowerCase().includes(text) ||
      (user.email || '').toLowerCase().includes(text) ||
      (user.phone || '').toLowerCase().includes(text)

    const matchesStatus =
      selectedStatus.value === 'All' ||
      (selectedStatus.value === 'Active' && user.active) ||
      (selectedStatus.value === 'Inactive' && !user.active)

    return matchesSearch && matchesStatus
  })
})

// Load only trekkers
async function loadUsers() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      'http://localhost:5000/api/admin/users',
      {
        params: {
          role: 'user'
        },
        headers: getHeaders()
      }
    )

    users.value = Array.isArray(response.data)
      ? response.data
      : response.data.users || []

  } catch (error) {
    console.error('Loading users failed:', error)

    errorMessage.value =
      error.response?.data?.message ||
      'Could not load users.'

  } finally {
    loading.value = false
  }
}

// Activate or deactivate trekker
async function changeStatus(user) {

  const action = user.active ? 'deactivate' : 'activate'

  const confirmed = window.confirm(
    `Are you sure you want to ${action} ${user.name}?`
  )

  if (!confirmed) return

  updatingId.value = user.id
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const response = await axios.put(
      `http://localhost:5000/api/admin/users/${user.id}`,
      {
        active: !user.active
      },
      {
        headers: getHeaders()
      }
    )

    successMessage.value =
      response.data.message || 'User status updated successfully.'

    await loadUsers()

  } catch (error) {
    console.error('Updating user failed:', error)

    errorMessage.value =
      error.response?.data?.message ||
      'Could not update user status.'

  } finally {
    updatingId.value = null
  }
}

function logout() {
  localStorage.removeItem('userDetails')
  router.push('/login')
}

onMounted(() => {
  const userDetails = getUserDetails()

  if (!userDetails?.auth_token) {
    router.replace('/login')
    return
  }

  if (!userDetails.roles?.includes('admin')) {
    router.replace('/home')
    return
  }

  loadUsers()
})
</script>

<template>
  <div class="min-vh-100 bg-light">

    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-success shadow-sm">
      <div class="container">

        <RouterLink class="navbar-brand fw-bold" to="/admin">
          🌿TrekMate
        </RouterLink>

        <button
          class="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#adminUsersNavbar"
          aria-controls="adminUsersNavbar"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="adminUsersNavbar">
          <ul class="navbar-nav ms-auto align-items-lg-center">

            <li class="nav-item">
              <RouterLink class="nav-link" to="/admin">
                Dashboard
              </RouterLink>
            </li>

            <li class="nav-item">
              <RouterLink class="nav-link" to="/admin/treks">
                Manage Treks
              </RouterLink>
            </li>

            <li class="nav-item">
              <RouterLink class="nav-link" to="/admin/staff">
                Manage Staff
              </RouterLink>
            </li>

            <li class="nav-item">
              <RouterLink class="nav-link active" to="/admin/users">
                Manage Users
              </RouterLink>
            </li>

            <li class="nav-item ms-lg-3">
              <button
                class="btn btn-light btn-sm"
                @click="logout"
              >
                Logout
              </button>
            </li>

          </ul>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <div class="container py-4">

      <!-- Heading -->
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h2 class="text-success mb-1">
            Manage Users
          </h2>
          <p class="text-muted mb-0">
            View and manage registered trekkers.
          </p>
        </div>

        <RouterLink
          to="/admin"
          class="btn btn-outline-success"
        >
          Back to Dashboard
        </RouterLink>
      </div>

      <!-- Statistics -->
      <div class="row g-3 mb-4">

        <div class="col-md-4">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">
                Total Trekkers
              </p>
              <h3 class="mb-0">
                {{ totalUsers }}
              </h3>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">
                Active Users
              </p>
              <h3 class="text-success mb-0">
                {{ activeUsers }}
              </h3>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-body">
              <p class="text-muted mb-1">
                Inactive Users
              </p>
              <h3 class="text-danger mb-0">
                {{ inactiveUsers }}
              </h3>
            </div>
          </div>
        </div>

      </div>

      <!-- Success Message -->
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

      <!-- Error Message -->
      <div
        v-if="errorMessage"
        class="alert alert-danger"
      >
        {{ errorMessage }}

        <button
          class="btn btn-sm btn-outline-danger ms-2"
          @click="loadUsers"
        >
          Retry
        </button>
      </div>

      <!-- Users Table -->
      <div class="card shadow-sm">

        <div class="card-header bg-white py-3">
          <h5 class="text-success mb-0">
            Registered Trekkers
          </h5>
        </div>

        <div class="card-body">

          <!-- Search and Filter -->
          <div class="row g-2 mb-4">

            <div class="col-md-7">
              <input
                v-model="search"
                type="text"
                class="form-control"
                placeholder="Search by name, email or phone"
              />
            </div>

            <div class="col-md-3">
              <select
                v-model="selectedStatus"
                class="form-select"
              >
                <option value="All">
                  All Users
                </option>
                <option value="Active">
                  Active
                </option>
                <option value="Inactive">
                  Inactive
                </option>
              </select>
            </div>

            <div class="col-md-2">
              <button
                class="btn btn-outline-success w-100"
                :disabled="loading"
                @click="loadUsers"
              >
                Refresh
              </button>
            </div>

          </div>

          <!-- Loading -->
          <div
            v-if="loading"
            class="text-center py-5"
          >
            <div
              class="spinner-border text-success"
              role="status"
            ></div>

            <p class="text-muted mt-2">
              Loading users...
            </p>
          </div>

          <!-- Empty State -->
          <div
            v-else-if="filteredUsers.length === 0"
            class="text-center py-5"
          >
            <h5 class="text-muted">
              No users found.
            </h5>
            <p class="text-muted">
              Try changing your search or status filter.
            </p>
          </div>

          <!-- Users Table -->
          <div v-else class="table-responsive">

            <table class="table table-hover align-middle">

              <thead class="table-light">
                <tr>
                  <th>User ID</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Total Bookings</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="user in filteredUsers"
                  :key="user.id"
                >
                  <td>
                    #{{ user.id }}
                  </td>

                  <td class="fw-semibold">
                    {{ user.name }}
                  </td>

                  <td>
                    {{ user.email }}
                  </td>

                  <td>
                    {{ user.phone || '-' }}
                  </td>

                  <td>
                    {{ user.total_bookings || 0 }}
                  </td>

                  <td>
                    <span
                      class="badge"
                      :class="
                        user.active
                          ? 'bg-success'
                          : 'bg-danger'
                      "
                    >
                      {{
                        user.active
                          ? 'Active'
                          : 'Inactive'
                      }}
                    </span>
                  </td>

                  <td>
                    <button
                      class="btn btn-sm"
                      :class="
                        user.active
                          ? 'btn-outline-danger'
                          : 'btn-outline-success'
                      "
                      :disabled="updatingId === user.id"
                      @click="changeStatus(user)"
                    >
                      {{
                        updatingId === user.id
                          ? 'Updating...'
                          : user.active
                            ? 'Deactivate'
                            : 'Activate'
                      }}
                    </button>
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
