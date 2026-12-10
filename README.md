# 每日雅思外刊精读工作台 · Daily IELTS Reader

纯静态单文件前端实现的《经济学人》暖纸杂志风雅思外刊精读工作台，零构建依赖，直接部署到 GitHub Pages / Vercel / Cloudflare Pages 即可使用。

## 目录结构

```text
.
├── public/
│   ├── index.html          # 单文件前端页面（直接读取 ./data/articles.json）
│   └── data/
│       └── articles.json   # 每日文章与历史归档（最多保留 60 篇，按日期倒序）
├── .gitignore
└── README.md
```

## 本地预览

由于浏览器安全策略不允许 `file://` 直接 `fetch` 本地 JSON，请在项目根目录启动任意静态服务器：

```bash
python3 -m http.server 8000 -d public
# 或
npx serve public
```

随后在浏览器访问 `http://localhost:8000`。

## 核心功能

- **暖纸杂志风精读排版**：`#FAF8F5` 米白底色、`Georgia` 衬线英文 + 无衬线中文，桌面端左右分栏（右侧工作台吸顶跟随），移动端底部抽屉自适应。
- **0 延迟雅思核心词精讲**：预生成词表自动以极淡下划线提示，点击立即展示音标、词性、语境中文释义、词根/联想记忆法、雅思同义替换与高频搭配；未命中词条自动回退至免密钥 Free Dictionary API。
- **英/美音朗读**：内置 Web Speech API，支持 UK / US 双口音切换朗读。
- **雅思阅读自测**：文末可折叠 3 道真题风格自测题，支持交卷判分与中文解析。
- **本地生词本 & 闪卡复习**：支持一键收藏、`localStorage` 持久化、导出 UTF-8 CSV 及 3D 翻面闪卡复习。
- **自定义文章导入**：点击顶部「粘贴自定义文章」随时粘贴任意英文外刊进行逐词查词与生词收集。
