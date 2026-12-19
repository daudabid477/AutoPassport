<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'

const vehicles = ref([])
const loading = ref(true)
const error = ref('')

// Inline edit state
const editingId = ref(null)
const editForm = ref({ make: '', model: '', year: 2020, plate_number: '' })
const saving = ref(false)

async function loadVehicles() {
  loading.value = true
  error.value = ''
  try {
    vehicles.value = await api('/vehicles')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function startEdit(v) {
  editingId.value = v.id
  editForm.value = {
    make: v.make,
    model: v.model,
    year: v.year,
    plate_number: v.plate_number,
  }
  error.value = ''
}

function cancelEdit() {
  editingId.value = null
}

async function saveEdit(id) {
  saving.value = true
  error.value = ''
  try {
    const updated = await api(`/vehicles/${id}`, {
      method: 'PATCH',
      body: editForm.value,
    })
    vehicles.value = vehicles.value.map((v) => (v.id === id ? updated : v))
    editingId.value = null
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}

async function removeVehicle(v) {
  if (!confirm(`Delete ${v.year} ${v.make} ${v.model} (${v.plate_number})?`)) return
  error.value = ''
  try {
    await api(`/vehicles/${v.id}`, { method: 'DELETE' })
    vehicles.value = vehicles.value.filter((item) => item.id !== v.id)
  } catch (e) {
    error.value = e.message
  }
}

onMounted(loadVehicles)
</script>

<template>
  <div style="display:flex;align-items:center;gap:1rem">
    <h2>My Vehicles</h2>
    <RouterLink to="/vehicles/new">+ Add vehicle</RouterLink>
  </div>

  <p v-if="error" style="color:#b00020">{{ error }}</p>
  <p v-if="loading">Loading vehicles...</p>
  <p v-else-if="vehicles.length === 0">
    No vehicles yet. <RouterLink to="/vehicles/new">Add your first vehicle</RouterLink>.
  </p>

  <table v-else border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse;width:100%;max-width:900px">
    <thead>
      <tr>
        <th>Make</th>
        <th>Model</th>
        <th>Year</th>
        <th>Plate</th>
        <th>VIN</th>
        <th>Actions</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="v in vehicles" :key="v.id">
        <template v-if="editingId === v.id">
          <td><input v-model="editForm.make" style="width:100px" /></td>
          <td><input v-model="editForm.model" style="width:100px" /></td>
          <td><input v-model.number="editForm.year" type="number" style="width:70px" /></td>
          <td><input v-model="editForm.plate_number" style="width:110px" /></td>
          <td><code>{{ v.vin }}</code></td>
          <td style="display:flex;gap:.5rem">
            <button @click="saveEdit(v.id)" :disabled="saving">Save</button>
            <button @click="cancelEdit" :disabled="saving">Cancel</button>
          </td>
        </template>
        <template v-else>
          <td>{{ v.make }}</td>
          <td>{{ v.model }}</td>
          <td>{{ v.year }}</td>
          <td>{{ v.plate_number }}</td>
          <td><code>{{ v.vin }}</code></td>
          <td style="display:flex;gap:.5rem">
            <RouterLink :to="`/vehicles/${v.id}`">History</RouterLink>
            <button @click="startEdit(v)">Edit</button>
            <button @click="removeVehicle(v)">Delete</button>
          </td>
        </template>
      </tr>
    </tbody>
  </table>
</template>