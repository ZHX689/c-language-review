# C 语言刷题与模拟考试

一个面向 C 语言课程复习的资料项目：**静态网页模拟考试 + 错题库 + 可打印复习文档 + 结构化题库数据**。

- 题库：**68 题**（单选 54、多选 13、判断 1）
- 章节：**12 个知识点章节**
- 复习文档：**19 页 PDF / Word**，整理自 39 页练习截图
- 网页：无需后端和数据库，可直接 GitHub Pages 部署

![刷题设置页](assets/quiz-setup.png)

![代码题作答页](assets/quiz-code.png)

## 功能

- 随机组卷：随堂小测、阶段练习、标准卷、全库模考，也可自定义题量
- 按章节筛选抽题，支持按题型分开作答
- 正计时/倒计时，答题卡，标记题目，交卷自动评分
- 逐题解析：显示正确答案、你的答案、知识点、逐项说明
- **错题库**：答错自动收录，可查看、移出，并支持“错题重练”重新组卷
- 错题记录保存在浏览器 `localStorage`，无需登录
- 响应式布局，手机与桌面均可使用

## 在线刷题

推送到 GitHub 后，在仓库 **Settings → Pages → Build and deployment** 选择 **GitHub Actions**。工作流会自动部署 `site/`，页面地址通常为：

```text
https://<你的GitHub用户名>.github.io/<仓库名>/
```

## 快速开始（本地）

直接打开网页：

```powershell
start site\index.html
```

或者启动本地静态服务器：

```powershell
python -m http.server 8000 --directory site
```

然后访问 <http://localhost:8000>。

## 项目结构

```text
c-language-review/
├─ README.md
├─ NOTICE.md
├─ requirements.txt
├─ .github/workflows/pages.yml   # GitHub Pages 自动部署
├─ site/                         # 可直接部署的静态网站
│  ├─ index.html                 # 单文件刷题 + 模拟考试应用
│  ├─ data/                      # 网页同步用的题库数据
│  └─ downloads/                 # 复习文档下载
├─ docs/
│  ├─ C语言刷题整理.pdf           # 19 页复习文档
│  ├─ C语言刷题整理.docx
│  └─ C语言知识点整理.md
├─ data/
│  ├─ bank.json                  # 68 题结构化题库
│  ├─ course.json                # 课程配置、章节名称
│  └─ 解析报告.txt                # 构建时的跳过/重复题记录
├─ sources/                      # 原始 Markdown 题源
├─ scripts/
│  ├─ build_c_bank.py            # Markdown 题源 → bank.json / course.json
│  ├─ build_c_review.py          # 生成复习文档 DOCX
│  └─ sync_site.py               # 把题库数据同步进静态网页
├─ assets/                       # README 截图
└─ NOTICE.md                     # 资料版权与公开范围说明
```

## 复习文档

[**下载 C语言刷题整理.pdf**](docs/C语言刷题整理.pdf) · [下载 Word 版](docs/C语言刷题整理.docx)

文档按“题型 → 知识点”重排，包含：

1. 选择题与判断题
2. 程序填空题
3. 程序阅读题
4. 程序设计题
5. 知识点速查卡（`printf/scanf`、运算符优先级、VLA、ASCII、补码）
6. 附录：原始 39 页页码索引

整理了 **35 道题和 5 张速查卡**；原文档中的重复答案页、纯代码页已合并到对应题目。

## 重新生成

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

从 `sources/` 重建题库数据：

```powershell
python scripts/build_c_bank.py
python scripts/sync_site.py
```

重建复习文档：

```powershell
python scripts/build_c_review.py
```

如果需要 PDF，可用 LibreOffice / WPS 把生成的 DOCX 转成 PDF，再放到 `docs/` 和 `site/downloads/`：

```powershell
soffice --headless --convert-to pdf --outdir docs "docs/C语言刷题整理.docx"
Copy-Item "docs/C语言刷题整理.pdf" "site/downloads/C语言刷题整理.pdf"
```

> 仓库中已提交生成好的 `bank.json`、`index.html`、PDF 和 DOCX，不安装 Python 也能直接使用网页。

## 题库数据格式

`data/bank.json` 是题目数组，每道题大致包含：

```json
{
  "id": "C1-1",
  "part": "单选·一、程序结构与编译链接",
  "type": "单选题",
  "stem": "题干……",
  "options": ["选项 A", "选项 B", "选项 C", "选项 D"],
  "answer": "D",
  "score": 2,
  "explain": "解析……",
  "optionExplain": ["A 项说明", "B 项说明", "C 项说明", "D 项说明"],
  "kp": "知识点",
  "note": ""
}
```

- `type`：`单选题`、`多选题`、`判断题`
- `answer`：正确选项字母，如 `AC`；判断题的答案在原始数据中兼容中文/字母表示
- `course.json` 保存课程标题、章节顺序和浏览器本地存储前缀

## GitHub Pages 部署

工作流位于 `.github/workflows/pages.yml`，使用 GitHub Actions 官方 Pages 流程：

1. 创建 GitHub 仓库，把本项目推送上去，分支名为 `main`
2. 打开仓库 **Settings → Pages**
3. **Build and deployment → Source** 选择 **GitHub Actions**
4. 等待 Actions 部署完成，访问页面地址

网页是纯静态资源，不需要 Node 构建，也不需要服务器。

## 资料与使用范围

题目、解析和复习文档来自课程资料和用户提供的练习材料；资料版权归原权利人所有。公开仓库前请确认题目再分发授权，详见 [NOTICE.md](NOTICE.md)。
