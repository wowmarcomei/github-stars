# ⭐ GitHub 星标 · Cloudflare Workers 版

把 wowmarcomei 的 GitHub 星标整理成一个公开目录：每条仓库保留中文精读摘要，按 AI（9 个子类）和开发者生态分类浏览。

当前生产入口是 Cloudflare 自带的 workers.dev 域名：`https://github-stars.<子域>.workers.dev`。`<子域>` 是账号 `74dbc459453e572d9c39fe5e679d78c3` 的 workers.dev 子域，以 `wrangler deploy` 打印出来的地址为准，本仓库不写死。自定义域名 `github.laomei.app` 以后再加（在 `wrangler.toml` 里取消对应注释）。不要把 `github.lmbiji.com` 配到这个 Worker 上。

![公开目录](screenshots/public.png)

## 架构

```
浏览器 ──► Cloudflare Worker「github-stars」（Hono + TypeScript）
            ├─ 页面：/（公开浏览，src/pages/index.html 文本模块）
            └─ JSON API：GET /api/stars
                 数据在构建时从 data/stars.json 打进 Worker，不使用 D1
```

- **前端**：原生 HTML/CSS/JS（无前端构建），以文本模块打包进 Worker。公开页请求 `/api/stars` 拿到全部仓库，在浏览器里做分类、AI 子类、语言筛选，搜索和排序，支持深色/浅色、卡片/列表，以及 ⌘K / Ctrl+K 命令面板。
- **浏览权限**：目录完全公开，不需要登录，也没有管理后台。
- **数据**：约 500 条仓库的摘要和分类变化不频繁，每周用脚本整份替换 `data/stars.json` 再部署。D1 适合会持续改写的数据（例如 x-bookmarks 的用户和帖子）；这里一份 JSON 就够，避免空的 `database_id` 和迁移。

页面上保留的星标字段：仓库名、中文摘要、英文描述、语言、Star 数、更新时间、分类（含 AI 子类）、话题，以及 GitHub 链接。

## 目录

```
src/index.ts           Worker 入口（页面 + /api/stars）
src/pages/index.html   公开浏览页
data/stars.json        目录数据（提交进仓库，构建时打进 Worker）
data/sum/              可选：按行回填摘要和分类的中间文件
scripts/sync.py        每周同步：刷新 Star 数，合并新增/取消的星标
scripts/fetch.py       sync.py --check 的兼容入口（只打印差异）
scripts/merge.py       用 data/sum/*.txt 回写摘要和分类
scripts/dl.py          下载 README 到 readme/（已 gitignore）
scripts/dig.py         从 README 摘一句，方便写摘要
scripts/catalog.test.mjs  校验条数、摘要、以及未绑定自定义域名
wrangler.toml          Worker 名称、workers_dev = true（暂无 routes）
.github/workflows/deploy.yml  推到 main 或手动触发时部署
```

## 本地开发

```bash
npm install
npm test          # 校验 data/stars.json 与页面/配置
npm run typecheck
npm run dev       # http://127.0.0.1:8787
```

`npm run build` 用 esbuild 把 Worker 打到 `dist/worker.js`，用来确认文本模块和 JSON 能打进包。真正部署走 `wrangler deploy`，不提交 `dist/`。

## 部署

```bash
npm install
npx wrangler login                       # 或设置 CLOUDFLARE_API_TOKEN
# 账号：74dbc459453e572d9c39fe5e679d78c3
npm run deploy                           # 只发布 workers.dev，不登记自定义域名
```

部署结束时 wrangler 会打印 `https://github-stars.<子域>.workers.dev`，那就是当前线上地址。没有 D1，也没有 Worker Secret。`wrangler.toml` 里没有生效的 `routes`，所以这次不会绑定 `github.laomei.app`。以后要绑时，取消该文件里那行 `routes` 的注释，并确认区域 `laomei.app` 在同一个账号上。

本地冒烟（先 `npm run dev`）：

```bash
curl -fsS http://127.0.0.1:8787/api/stars | python3 -c "import json,sys;print(json.load(sys.stdin)['total'])"
curl -fsS http://127.0.0.1:8787/ | grep -q "GitHub 星标"
```

| 深色 | 移动端 | 命令面板 |
|---|---|---|
| ![](screenshots/public-dark.png) | ![](screenshots/public-mobile.png) | ![](screenshots/palette.png) |

