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
  <div class="page-header">
    <h2>My Vehicles</h2>
    <RouterLink class="btn" to="/vehicles/new">+ Add Vehicle</RouterLink>
  </div>

  <p v-if="error" class="alert alert-error">{{ error }}</p>
  <p v-if="loading" class="muted">Loading vehicles...</p>

  <section v-else-if="vehicles.length === 0" class="card">
    <p class="muted" style="margin:0">
      No vehicles yet. <RouterLink to="/vehicles/new">Add your first vehicle</RouterLink>.
    </p>
  </section>

  <div v-else class="table-wrap">
    <table>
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
            <td><input class="inline-input" v-model="editForm.make" /></td>
            <td><input class="inline-input" v-model="editForm.model" /></td>
            <td><input class="inline-input" v-model.number="editForm.year" type="number" style="width:80px" /></td>
            <td><input class="inline-input" v-model="editForm.plate_number" /></td>
            <td><code class="vin">{{ v.vin }}</code></td>
            <td class="actions">
              <button class="btn-sm" @click="saveEdit(v.id)" :disabled="saving">Save</button>
              <button class="btn-secondary btn-sm" @click="cancelEdit" :disabled="saving">Cancel</button>
            </td>
          </template>
          <template v-else>
            <td>{{ v.make }}</td>
            <td>{{ v.model }}</td>
            <td>{{ v.year }}</td>
            <td><strong>{{ v.plate_number }}</strong></td>
            <td><code class="vin">{{ v.vin }}</code></td>
            <td class="actions">
              <RouterLink class="btn btn-secondary btn-sm" :to="`/vehicles/${v.id}`">History</RouterLink>
              <button class="btn-secondary btn-sm" @click="startEdit(v)">Edit</button>
              <button class="btn-danger btn-sm" @click="removeVehicle(v)">Delete</button>
            </td>
          </template>
        </tr>
      </tbody>
    </table>
  </div>
</template>
