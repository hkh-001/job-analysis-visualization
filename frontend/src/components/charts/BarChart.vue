<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

interface ChartData {
  name: string
  value: number
}

const props = defineProps<{
  data: ChartData[]
  title?: string
  horizontal?: boolean
  color?: string
}>()

const chartRef = ref<HTMLDivElement | null>(null)
let chartInstance: echarts.ECharts | null = null

function initChart() {
  if (!chartRef.value) return
  chartInstance = echarts.init(chartRef.value)
  setOption()
}

function setOption() {
  if (!chartInstance) return

  const isHorizontal = props.horizontal !== false
  const categoryData = props.data.map((item) => item.name)
  const valueData = props.data.map((item) => item.value)

  chartInstance.setOption({
    title: {
      text: props.title || '',
      left: 'center',
      textStyle: { fontSize: 14, fontWeight: 'normal' },
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
    },
    grid: {
      left: isHorizontal ? '20%' : '10%',
      right: '10%',
      bottom: isHorizontal ? '10%' : '15%',
      top: '15%',
      containLabel: true,
    },
    xAxis: {
      type: isHorizontal ? 'value' : 'category',
      data: isHorizontal ? undefined : categoryData,
      axisLabel: { rotate: isHorizontal ? 0 : 30 },
    },
    yAxis: {
      type: isHorizontal ? 'category' : 'value',
      data: isHorizontal ? categoryData : undefined,
      axisLabel: { overflow: 'truncate' },
    },
    series: [
      {
        type: 'bar',
        data: valueData,
        itemStyle: {
          color: props.color || '#409eff',
          borderRadius: isHorizontal ? [0, 4, 4, 0] : [4, 4, 0, 0],
        },
      },
    ],
  })
}

function resize() {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', resize)
})

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  chartInstance?.dispose()
})

watch(() => props.data, setOption, { deep: true })

function getImageURL() {
  return chartInstance?.getDataURL({ type: 'png', pixelRatio: 2, backgroundColor: '#fff' }) || ''
}

defineExpose({ getImageURL })
</script>

<template>
  <div v-if="!data.length" class="empty-state">
    <div class="empty-text">暂无数据</div>
  </div>
  <div v-else ref="chartRef" class="bar-chart" />
</template>

<style scoped>
.bar-chart {
  width: 100%;
  height: 320px;
}

.empty-state {
  width: 100%;
  height: 320px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
  font-size: 14px;
}
</style>
