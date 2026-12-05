// Contact sheets of exported slides (exports/png/*.png) for quick visual review.
import { chromium } from 'playwright-chromium'
import { readdirSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

const dir = resolve('exports/png')
const files = readdirSync(dir).filter(f => f.endsWith('.png')).sort((a, b) => parseInt(a) - parseInt(b))
const per = 8
const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 2000, height: 1000 } })
for (let i = 0; i < files.length; i += per) {
  const chunk = files.slice(i, i + per)
  const html = `<body style="margin:0;background:#888;display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:8px">${chunk.map(f =>
    `<div style="position:relative"><img src="png/${f}" style="width:100%;display:block;background:#fff"><span style="position:absolute;top:4px;left:6px;background:#000;color:#fff;font:bold 20px sans-serif;padding:2px 8px">${parseInt(f)}</span></div>`).join('')}</body>`
  const htmlFile = resolve(`exports/sheet-${i / per + 1}.html`)
  writeFileSync(htmlFile, html)
  await page.goto(`file://${htmlFile}`, { waitUntil: 'load' })
  await page.screenshot({ path: `exports/sheet-${i / per + 1}.png`, fullPage: true })
  console.log('sheet', i / per + 1)
}
await browser.close()
