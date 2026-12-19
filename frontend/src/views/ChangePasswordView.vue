<script setup>
import { ref } from 'vue'
import { api } from '../api'

const oldPassword = ref('')
const newPassword = ref('')
const error = ref('')
const message = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  message.value = ''
  busy.value = true
  try {
    await api('/auth/change-password', {
      method: 'PUT',
      body: { old_password: oldPassword.value, new_password: newPassword.value },
    })
    message.value = 'Password changed.'
    oldPassword.value = ''
    newPassword.value = ''
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <h2>Change password</h2>
  <form @submit.prevent="submit" style="display:grid;gap:.75rem;max-width:320px">
    <input v-model="oldPassword" type="password" placeholder="Current password" required />
    <input v-model="newPassword" type="password" placeholder="New password (8+ characters)" required />
    <button :disabled="busy">{{ busy ? 'Saving...' : 'Change password' }}</button>
    <p v-if="message" style="color:#0a7a2f">{{ message }}</p>
    <p v-if="error" style="color:#b00020">{{ error }}</p>
  </form>
</template>