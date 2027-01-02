#!/usr/bin/env node
/**
 * 为 SoloLexis 生成 App Store 用的 iOS 界面截图（6.9" iPhone，1320×2868）。
 *
 * Tauri iOS 用 WKWebView 加载同一份 frontend/dist，因此用同源 dist + 手机视口
 * + 英文界面/英文示例数据即可快速产出上架截图；与真机的主要差异是系统状态栏
 * 与安全区，等 Simulator runtime 装好后可用 simctl 再截真机图核对。
 *
 * 用法：
 *   node scripts/capture-ios-screenshots.mjs [--out appstore/ios]
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from '/Users/jiangcheng/.nvm/versions/node/v20.19.5/lib/node_modules/playwright/node_modules/playwright-core/index.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.resolve(ROOT, process.argv.includes('--out') ? process.argv[process.argv.indexOf('--out') + 1] : 'appstore/ios');
const PORT = 5178;
const URL = `http://localhost:${PORT}/`;

// 6.9" iPhone 截图规格：440 × 956 @3x = 1320 × 2868
const VIEWPORT = { width: 440, height: 956 };
const SCALE = 3;

/** 把巡检 mock 的中文示例数据换成英文，供上架截图使用（不改仓库 mock.js）。 */
export function englishMock(src) {
  const pairs = [
    ["name: '开口 OpenSay'", "name: 'SoloLexis'"],
    ["ui_language: 'zh-CN'", "ui_language: 'en'"],
    // 维度名：长优先，避免先被短词替换
    ['语法与助词', 'Grammar & Particles'],
    ['敬语与文体', 'Politeness & Style'],
    ['用词与搭配', 'Word Choice & Collocation'],
    ['连贯与自然度', 'Flow & Naturalness'],
    ['语法：格与性', 'Grammar: Case & Gender'],
    ['语序与从句', 'Word Order & Clauses'],
    ['用词与语域', 'Word Choice & Register'],
    ['语法与时态', 'Grammar & Tenses'],
    ['虚拟式与语气', 'Subjunctive & Mood'],
    ['词汇丰富度', 'Vocabulary Range'],
    ['连贯与流畅', 'Flow & Fluency'],
    ['用词地道性', 'Word Choice'],
    ['句式多样性', 'Sentence Variety'],
    ['连贯性', 'Coherence'],
    ['语法', 'Grammar'],
    // 示例会话 / 记忆 / 评语
    ['上一句里 “Last weekend I go” 应该用过去式 “went”。先说去了哪儿，再说做了什么，两句更清楚。',
      'In your last line, "Last weekend I go" should be "went". Say where you went first, then what you did.'],
    ['这一句很自然。“It was delicious” 这种短句点评很地道，可以多用。',
      'That sounds natural. Short remarks like "It was delicious" are very idiomatic — use them more.'],
    ["seedFreeSession('自由对话'", "seedFreeSession('Free Conversation'"],
    ['学习目标是能开口介绍自己的家乡', 'Goal: introduce my hometown out loud'],
    ['常犯错误：过去式动词用错', 'Recurring issue: past-tense verbs'],
    ['喜欢聊旅行和美食', 'Enjoys talking about travel and food'],
    ['偏好用中文解释语法点', 'Prefers grammar explanations in Chinese'],
    ['希望练习时先给中文提示', 'Likes a Chinese hint before each practice'],
    ['时态要统一：讲过去的事用过去式，别在中途切回现在时。',
      'Keep tenses consistent: use past tense for past events and avoid switching to present midway.'],
    ['“very good” 可以换成 more natural 的说法，比如 “delicious” 或 “lovely”。',
      'Replace "very good" with something more natural, like "delicious" or "lovely".'],
    ['三句话都是 “主语 + 动词” 开头，试试用 “Last weekend,” 或 “What I loved most was…” 起句。',
      'All three sentences start with "subject + verb". Try opening with "Last weekend," or "What I loved most was…".'],
    ['句子之间缺一个连接，加一个 “and then” 或 “after that” 会更顺。',
      'Add a connector between sentences — "and then" or "after that" — to make it flow.'],
    ['整体意思清楚，但有几处时态和用词可以更自然。',
      'Your meaning is clear; a few tenses and word choices could sound more natural.'],
    ['下一句试着先给结论，再补一个细节，听起来更像母语者。',
      'Next time, lead with the main point and add one detail — that sounds more native.'],
    ["display_name: '格瑞老师'", "display_name: 'Grey'"],
    ["display_name: '小卡'", "display_name: 'Mia'"],
    ["display_name: '妈妈'", "display_name: 'Mum'"],
    ["display_name: '爸爸'", "display_name: 'Dad'"],
    ["display_name: '噗噜'", "display_name: 'Pip'"],
    ["relation: '英语老师，严谨但护着你'", "relation: 'English teacher, precise and kind'"],
    ["relation: '同桌，最爱和你八卦'", "relation: 'Desk mate who loves a good chat'"],
    ["relation: '总在催你早睡的那个'", "relation: 'Always telling you to get some sleep'"],
    ["relation: '带你运动、带你修东西的那个'", "relation: 'Into sports and fixing things together'"],
    ["relation: '养在窗台上的小鹦鹉'", "relation: 'A little parakeet on the windowsill'"],
  ];
  let out = src;
  for (const [zh, en] of pairs) out = out.replaceAll(zh, en);
  // 评语对象的键原本是中文标识符，换成带空格的英文名后必须加引号才是合法 JS
  out = out.replace(/^(\s*)(Grammar|Word Choice|Sentence Variety|Coherence):/gm, '$1"$2":');
  return out;
}

