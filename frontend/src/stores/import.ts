import { ref } from 'vue'
import { defineStore } from 'pinia'
import { inspectDataset } from '@/api/dataset'
import { importDefaultDataset } from '@/api/import'
import type { DatasetInspect, ImportSummary } from '@/types/api'

export const useImportStore = defineStore('import', () => {
  const datasetInfo = ref<DatasetInspect | null>(null)
  const importResult = ref<ImportSummary | null>(null)
  const loadingInspect = ref(false)
  const loadingImport = ref(false)
  const error = ref<string | null>(null)

  async function fetchDatasetInfo() {
    loadingInspect.value = true
    error.value = null
    try {
      datasetInfo.value = await inspectDataset()
    } catch (err: any) {
      error.value = err.message || 'Failed to inspect dataset'
    } finally {
      loadingInspect.value = false
    }
  }

  async function runImport() {
    loadingImport.value = true
    error.value = null
    try {
      importResult.value = await importDefaultDataset()
    } catch (err: any) {
      error.value = err.message || 'Failed to import dataset'
    } finally {
      loadingImport.value = false
    }
  }

  return {
    datasetInfo,
    importResult,
    loadingInspect,
    loadingImport,
    error,
    fetchDatasetInfo,
    runImport,
  }
})
