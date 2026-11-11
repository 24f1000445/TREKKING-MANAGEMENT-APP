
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

          <RouterLink class="nav-link text-white" to="/my-bookings">
            My Bookings
          </RouterLink>

          <RouterLink class="nav-link text-white fw-bold" to="/profile">
            My Profile
          </RouterLink>

          <button class="btn btn-light btn-sm" @click="logout">
            Logout
          </button>
        </div>
      </div>
    </nav>

    <div class="container py-4">

      <!-- Heading -->
      <div class="mb-4">
        <h2 class="fw-bold text-success">My Profile</h2>
        <p class="text-muted">
          View and manage your personal information.
        </p>
      </div>

      <!-- Messages -->
      <div v-if="successMessage" class="alert alert-success">
        {{ successMessage }}
      </div>

      <div v-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-5">
        Loading profile...
      </div>

      <div v-else-if="profile" class="row justify-content-center">
        <div class="col-lg-8">

          <!-- Profile Details -->
          <div v-if="!editMode" class="card shadow-sm border-0">
            <div class="card-body p-4">

              <div class="d-flex justify-content-between align-items-center mb-4">
                <div>
                  <h4 class="fw-bold mb-1">
                    {{ profile.name }}
                  </h4>

                  <span
                    class="badge"
                    :class="profile.active ? 'bg-success' : 'bg-danger'"
                  >
                    {{ profile.active ? 'Active Account' : 'Inactive Account' }}
                  </span>
                </div>

                <button
                  class="btn btn-success"
                  @click="editProfile"
                >
                  Edit Profile
                </button>
              </div>

              <hr />

              <div class="row g-4">

                <div class="col-md-6">
                  <label class="text-muted">Full Name</label>
                  <p class="fw-semibold mb-0">
                    {{ profile.name }}
                  </p>
                </div>

                <div class="col-md-6">
                  <label class="text-muted">Email Address</label>
                  <p class="fw-semibold mb-0">
                    {{ profile.email }}
                  </p>
                </div>

                <div class="col-md-6">
                  <label class="text-muted">Phone Number</label>
                  <p class="fw-semibold mb-0">
                    {{ profile.phone || 'Not provided' }}
                  </p>
                </div>

                <div class="col-md-6">
                  <label class="text-muted">Account Role</label>
                  <p class="fw-semibold mb-0">
                    {{profile.roles?.includes('user') ? 'Trekker' : profile.roles?.join(', ') }}
                  </p>
                </div>

              </div>

              <hr />

              <RouterLink to="/home" class="btn btn-outline-success">
                ← Back to Dashboard
              </RouterLink>

            </div>
          </div>

          <!-- Edit Profile Form -->
          <div v-else class="card shadow-sm border-0">
            <div class="card-body p-4">

              <h4 class="fw-bold mb-4">Edit Profile</h4>

              <form @submit.prevent="saveProfile">

                <div class="row g-3">

                  <div class="col-md-6">
                    <label class="form-label">Full Name</label>
                    <input
                      v-model="form.name"
                      type="text"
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
                      placeholder="Enter phone number"
                    />
                  </div>

                  <div class="col-md-6">
                    <label class="form-label">New Password</label>
                    <input
                      v-model="form.password"
                      type="password"
                      class="form-control"
                      placeholder="Leave blank to keep current password"
                      minlength="6"
                    />
                  </div>

                </div>

                <p class="text-muted small mt-3">
                  Leave the password field empty if you do not want to change it.
                </p>

                <div class="d-flex gap-2 mt-4">
                  <button
                    type="submit"
                    class="btn btn-success"
                    :disabled="saving"
                  >
                    {{ saving ? 'Saving...' : 'Save Changes' }}
                  </button>

                  <button
                    type="button"
                    class="btn btn-outline-secondary"
                    @click="cancelEdit"
                  >
                    Cancel
                  </button>
                </div>

              </form>
            </div>
          </div>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter, RouterLink } from 'vue-router'

const router = useRouter()

const profile = ref(null)
const loading = ref(false)
const saving = ref(false)
const editMode = ref(false)

const errorMessage = ref('')
const successMessage = ref('')

const userDetails = JSON.parse(
  localStorage.getItem('userDetails') || 'null'
)

const form = ref({
  name: '',
  email: '',
  phone: '',
  password: ''
})

function getHeaders() {
  return {
    Authorization: userDetails.auth_token
  }
}

// Load user profile
async function loadProfile() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await axios.get(
      'http://localhost:5000/api/user/profile',
      { headers: getHeaders() }
    )

    profile.value = response.data

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message ||
      'Could not load profile.'
  } finally {
    loading.value = false
  }
}

// Open edit form
function editProfile() {
  form.value = {
    name: profile.value.name,
    email: profile.value.email,
    phone: profile.value.phone || '',
    password: ''
  }

  editMode.value = true
  errorMessage.value = ''
  successMessage.value = ''
}

// Cancel edit
function cancelEdit() {
  editMode.value = false
  errorMessage.value = ''
  form.value.password = ''
}

// Save profile
async function saveProfile() {
  errorMessage.value = ''
  successMessage.value = ''

  if (!form.value.name.trim() || !form.value.email.trim()) {
    errorMessage.value = 'Name and email are required.'
    return
  }

  saving.value = true

  try {
    const data = {
      name: form.value.name.trim(),
      email: form.value.email.trim()
    }

    if (form.value.phone.trim()) {
      data.phone = form.value.phone.trim()
    }

    if (form.value.password) {
      data.password = form.value.password
    }

    const response = await axios.put(
      'http://localhost:5000/api/user/profile',
      data,
      { headers: getHeaders() }
    )

    // Update locally stored user details
    const updatedDetails = {
      ...userDetails,
      name: response.data.user_details.name,
      email: response.data.user_details.email,
      phone: response.data.user_details.phone
    }

    localStorage.setItem(
      'userDetails',
      JSON.stringify(updatedDetails)
    )

    editMode.value = false
    await loadProfile()

    successMessage.value =
      response.data.message || 'Profile updated successfully.'

  } catch (error) {
    errorMessage.value =
      error.response?.data?.message ||
      'Could not update profile.'
  } finally {
    saving.value = false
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

  if (!userDetails.roles?.includes('user')) {
    router.push('/admin')
    return
  }

  loadProfile()
})
</script>
