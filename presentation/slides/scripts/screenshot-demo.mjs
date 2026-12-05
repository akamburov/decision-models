// Screenshots of the demo page (replay mode) for the deck.
// Usage: node scripts/screenshot-demo.mjs   (demo stack must be running on :8080)
import { chromium } from 'playwright-chromium'

const scenarios = ['01-ticket', '02-new-label', '03-ambiguous', '04-injection', '05-bulgarian']
const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1.5 })
for (const s of scenarios) {
  await page.goto(`http://127.0.0.1:8080/?s=${s}&replay&autorun`)
  await page.waitForSelector('.card .ms', { timeout: 20000 })
  await page.waitForTimeout(800) // let bar animations finish
  await page.screenshot({ path: `public/demo/${s}.png`, fullPage: true })
  console.log('saved', s)
}
await browser.close()
