
<script setup>
import { ref } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import axios from 'axios'

const email = ref('')
const password = ref('')
const message = ref('')
const isLoading = ref(false)
const isError = ref(false)

const router = useRouter()

async function ValidateLogin() {

  message.value = ''
  isError.value = false

  if (!email.value || !password.value) {
    message.value = 'Please fill all required fields.'
    isError.value = true
    return
  }

  isLoading.value = true

  try {
    const response = await axios.post(
      'http://localhost:5000/api/login',
      {
        email: email.value,
        password: password.value
      }
    )

    const userDetails = response.data.user_details

    if (!userDetails?.auth_token) {
      throw new Error('Invalid login response.')
    }

    localStorage.setItem(
      'userDetails',
      JSON.stringify(userDetails)
    )

    message.value = response.data.message || 'Login successful.'

    // Role-based redirection
    const roles = userDetails.roles || []

    if (roles.includes('admin')) {
      await router.push('/admin')
    }
    else if (roles.includes('staff')) {
      await router.push('/staff')
    }
    else if (roles.includes('user')) {
      await router.push('/home')
    }
    else {
      message.value = 'No valid role assigned to this account.'
      isError.value = true
      localStorage.removeItem('userDetails')
    }

  } catch (error) {
    console.error('Login error:', error.response?.data || error)

    message.value =
      error.response?.data?.message ||
      error.message ||
      'Login failed'

    isError.value = true

  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <main class="login-page container-fluid p-0">
    <div class="row g-0 min-vh-100">

      <!-- Left: Trekking branding -->
      <section
        class="col-lg-6 d-none d-lg-flex hero-panel
               flex-column justify-content-between"
      >

        <div class="hero-content">
          <span class="hero-tag">YOUR NEXT ADVENTURE</span>

          <h1>
            Find your path.<br />
            Feel alive.
          </h1>

          <p>
            Discover beautiful trails, explore the mountains,
            and make every journey unforgettable.
          </p>
        </div>

      </section>

      <!-- Right: Login form UI -->
      <section
        class="col-12 col-lg-6 d-flex align-items-center
               justify-content-center form-panel"
      >
        <div class="login-card">

          <div class="welcome-label">
            WELCOME BACK
          </div>

          <h2>LOGIN</h2>

          <!-- Success / Error Message -->
          <div
            v-if="message"
            class="alert"
            :class="isError ? 'alert-danger' : 'alert-success'"
            role="alert"
          >
            {{ message }}
          </div>

          <!-- Login Form -->
          <form @submit.prevent="ValidateLogin">

            <!-- Email -->
            <div class="mb-4">
              <label for="email" class="form-label">
                Email address
              </label>

              <input
                id="email"
                v-model="email"
                type="email"
                class="form-control custom-input"
                placeholder="you@example.com"
                autocomplete="username"
                required
              />
            </div>

            <!-- Password -->
            <div class="mb-3">
              <label for="password" class="form-label">
                Password
              </label>

              <input
                id="password"
                v-model="password"
                type="password"
                class="form-control custom-input"
                placeholder="Enter your password"
                autocomplete="current-password"
                required
              />
            </div>

            <!-- Login Button -->
            <button
              type="submit"
              class="btn login-btn w-100"
              :disabled="isLoading"
            >
              {{ isLoading ? 'Logging in...' : 'Login to continue' }}
              <span v-if="!isLoading">→</span>
            </button>

          </form>

          <!-- Register -->
          <div class="register-note">
            New to the trails?

            <RouterLink to="/register">
              Trekker registration
            </RouterLink>
          </div>

          <!-- Footer -->
          <div class="security-note">
            <span>✦</span>
            Your next adventure starts here.
          </div>

        </div>
      </section>

    </div>
  </main>
</template>

<style>
.hero-panel {
  padding: 48px 8%;
  color: white;

  background:
    linear-gradient(
      rgba(10, 35, 26, .4),
      rgba(10, 35, 26, .8)
    ),
    url('https://images.unsplash.com/photo-1554710869-95f3df6a3197?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D')
    center / cover no-repeat;
}

.hero-content {
  margin: auto;
  text-align: center;
}

.hero-content p {
  margin: auto;
}

.hero-footer {
  margin: 0;
}

.brand {
  align-self: flex-start;
}

.form-panel {
  padding: 40px;
}

.login-card {
  width: 100%;
  max-width: 400px;
}

.login-card h2 {
  font-size: 32px;
  font-weight: bold;
  margin-bottom: 10px;
}

.subtitle {
  color: #777;
  margin-bottom: 28px;
}

.form-label {
  font-size: 14px;
  font-weight: bold;
}

.custom-input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
}

.login-btn {
  margin-top: 20px;
  padding: 13px;
  background: #315e3b;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: bold;
}

.login-btn:hover {
  background: #244a2d;
  color: white;
}

.register-note {
  margin-top: 24px;
  text-align: center;
  font-size: 14px;
}

.register-note a {
  color: #315e3b;
  font-weight: bold;
  text-decoration: none;
}

.security-note {
  margin-top: 32px;
  text-align: center;
  color: #888;
  font-size: 13px;
}

.welcome-label,
.login-card h2 {
  text-align: center;
}

.welcome-label {
  margin-bottom: 10px;
}
</style>

