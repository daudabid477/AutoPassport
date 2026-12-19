<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'

const route = useRoute()
const vehicle = ref(null)
const logs = ref([])
const loading = ref(true)
const error = ref('')

async function loadHistory() {
  loading.value = true
  error.value = ''
  const id = route.params.id
  try {
    const [veh, logList] = await Promise.all([
      api(`/vehicles/${id}`),
      api(`/vehicles/${id}/logs`),
    ])
    vehicle.value = veh
    logs.value = logList
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(loadHistory)
</script>

<template>
  <p><RouterLink to="/vehicles">← Back to my vehicles</RouterLink></p>

  <p v-if="loading">Loading service history...</p>
  <p v-else-if="error" style="color:#b00020">{{ error }}</p>

  <template v-else-if="vehicle">
    <h2>{{ vehicle.year }} {{ vehicle.make }} {{ vehicle.model }}</h2>
    <p>
      <strong>Plate:</strong> {{ vehicle.plate_number }} &nbsp;|&nbsp;
      <strong>VIN:</strong> <code>{{ vehicle.vin }}</code>
    </p>

    <h3>Verified Service History (Read-Only)</h3>
    <p v-if="logs.length === 0">No service logs recorded for this vehicle yet.</p>

    <table v-else border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse;width:100%;max-width:900px">
      <thead>
        <tr>
          <th>Date</th>
          <th>Service Type</th>
          <th>Mileage (km)</th>
          <th>Cost</th>
          <th>Description</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="log in logs" :key="log.id">
          <td>{{ log.service_date }}</td>
          <td>{{ log.service_type }}</td>
          <td>{{ log.mileage_km.toLocaleString() }}</td>
          <td>{{ log.cost.toFixed(2) }}</td>
          <td>{{ log.description || '—' }}</td>
        </tr>
      </tbody>
    </table>
  </template>
</template>