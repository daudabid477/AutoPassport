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
  <h2>Login</h2>
  <form @submit.prevent="submit" style="display:grid;gap:.75rem;max-width:320px">
    <input v-model="email" type="email" placeholder="Email" required />
    <input v-model="password" type="password" placeholder="Password" required />
    <button :disabled="busy">{{ busy ? 'Signing in...' : 'Login' }}</button>
    <p v-if="error" style="color:#b00020">{{ error }}</p>
  </form>
  <p>No account? <RouterLink to="/register">Register</RouterLink></p>
</template>