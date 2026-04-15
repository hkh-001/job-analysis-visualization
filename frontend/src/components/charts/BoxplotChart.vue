<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

interface BoxplotItem {
  level: string
  min: number
  q1: number
  median: number
  q3: number
  max: number
}

const props = defineProps<{
  data: BoxplotItem[]
  title?: string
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

  const categories = props.data.map((item) => item.level)
  const boxData = props.data.map((item) => [item.min, item.q1, item.median, item.q3, item.max])

  chartInstance.setOption({
    title: {
      text: props.title || '',
      left: 'center',
      textStyle: { fontSize: 14, fontWeight: 'normal' },
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const name = params.name
        const vals = params.data
        return `${name}<br/>Min: $${vals[0]}K<br/>Q1: $${vals[1]}K<br/>Median: $${vals[2]}K<br/>Q3: $${vals[3]}K<br/>Max: $${vals[4]}K`
      },
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%',
      top: '15%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: categories,
      axisLabel: { rotate: 30, interval: 0 },
      splitLine: { show: false },
    },
    yAxis: {
      type: 'value',
      name: 'Salary (K USD)',
      splitLine: { lineStyle: { type: 'dashed' } },
    },
    series: [
      {
        name: 'boxplot',
        type: 'boxplot',
        data: boxData,
        itemStyle: {
          color: '#91cc75',
          borderColor: '#5470c6',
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
  <div v-else ref="chartRef" class="boxplot-chart" />
</template>

<style scoped>
.boxplot-chart {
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
