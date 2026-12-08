import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const root = new URL('..', import.meta.url);
const read = (rel) => readFileSync(new URL(rel, root), 'utf8');
const stars = JSON.parse(read('data/stars.json'));

const AI = new Set([
  'AI内容生成应用',
  'AI聊天客户端',
  'AI智能体/Agent平台',
  'RAG/知识库/文档解析',
  'Agent技能/MCP',
  'AI编程工具',
  'AI API代理/网关',
  '大模型训练/推理/评测',
  '提示词/AI资源合集',
]);

test('catalog keeps the starred repos and Chinese summaries', () => {
  assert.ok(stars.length >= 520, `expected >= 520 repos, got ${stars.length}`);
  const names = new Set();
  for (const r of stars) {
    assert.equal(typeof r.full_name, 'string');
    assert.match(r.full_name, /^[^/]+\/[^/]+$/);
    assert.equal(names.has(r.full_name), false, r.full_name);
    names.add(r.full_name);
    assert.match(r.html_url, /^https:\/\/github\.com\//);
    assert.equal(typeof r.summary, 'string');
    assert.ok(r.summary.trim().length > 0, r.full_name);
    assert.equal(typeof r.category, 'string');
    assert.ok(r.category.length > 0);
    assert.ok(r.group === 'AI' || r.group === '其他');
    assert.equal(r.group, AI.has(r.category) ? 'AI' : '其他');
    assert.equal(typeof r.stargazers_count, 'number');
    assert.ok(Array.isArray(r.topics));
  }
});

test('worker config uses workers.dev and bundles the catalog', () => {
  const toml = read('wrangler.toml');
  const active = toml.split('\n').filter((line) => {
    const t = line.trim();
    return t && !t.startsWith('#');
  }).join('\n');
  assert.match(toml, /name = "github-stars"/);
  assert.match(active, /workers_dev = true/);
  assert.doesNotMatch(active, /routes\s*=/);
  assert.doesNotMatch(active, /custom_domain/);
  assert.doesNotMatch(active, /lmbiji/);
  assert.doesNotMatch(toml, /d1_databases/);
  const src = read('src/index.ts');
  assert.match(src, /data\/stars\.json/);
  assert.match(src, /\/api\/stars/);
  assert.match(src, /pages\/index\.html/);
});

test('public page has the browsing chrome and no login wall', () => {
  const html = read('src/pages/index.html');
  for (const needle of ['id="q"', 'id="cats"', 'id="side"', 'id="pal"', 'data-theme', 'GitHub 星标']) {
    assert.ok(html.includes(needle), needle);
  }
  assert.equal(html.includes('>登录<'), false);
  assert.equal(html.includes('/admin'), false);
});
