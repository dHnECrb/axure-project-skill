# tools/ 脚本清单

> 所有脚本都做了**参数化**，不写死项目路径；Python 脚本只用标准库（除 `docxkit.py` 需要 Pillow 读图片尺寸）。
>
> **模板清单**（均在 `templates/`，已实测通过编译门禁）：
>
> | 文件 | 用途 | 什么时候用 |
> | --- | --- | --- |
> | `skeleton.rp1` | 最小可编译骨架 + 中性占位色板 | 每个项目从这里开始 |
> | `patterns.rp1` | 交互结构模式（多态选择器/双态生成/重复器/卡片网格） | 需要某种交互写法时 |
> | `controls.rp1` | **下拉/单选/复选/列表框/输入框** 可编译范例 | 项目不该只有按钮和文本框时 |
> | `nav-variants.rp1` | **导航形态变体**（底部/抽屉/侧边 · 文字/图标/图片 · 返回按钮变体） | 决定导航形态时 |
> | `theme-slots.rp1` | 主题槽位规格（中性占位色） | 每个项目填色板时 |
> | `examples/` | 已落地主题样例 | 参考写法，**勿抄色值** |

## 一、环境与流水线（PowerShell）

| 脚本 | 作用 | 用法 |
| --- | --- | --- |
| `bootstrap.ps1` | 一键搭建环境：项目内 venv + Python 依赖 + 下载编译链 zee-rp + 探测 Node 运行时 | `powershell -ExecutionPolicy Bypass -File tools\bootstrap.ps1` |
| `compile.ps1` | 编译 RP/1 源码 → Axure 原生 .rp，同时输出各页与各状态的 @2x 渲染图、审计报告 | `powershell -ExecutionPolicy Bypass -File tools\compile.ps1 -Spec x.rp1 -OutDir build\x` |
| `audit.ps1` | 结构审计一条龙：解析完整性 → 工程摘要 → 可达性 → 命名体检 | `powershell -ExecutionPolicy Bypass -File tools\audit.ps1 -Rp x.rp` |

### compile.ps1 参数

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `-Spec` | 必填 | RP/1 源文件路径 |
| `-OutDir` | 必填 | 输出目录（.rp + 渲染图 + 审计报告） |
| `-Rp` | `<OutDir>\<同名>.rp` | 输出 .rp 路径 |
| `-Repo` | `tools\zee-rp-main` | 编译链目录 |
| `-Node` | 自动探测 | node 可执行文件路径 |
| `-Python` | 自动探测 | Python 路径（编译图像资源时需要 Pillow） |

### audit.ps1 参数

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `-Rp` | 必填 | 要审计的 .rp |
| `-Repo` | `tools\zee-rp-main` | 编译链目录 |
| `-Out` | `.rp 同级 read.json` | rp-read 的 JSON 输出位置 |
| `-Node` | 自动探测 | node 路径 |

> **注意**：`.ps1` 文件必须存为 **UTF-8 with BOM**。Windows PowerShell 5.1 读取无 BOM 的 UTF-8 脚本时按系统 ANSI（中文环境为 GBK）解码，脚本里的中文会把字符串引号弄乱，直接报「字符串缺少终止符」。`bootstrap.ps1` 等脚本已按此规则保存。

---

## 二、分析与校验（Python，标准库）

| 脚本 | 作用 | 用法 |
| --- | --- | --- |
| `env_probe.py` | 环境自检：Axure 安装、Node 运行时、venv、编译链是否就位 | `python tools\env_probe.py` |
| `inspect_rp.py` | 把 rp-read 的 JSON 压成一页可读报告（容器、内容、站点地图、状态机、变量） | `python tools\inspect_rp.py read.json` |
| `verify_reachability.py` | 页面可达性：每页入边/出边、孤立页、失效跳转；退出码 1 表示不通过 | `python tools\verify_reachability.py read.json` |
| `lint_names.py` | 命名体检：重名清单、中文名覆盖率、非中文命名样本；`--strict` 时有重名即失败 | `python tools\lint_names.py read.json` |
| `analyze_samples.py` | 案例分析器：批量读 .rp（RP9 二进制 + RP8 ZIP 都支持），产出体量对照表 | `python tools\analyze_samples.py D:\Download\LocalSend --out report.json` |
| `validate_docx.py` | DOCX 结构校验：zip 完整性、XML 合法性、content-type 覆盖、关系悬空、图片比例、表格宽度 | `python tools\validate_docx.py 设计文档.docx` |
| `probe_container.py` | 容器格式探针：用最小 .rp 样本逆向出容器结构（格式研究用） | `python tools\probe_container.py` |

> **读取 JSON 时一律用 `utf-8-sig`**：rp-read 的输出如果经 PowerShell `Out-File -Encoding utf8` 落盘会带 BOM，用 `utf-8` 读会抛 `Unexpected UTF-8 BOM`。

---

## 三、文档生成（Python）

| 脚本 | 作用 | 用法 |
| --- | --- | --- |
| `docxkit.py` | **带图 DOCX 生成器**。支持标题三级、表格、列表、代码块、引用块、粗体、行内代码、图片 | `python tools\docxkit.py 输入.md 输出.docx <base_dir>` |
| `md2docx.py` | 简易 md → docx（无图），用于快速产出纯文字规格书 | `python tools\md2docx.py 输入.md 输出.docx` |
| `make_art.py` | 程序化生成预演帧位图（AI 出图额度不足时的占位素材方案） | `python tools\make_art.py` |

### docxkit.py 的 markdown 扩展

```markdown
![图注文字](相对/图片.png){2.3}      ← 宽度单位是英寸
| 列 A | 列 B |
| --- | --- |
| 普通行 | **粗体** |
```

- 图片相对 `base_dir` 解析；`base_dir` 传项目根目录最省事。
- 表格单元格宽度按列数均分（正文宽 9360 dxa），固定 `tblLayout=fixed`，避免超宽。
- 生成后**必须**跑 `validate_docx.py`。

> `make_art.py` 与 `probe_container.py` 是原项目的研究脚本，路径写死在原项目路径上，**直接使用前需要改常量**。
>
> `--Repo` 参数可指向外部的编译链目录（默认 `tools\zee-rp-main`），
> 例如 `compile.ps1 -Spec x.rp1 -OutDir build\x -Repo D:\path\to\zee-rp-main`。
> **重复编译请换新的 `-OutDir`**，编译器拒绝覆盖已存在的 .rp（见 docs/04 坑 K4）。

---

## 四、外部依赖

| 依赖 | 来源 | 必需性 |
| --- | --- | --- |
| Python 3.9+ | 系统 | 必需 |
| Pillow | `pip install Pillow` | 仅 `docxkit.py` 需要（读图片尺寸） |
| numpy / scipy | `pip install numpy scipy` | 仅 `make_art.py` 需要 |
| Node 运行时 | 借用 Electron（见 docs/01 §1.3） | 编译与审计必需 |
| zee-rp 编译链 | `bootstrap.ps1` 自动下载 | 编译与审计必需 |
