import jsPDF from 'jspdf'
import html2canvas from 'html2canvas'

export interface ExportImageItem {
  name: string
  url: string
}

export interface ExportTableItem {
  title: string
  headers: string[]
  rows: (string | number)[][]
}

export interface ExportPageData {
  title: string
  exportedAt: string
  filters?: string
  kpis?: { label: string; value: string }[]
  images?: ExportImageItem[]
  tables?: ExportTableItem[]
  aiAnalysis?: string
}

function escapeMd(text: string) {
  return text.replace(/\|/g, '\\|').replace(/\n/g, '<br>')
}

export function downloadMarkdown(data: ExportPageData) {
  const lines: string[] = []
  lines.push(`# ${data.title}`)
  lines.push('')
  lines.push(`**导出时间：** ${data.exportedAt}`)
  if (data.filters) {
    lines.push(`**筛选条件：** ${data.filters}`)
  }
  lines.push('')

  if (data.kpis?.length) {
    lines.push('## 关键指标')
    data.kpis.forEach((k) => {
      lines.push(`- **${k.label}：** ${k.value}`)
    })
    lines.push('')
  }

  if (data.images?.length) {
    lines.push('## 图表')
    data.images.forEach((img) => {
      lines.push(`### ${img.name}`)
      lines.push(`![${img.name}](${img.url})`)
      lines.push('')
    })
  }

  if (data.tables?.length) {
    data.tables.forEach((t) => {
      lines.push(`## ${t.title}`)
      lines.push(`| ${t.headers.map(escapeMd).join(' | ')} |`)
      lines.push(`| ${t.headers.map(() => '---').join(' | ')} |`)
      t.rows.forEach((r) => {
        lines.push(`| ${r.map((c) => escapeMd(String(c))).join(' | ')} |`)
      })
      lines.push('')
    })
  }

  if (data.aiAnalysis) {
    lines.push('## AI 解读')
    lines.push(data.aiAnalysis)
    lines.push('')
  }

  const blob = new Blob([lines.join('\n')], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${data.title.replace(/\s+/g, '_')}_${formatDateFile(data.exportedAt)}.md`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

function formatDateFile(iso: string) {
  return iso.slice(0, 10)
}

export async function downloadPdf(data: ExportPageData) {
  const container = document.createElement('div')
  container.style.position = 'fixed'
  container.style.left = '-9999px'
  container.style.top = '0'
  container.style.width = '800px'
  container.style.padding = '24px'
  container.style.backgroundColor = '#fff'
  container.style.fontFamily = 'Arial, sans-serif'
  container.style.color = '#303133'
  container.style.fontSize = '14px'
  container.style.lineHeight = '1.6'

  const contentHtml = buildPdfHtml(data)
  container.innerHTML = contentHtml
  document.body.appendChild(container)

  try {
    const canvas = await html2canvas(container, {
      scale: 2,
      useCORS: true,
      backgroundColor: '#fff',
    })
    const imgData = canvas.toDataURL('image/png')
    const pdf = new jsPDF('p', 'mm', 'a4')
    const pdfWidth = pdf.internal.pageSize.getWidth()
    const pdfHeight = pdf.internal.pageSize.getHeight()
    const imgWidth = canvas.width
    const imgHeight = canvas.height
    const ratio = Math.min(pdfWidth / imgWidth, pdfHeight / imgHeight)
    const imgX = (pdfWidth - imgWidth * ratio) / 2
    let imgY = 10

    const scaledHeight = imgHeight * ratio
    const availableHeight = pdfHeight - 20

    if (scaledHeight <= availableHeight) {
      pdf.addImage(imgData, 'PNG', imgX, imgY, imgWidth * ratio, scaledHeight)
    } else {
      let heightLeft = scaledHeight
      let position = imgY
      pdf.addImage(imgData, 'PNG', imgX, position, imgWidth * ratio, scaledHeight)
      heightLeft -= availableHeight
      while (heightLeft > 0) {
        position = heightLeft - scaledHeight + imgY
        pdf.addPage()
        pdf.addImage(imgData, 'PNG', imgX, position, imgWidth * ratio, scaledHeight)
        heightLeft -= availableHeight
      }
    }

    pdf.save(`${data.title.replace(/\s+/g, '_')}_${formatDateFile(data.exportedAt)}.pdf`)
  } finally {
    document.body.removeChild(container)
  }
}

function buildPdfHtml(data: ExportPageData): string {
  const parts: string[] = []
  parts.push(`<h1 style="font-size:20px;margin-bottom:8px;">${data.title}</h1>`)
  parts.push(`<p style="color:#606266;margin-bottom:4px;">导出时间：${data.exportedAt}</p>`)
  if (data.filters) {
    parts.push(`<p style="color:#606266;margin-bottom:16px;">筛选条件：${data.filters}</p>`)
  } else {
    parts.push(`<div style="margin-bottom:16px;"></div>`)
  }

  if (data.kpis?.length) {
    parts.push('<h2 style="font-size:16px;margin-bottom:8px;">关键指标</h2>')
    parts.push('<div style="display:flex;flex-wrap:wrap;gap:12px;margin-bottom:16px;">')
    data.kpis.forEach((k) => {
      parts.push(
        `<div style="background:#f5f7fa;padding:10px 14px;border-radius:6px;min-width:120px;"><div style="font-size:12px;color:#606266;">${k.label}</div><div style="font-size:16px;font-weight:600;color:#303133;">${k.value}</div></div>`
      )
    })
    parts.push('</div>')
  }

  if (data.images?.length) {
    parts.push('<h2 style="font-size:16px;margin-bottom:8px;">图表</h2>')
    data.images.forEach((img) => {
      parts.push(`<div style="margin-bottom:12px;"><div style="font-size:14px;font-weight:500;margin-bottom:6px;">${img.name}</div><img src="${img.url}" style="max-width:100%;border:1px solid #ebeef5;border-radius:4px;" /></div>`)
    })
  }

  if (data.tables?.length) {
    data.tables.forEach((t) => {
      parts.push(`<h2 style="font-size:16px;margin-bottom:8px;">${t.title}</h2>`)
      parts.push('<table style="width:100%;border-collapse:collapse;margin-bottom:16px;font-size:13px;">')
      parts.push('<thead><tr style="background:#f5f7fa;">')
      t.headers.forEach((h) => {
        parts.push(`<th style="border:1px solid #dcdfe6;padding:8px;text-align:left;font-weight:500;">${h}</th>`)
      })
      parts.push('</tr></thead><tbody>')
      t.rows.forEach((r) => {
        parts.push('<tr>')
        r.forEach((c) => {
          parts.push(`<td style="border:1px solid #dcdfe6;padding:8px;">${c}</td>`)
        })
        parts.push('</tr>')
      })
      parts.push('</tbody></table>')
    })
  }

  if (data.aiAnalysis) {
    parts.push('<h2 style="font-size:16px;margin-bottom:8px;">AI 解读</h2>')
    parts.push(`<div style="background:#f5f7fa;padding:12px;border-radius:6px;white-space:pre-wrap;">${data.aiAnalysis.replace(/\n/g, '<br>')}</div>`)
  }

  return parts.join('')
}
