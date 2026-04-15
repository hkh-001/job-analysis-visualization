<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

interface HeatmapCell {
  x: string
  y: string
  value: number
}

const props = defineProps<{
  data: HeatmapCell[]
  xLabels: string[]
  yLabels: string[]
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

  // 将 data 映射为 [xIndex, yIndex, value]
  const mappedData = props.data.map((item) => {
    const xIndex = props.xLabels.indexOf(item.x)
    const yIndex = props.yLabels.indexOf(item.y)
    return [xIndex, yIndex, item.value]
  })

  chartInstance.setOption({
    title: {
      text: props.title || '',
      left: 'center',
      textStyle: { fontSize: 14, fontWeight: 'normal' },
    },
    tooltip: {
      position: 'top',
      formatter: (params: any) => {
        const x = props.xLabels[params.value[0]]
        const y = props.yLabels[params.value[1]]
        const v = params.value[2]
        return `${x} / ${y}<br/>平均薪资: $${v}K`
      },
    },
    grid: {
      left: '15%',
      right: '10%',
      top: '15%',
      bottom: '15%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: props.xLabels,
      splitArea: { show: true },
      axisLabel: { rotate: 30, interval: 0 },
    },
    yAxis: {
      type: 'category',
      data: props.yLabels,
      splitArea: { show: true },
      axisLabel: { overflow: 'truncate' },
    },
    visualMap: {
      min: 0,
      max: Math.max(...props.data.map((d) => d.value), 100),
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '0%',
      inRange: {
        color: ['#e0f3f8', '#abd9e9', '#74add1', '#4575b4', '#313695'],
      },
    },
    series: [
      {
        name: 'Avg Salary',
        type: 'heatmap',
        data: mappedData,
        label: {
          show: true,
          formatter: (params: any) => params.value[2],
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)',
          },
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

watch(() => [props.data, props.xLabels, props.yLabels], setOption, { deep: true })

function getImageURL() {
  return chartInstance?.getDataURL({ type: 'png', pixelRatio: 2, backgroundColor: '#fff' }) || ''
}

defineExpose({ getImageURL })
</script>

<template>
  <div v-if="!data.length || !xLabels.length || !yLabels.length" class="empty-state">
    <div class="empty-text">暂无数据</div>
  </div>
  <div v-else ref="chartRef" class="heatmap-chart" />
</template>

<style scoped>
.heatmap-chart {
  width: 100%;
  height: 360px;
}

.empty-state {
  width: 100%;
  height: 360px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
  font-size: 14px;
}
</style>
