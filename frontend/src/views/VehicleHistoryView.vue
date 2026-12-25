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
  <p style="margin-top:0"><RouterLink to="/vehicles">← Back to my vehicles</RouterLink></p>

  <p v-if="loading" class="muted">Loading service history...</p>
  <p v-else-if="error" class="alert alert-error">{{ error }}</p>

  <template v-else-if="vehicle">
    <section class="card">
      <h2 style="margin-bottom:0.4rem">{{ vehicle.year }} {{ vehicle.make }} {{ vehicle.model }}</h2>
      <p class="muted" style="margin:0">
        <strong>Plate:</strong> {{ vehicle.plate_number }} &nbsp;•&nbsp;
        <strong>VIN:</strong> <code class="vin">{{ vehicle.vin }}</code>
      </p>
    </section>

    <h3>Verified Service History <span class="muted">(Read-Only)</span></h3>

    <section v-if="logs.length === 0" class="card">
      <p class="muted" style="margin:0">No service logs recorded for this vehicle yet.</p>
    </section>

    <div v-else class="table-wrap">
      <table>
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
            <td><span class="badge">{{ log.service_type }}</span></td>
            <td>{{ log.mileage_km.toLocaleString() }}</td>
            <td>{{ log.cost.toFixed(2) }}</td>
            <td>{{ log.description || '—' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </template>
</template>
