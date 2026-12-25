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
  <section class="card card-sm">
    <h2>Change Password</h2>
    <form @submit.prevent="submit" class="form-grid">
      <label class="field">
        Current Password
        <input v-model="oldPassword" type="password" placeholder="Current password" required />
      </label>
      <label class="field">
        New Password
        <input v-model="newPassword" type="password" placeholder="8+ characters" required />
      </label>
      <button :disabled="busy">{{ busy ? 'Saving...' : 'Change Password' }}</button>
      <p v-if="message" class="alert alert-success">{{ message }}</p>
      <p v-if="error" class="alert alert-error">{{ error }}</p>
    </form>
  </section>
</template>
