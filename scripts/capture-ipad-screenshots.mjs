#!/usr/bin/env node
/**
 * 生成 13 英寸 iPad 的 App Store 界面截图（4 屏，@2x 逻辑视口直接对应目标尺寸）。
 *
 * 13" iPad 逻辑分辨率 1366×1024（横）/ 1024×1366（竖），@2x 即 2732×2048 / 2048×2732。
 * 与 iPhone 不同：宽度大于 960px，会走完整桌面/平板布局（侧栏 + 主区），
 * 因此这里是真正的 iPad 宽屏界面，而不是手机截图硬塞进 4:3 画布。
 *
 * 用法：node scripts/capture-ipad-screenshots.mjs [--out appstore/ipad]
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from '/Users/jiangcheng/.nvm/versions/node/v20.19.5/lib/node_modules/playwright/node_modules/playwright-core/index.mjs';
import { englishMock } from './capture-ios-screenshots.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.resolve(ROOT, process.argv.includes('--out') ? process.argv[process.argv.indexOf('--out') + 1] : 'appstore/ipad');
const PORT = 5179;
const URL = `http://localhost:${PORT}/`;
const VIEWPORT = { width: 1366, height: 1024 };
const SCALE = 2;

async function waitForServer(timeoutMs = 8000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try { if ((await fetch(URL)).ok) return; } catch { /* not ready */ }
    await new Promise((r) => setTimeout(r, 150));
  }
  throw new Error('vite preview did not start');
}

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const server = spawn('npx', ['vite', 'preview', '--port', String(PORT), '--strictPort'], {
    cwd: path.join(ROOT, 'frontend'), stdio: 'ignore', detached: true,
  });
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    await waitForServer();
    const mockSrc = englishMock(fs.readFileSync(path.join(ROOT, 'desktop-ux-review/v17/mock.js'), 'utf8'));
    const presets = [
      { dir: OUT, viewport: { width: 1366, height: 1024 } },               // @2x → 2732×2048
      { dir: path.join(OUT, 'portrait'), viewport: { width: 1024, height: 1366 } }, // @2x → 2048×2732
    ];
    for (const { dir, viewport } of presets) {
      fs.mkdirSync(dir, { recursive: true });
      const context = await browser.newContext({
        viewport, deviceScaleFactor: SCALE, locale: 'en-US', timezoneId: 'Asia/Shanghai',
      });
      await context.addInitScript(() => localStorage.setItem('sololexis.uiLang', 'en'));
      await context.addInitScript((src) => { new Function(src)(); }, mockSrc);

      const page = await context.newPage();
      page.on('pageerror', (e) => console.error('PAGE ERROR:', String(e)));
      await page.goto(URL, { waitUntil: 'load' });
      await page.waitForSelector('#viewtabs', { timeout: 10000 });
      await page.waitForTimeout(400);

      const shot = async (name) => {
        await page.waitForTimeout(300);
        const file = path.join(dir, name);
        await page.screenshot({ path: file });
        console.log('saved', path.relative(ROOT, file));
      };
      const view = async (id) => {
        await page.click(`[aria-controls="view-${id}"]`);
        await page.waitForTimeout(350);
      };

      await shot('01-home.png');
      await page.fill('#input', 'Last weekend I went to a small cafe with a friend. The coffee was very good and we talked for hours.');
      await page.click('#btn-send');
      await page.waitForTimeout(1200);
      await shot('02-practice-feedback.png');
      await page.click('#mode-writing');
      await page.waitForTimeout(300);
      await page.fill('#input', 'I want to tell you about my weekend. On Saturday I visited a museum with my friend. The exhibition was very good, and then we had lunch near the park. It was a relaxing day.');
      await page.click('#btn-send');
      await page.waitForTimeout(1200);
      await shot('03-writing.png');
      await view('settings');
      await shot('04-settings.png');
      await context.close();
    }
  } finally {
    await browser.close();
    try { process.kill(-server.pid); } catch { /* ignore */ }
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
