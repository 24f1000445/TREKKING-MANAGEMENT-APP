
<script setup>
import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import axios from 'axios' 

const name = ref('')
const email = ref('')
const phone = ref('')
const password = ref('')
const message = ref('')
const isLoading = ref(false)
const isError = ref(false)

async function ValidateRegister(){
  message.value=''
  isError.value = false

  if (!name.value || !email.value || !password.value) {
    message.value = 'Please fill all required fields.'
    isError.value = true
    return
  }
  isLoading.value = true
  try {
    const response = await axios.post('http://localhost:5000/api/register', {
      name: name.value,
      email: email.value,
      password: password.value
    })

    message.value = response.data.message
    isError.value = false

  
} catch (error) {
  console.error('Registration error:', error.response?.data || error)

  message.value =
    error.response?.data?.message ||
    error.message ||
    'Registration failed'

  isError.value = true
} finally {
  isLoading.value = false
}

}

</script>

<template>
  <div class="register-page">
    <div class="register-box">
      <h2>Create Account</h2>
      
      <div
        v-if="message"
        class="alert"
        :class="isError ? 'alert-danger' : 'alert-success'"
        role="alert"
      >
        {{ message }}
      </div>

      <p>Join our trekking community!</p>

      <form @submit.prevent="ValidateRegister">
        <label>Full Name</label>
        <input v-model="name" type="text"
               placeholder="Enter your name" required />

        <label>Email Address</label>
        <input v-model="email" type="email"
               placeholder="Enter your email" required />

        <label>Password</label>
        <input v-model="password" type="password"
               placeholder="Create a password" required />

        <button type="submit">Register</button>
      </form>

      <p class="login-link">
        Already have an account?
        <RouterLink to="/login">Login</RouterLink>
      </p>
    </div>
  </div>
</template>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  background: #f4f7f4;
}

.register-box {
  width: 100%;
  max-width: 400px;
  padding: 30px;
  background: white;
  border-radius: 10px;
}

.register-box h2 {
  color: #315e3b;
  text-align: center;
}

.register-box p {
  text-align: center;
  color: #777;
}

.register-box label {
  display: block;
  margin-top: 15px;
  font-weight: bold;
}

.register-box input {
  width: 100%;
  padding: 10px;
  margin-top: 6px;
  border: 1px solid #ddd;
  border-radius: 6px;
}

.register-box button {
  width: 100%;
  padding: 12px;
  margin-top: 22px;
  background: #315e3b;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.login-link {
  margin-top: 20px;
}
</style>
