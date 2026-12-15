import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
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

test('daily sync updates the catalog and leaves deploy to the existing workflow', () => {
  const yml = read('.github/workflows/sync-stars.yml');
  assert.match(yml, /cron:\s*"17 0 \* \* \*"/);
  assert.match(yml, /workflow_dispatch/);
  assert.match(yml, /--only-membership/);
  assert.match(yml, /contents:\s*write/);
  assert.match(yml, /actions:\s*write/);
  assert.match(yml, /git add -- data\/stars\.json/);
  assert.match(yml, /gh workflow run deploy\.yml --ref main/);
  assert.equal(yml.includes('wrangler'), false);
  assert.equal(yml.includes('npm run deploy'), false);
  const sync = read('scripts/sync.py');
  assert.match(sync, /（新星标，待补充中文摘要）/);
  assert.match(sync, /--only-membership/);
  assert.match(sync, /MIN_PUBLIC_STARS = 500/);
});

test('sync keeps existing summaries and placeholders new repos', () => {
  const py = `
import importlib.util
spec = importlib.util.spec_from_file_location("sync", "scripts/sync.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)
old = [{
  "full_name": "keep/me",
  "summary": "保留的中文摘要",
  "category": "AI编程工具",
  "group": "AI",
}]
fresh = [
  {"full_name": "keep/me", "description": "changed", "language": "Rust", "topics": ["x"], "stargazers_count": 9, "updated_at": "t2"},
  {"full_name": "new/repo", "description": "English only", "language": "Python", "topics": [], "stargazers_count": 3, "updated_at": "t3"},
]
keep, added = sync.merge_catalog(old, fresh)
assert keep["summary"] == "保留的中文摘要", keep
assert keep["category"] == "AI编程工具" and keep["group"] == "AI"
assert keep["stargazers_count"] == 9 and keep["language"] == "Rust"
assert added["summary"] == "（新星标，待补充中文摘要）", added["summary"]
assert added["category"] == "其他" and added["group"] == "其他"
try:
    sync.refuse_partial([{}] * 10)
    raise SystemExit("floor should refuse a short list")
except SystemExit as e:
    assert "refusing" in str(e)
print("ok")
`;
  const res = spawnSync('python3', ['-c', py], { encoding: 'utf8' });
  assert.equal(res.status, 0, res.stderr || res.stdout);
});