async function waitForServer(timeoutMs = 8000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const r = await fetch(URL);
      if (r.ok) return;
    } catch { /* not ready */ }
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
    const context = await browser.newContext({
      viewport: VIEWPORT, deviceScaleFactor: SCALE, locale: 'en-US', timezoneId: 'Asia/Shanghai',
    });
    await context.addInitScript(() => {
      localStorage.setItem('sololexis.uiLang', 'en');
    });
    await context.addInitScript((src) => {
      // eslint-disable-next-line no-new-func
      new Function(src)();
    }, mockSrc);

    const page = await context.newPage();
    page.on('pageerror', (e) => console.error('PAGE ERROR:', String(e)));
    await page.goto(URL, { waitUntil: 'load' });
    await page.waitForSelector('#viewtabs', { timeout: 10000 });
    await page.waitForTimeout(400);

    const shot = async (name) => {
      await page.waitForTimeout(300);
      const file = path.join(OUT, name);
      await page.screenshot({ path: file });
      console.log('saved', path.relative(ROOT, file));
    };
    const view = async (id) => {
      await page.click(`[aria-controls="view-${id}"]`);
      await page.waitForTimeout(350);
    };

    await shot('01-home.png');
    // 输入一句英文，触发四维度打分 + 升级表达（产品核心闭环）
    await page.fill('#input', 'Last weekend I went to a small cafe with a friend. The coffee was very good and we talked for hours.');
    await page.click('#btn-send');
    await page.waitForTimeout(1200);
    await shot('02-practice-feedback.png');
    // 写作模式：整篇批改抽屉
    await page.click('#mode-writing');
    await page.waitForTimeout(300);
    await page.fill('#input', 'I want to tell you about my weekend. On Saturday I visited a museum with my friend. The exhibition was very good, and then we had lunch near the park. It was a relaxing day.');
    await page.click('#btn-send');
    await page.waitForTimeout(1200);
    await shot('03-writing.png');
    await view('settings');
    await shot('04-settings.png');
  } finally {
    await browser.close();
    try { process.kill(-server.pid); } catch { /* ignore */ }
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((e) => { console.error(e); process.exit(1); });
}
