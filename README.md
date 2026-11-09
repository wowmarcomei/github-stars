# ⭐ GitHub Stars · wowmarcomei

把 521 个 GitHub 星标仓库整理成一个精致的单文件离线页面：每个仓库都有中文精读摘要，按 AI（9 个子类）与开发者生态共 25 个分类整理。

![preview](preview.png)

## 功能
- ⌘K / Ctrl+K / `/` 命令面板搜索，键盘上下选择
- Bento 概览：总数动画、分类环形图、语言构成、Top 5
- 分类胶囊导航（AI 子类二级展开）、语言筛选、按 Star/更新/名称排序
- 网格/列表视图切换，深色/浅色主题（记忆偏好），移动端适配，尊重 reduced-motion

## 构建
```bash
python3 build.py   # 将 stars.json 注入 template.html 生成 index.html
```
| 浅色 | 移动端 | 命令面板 |
|---|---|---|
| ![](preview-light.png) | ![](preview-mobile.png) | ![](preview-palette.png) |