## GitHub Actions 自动部署

`.github/workflows/deploy.yml` 在两类事件上运行：

- **拉取请求**：只做 `npm ci`、`tsc --noEmit`、`npm test`、`npm run build`，不部署。
- **推送到 `main`**，或在 Actions 页面手动触发（workflow_dispatch）：上面的检查通过后执行 `wrangler deploy`。

部署步骤：

1. `workers_dev = true` 来自 `wrangler.toml`，没有自定义域名路由；
2. 冒烟检查打的是本次部署输出的 `https://github-stars.<子域>.workers.dev`：`/api/stars` 的 `total` 至少 500，首页 HTML 含有「GitHub 星标」。

### 需要的仓库 Secret

| Secret | 说明 |
|---|---|
| `CLOUDFLARE_ACCOUNT_ID` | `74dbc459453e572d9c39fe5e679d78c3` |
| `CLOUDFLARE_API_TOKEN` | 需要你自己创建，步骤见下 |

### 创建 CLOUDFLARE_API_TOKEN

1. 打开 <https://dash.cloudflare.com/profile/api-tokens>，点击 **Create Token**，然后选择 **Create Custom Token**。
2. 名称填写 `github-actions-github-stars`，权限按下表添加：

   | 类型 | 资源 | 权限 |
   |---|---|---|
   | Account | Workers Scripts | Edit |
   | Account | Account Settings | Read |

   现在只发 workers.dev，不需要 Zone 权限。以后绑定 `github.laomei.app` 时再加：Zone / Workers Routes / Edit、Zone / DNS / Edit、Zone / Zone / Read，区域选 `laomei.app`。

3. 资源范围：**Account Resources** 选择 Include → 账号 `74dbc459453e572d9c39fe5e679d78c3`。
4. 创建令牌后只显示一次。打开本仓库 → **Settings → Secrets and variables → Actions → New repository secret**，名称 `CLOUDFLARE_API_TOKEN`，值粘贴令牌。再添加 `CLOUDFLARE_ACCOUNT_ID` = `74dbc459453e572d9c39fe5e679d78c3`。
5. 合并到 `main` 后会自动部署；也可以在 **Actions → Deploy to Cloudflare → Run workflow** 手动跑一次。

这个 Worker 不读 D1、不读 R2，令牌里不要为了「和其他项目一致」去加无关权限也可以。不要把令牌写进仓库。

## 每周同步

目录的事实来源是 `data/stars.json`。更新流程：

```bash
GITHUB_TOKEN=... python3 scripts/sync.py --check   # 只看新增和移除
GITHUB_TOKEN=... python3 scripts/sync.py           # 写回 data/stars.json
```

`GITHUB_TOKEN` 用在 GitHub API 上，避免未登录限流。脚本会：

- 已有仓库：保留 `summary`、`category`、`group`，刷新 Star 数、描述、语言、topics、`updated_at`；
- 新星标：先归到「其他」，摘要用英文描述占位（没有描述时写「待补充中文摘要」）；
- 取消星标：从文件里删掉。

新仓库补上中文摘要和分类后，提交 `data/stars.json` 并推到 `main`，Actions 会重新部署。也可以在本机 `npm run deploy`。

如果仍用 `data/sum/*.txt`（每行 `序号|分类代码|中文摘要`）批量回填，运行 `python3 scripts/merge.py`。分类代码和以前一样：`a1`–`a9` 是 AI 子类，`o1`–`o16` 是其余分类。`scripts/dl.py` 把 README 下载到 `readme/`，`scripts/dig.py 开始 结束` 摘一句，方便写 `data/sum`。这两步不是线上路径。

## 测试

```bash
npm test
npm run typecheck
npm run build
```

`scripts/catalog.test.mjs` 检查：仓库数不少于 520、每条都有中文摘要和分类、AI 分组和子类一致、`wrangler.toml` 打开了 `workers_dev` 且没有生效的自定义域名路由、公开页有筛选和命令面板、没有登录入口。

## 安全说明

仓库中不包含任何密钥。`CLOUDFLARE_API_TOKEN` 和 `GITHUB_TOKEN` 只放在本机环境变量或 GitHub Actions Secret 里。`.dev.vars`、`*.secret`、`dist/`、`node_modules/` 已加入 `.gitignore`。
