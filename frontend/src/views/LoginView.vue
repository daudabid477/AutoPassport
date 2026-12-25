<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { loadUser } from '../auth'

const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    await api('/auth/login', { method: 'POST', body: { email: email.value, password: password.value } })
    await loadUser()
    router.push('/vehicles')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card card-sm">
    <h2>Login</h2>
    <form @submit.prevent="submit" class="form-grid">
      <label class="field">
        Email
        <input v-model="email" type="email" placeholder="you@example.com" required />
      </label>
      <label class="field">
        Password
        <input v-model="password" type="password" placeholder="Enter your password" required />
      </label>
      <button :disabled="busy">{{ busy ? 'Signing in...' : 'Login' }}</button>
      <p v-if="error" class="alert alert-error">{{ error }}</p>
    </form>
    <p class="card-footer">No account? <RouterLink to="/register">Register</RouterLink></p>
  </section>
</template>
