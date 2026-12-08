# 07 · RP/1 DSL 速查表

> 下列语法全部来自**实际编译通过**的工程（12 页 / 480 元件），不是文档抄写。
> 更完整的属性全集见 `reference/rp-language.md` 与 `reference/rp-language.schema.json`。

## 7.1 文件骨架

```text
rp/1 target=9 name="产品名" domain=mobile theme=aurora-glass
palette:
  $brand = #8B5CF6
  $accent = #22D3EE
model Scene id=text no=text title=text place=text dur=text
dataset scenes model=Scene
  - id=s1 no="01" title="雨夜 · 信号塔下" place="外景 · 城市天台" dur="00:08"
var $style = "赛博霓虹"
var $duration = 30
page #home name="工坊" device=iphone-x
  ...
```

| 段落 | 作用 |
| --- | --- |
| `rp/1 target=9` | 头部声明。target 目前只支持 9 |
| `palette:` | 色彩令牌定义，供后续用 `$name` 引用 |
| `model` / `dataset` | 数据模型与数据集 |
| `var` | 全局变量 |
| `page` | 页面 |

## 7.2 尺寸简写

| 写法 | 含义 |
| --- | --- |
| `[fillx38]` | 宽度填满父容器，高 38 |
| `[52x76]` | 固定宽 52 高 76 |
| `w=fill` | 重复器等对象的宽度填满 |

> 省略尺寸时按内容自适应，但用于布局骨架时**务必显式给高度**，否则渲染器无法排版。

## 7.3 页面与手机壳

```text
page #brief name="AI 导演简报" device=iphone-x
  phone-shell #shell title="AI 导演简报" backText="返回" backPage="home" gap=14
```

| phone-shell 属性 | 作用 |
| --- | --- |
| `title` / `subtitle` | 顶栏标题与副标题 |
| `backText` / `backPage` | 返回按钮文案与目标页 |
| `rightText` / `rightPage` | 右侧动作（可省略） |
| `gap` | 内容区间距 |
| `tabBar` | 底部主导航（JSON，见 7.4） |

**device 取值**：`iphone-x` 正好 375x812，是本项目选它的原因。

## 7.4 底部主导航

```text
tabBar={"type":"tab-bar","id":"nav","active":"home","activeIndicator":"dot",
       "activeColor":"#22D3EE","inactiveColor":"#7C8AA5","activeFill":"#22D3EE1A",
       "itemFlex":1,"items":[{"id":"home","label":"工坊","goto":"home"},
                            {"id":"board","label":"分镜","goto":"storyboard"},
                            {"id":"asset","label":"素材","goto":"art"},
                            {"id":"film","label":"审片","goto":"review"}]}
```

只有一级标签页挂 tabBar；流程页不挂，用返回按钮。

## 7.4b 导航形态变体（完整范例见 `templates/nav-variants.rp1`）

### 返回控件：backText 就是普通文字

```text
phone-shell #shell title="流程页" backText="返回" backPage="home"
phone-shell #shell title="流程页" backText="<"   backPage="home"
phone-shell #shell title="流程页" backText="<-"  backPage="home"
phone-shell #shell title="流程页" backText="‹"    backPage="home"
```

> 填什么都行。返回控件的形态是气质的一部分，别默认写“返回”。

### 左上角菜单键 → 抽屉导航

抽屉 = 一个 dynamic-panel 的两个状态（closed / open），菜单键切到 open：

```text
page #home name="首页" device=iphone-x
  phone-shell #shell title="首页" gap=14
    row #topBar [fillx40] layout=row gap=10
      button #menuBtn [36x32] "≡" variant=ghost fontSize=18 color=$ink
        +onClick [{"type":"set-panel-state","target":"drawer","state":"open"}]
      label #topTitle [fillx32] "首页" fontSize=17 fontWeight=700 color=$ink
    dynamic-panel #drawer [fillx500]
      :state closed
        label #hint [fillx20] "点击左上角 ≡ 展开导航" fontSize=13 color=$ink-3
      :state open
        box #drawerBox [fillx500] layout=column gap=8 fill=$bg
          button #item1 [fillx44] "首页" goto=home variant=secondary fontSize=14
          button #item2 [fillx44] "设置" goto=settings variant=secondary fontSize=14
```

> **初始态要放在最前面**（这里先写 closed）。菜单键放左侧时**自建一行顶栏**，
> 不要用 nav-bar 的 `actions` —— 那个位置在标题栏右边。

### 导航条目：文字 / 图标 / 图片

```text
# 纯文字: 直接用 tabBar 的 items[].label
page #p name="页" device=iphone-x
  phone-shell #shell title="页" tabBar={"type":"tab-bar","id":"nav","active":"home","activeIndicator":"underline","activeColor":"#6FB3C4","inactiveColor":"#7A8296","items":[{"id":"home","label":"首页","goto":"home"}]}

# 图标条目: 自建导航行 (tabBar 的 items[].icon 不渲染)
    row #navRow [fillx64] layout=row gap=8
      box #nav1 [fillx64] layout=column gap=4 padding=6 radius=12 fill=$surface-2
        icon #navIcon1 [24x24] icon="home" color=$sys
        label #navText1 [fillx18] "首页" fontSize=11 color=$ink-2

# 图片条目: 把 icon 换成 image, 指向真实素材
        image #navPic [24x24] src="assets/nav_home.png" radius=6
```

| 要点 | 说明 |
| --- | --- |
| `tabBar` 的 `items[].icon` | **不渲染**，只认 `label` |
| 内置图标名 | `home` `search` `chart` `settings` `clock` `layers` `cpu` `heart` `star` `plus` `check` `zap` `bell` `book` `shield` `filter` `sparkles` `arrow-left` 等 |
| 图片条目 | `image` 需要真实素材路径（相对源文件目录） |
| 条目样式 | 一次只选一种，不要同屏混用 |

---

## 7.5 常用元件

```text
label #x name="标题" [fillx22] "文字" fontSize=14 fontWeight=600 color=$ink
paragraph #x name="段落" [fillx48] "文字" fontSize=14 lineHeight=22 color=$ink-2
button #x name="按钮" [fillx48] "文案" goto=parse fill=$gold color=#1A1205 fontSize=15 fontWeight=700
button #x name="次要按钮" [fillx44] "文案" variant=secondary fontSize=13
card #x name="卡片" [fillx176] padding=18 gap=12 radius=20 fill=$surface stroke=$line strokeWidth=1
card #x name="渐变卡" [fillx132] gradient="linear-gradient(140deg,#164E63 0%,#121829 62%)"
box #x name="容器" [fillx86] layout=column gap=8 padding=12 radius=14 fill=$surface-2
row #x [fillx104] layout=row gap=10 justify=between
badge #x name="徽章" [fillx34] "文案" fill=#22D3EE1A color=$accent fontSize=12
icon #x name="图标" [20x20] icon="cpu" color=$accent
image #x [fillx68] src="assets/shot01.jpg" radius=10
textarea #x name="文本域" [fillx104] value="初始内容"
input #x name="输入框" [fillx48] value="初始内容"
list-item #x name="列表项" [fillx56] title="主标题" subtitle="副标题" meta="已选" fill=$surface-2 radius=12
stat-row #x name="统计行" [fillx68] items=[{"label":"场次","value":"12"},{"label":"角色","value":"3"}]
sparkline #x name="迷你曲线" [fillx32] points=[2,4,3,5,4,7,6,8] color=$accent smooth=true
progress-bar #x name="进度条" [fillx8] label="节奏" value=0.78 max=1 w=fill barFill=$accent trackFill=$surface-3
```

### 表单控件（v1.2 补齐 · 完整范例见 `templates/controls.rp1`）

> 编译器**原生支持**下列控件，v1.1 未收录，导致项目清一色只有按钮与文本框。
> 完整可编译范例在 `templates/controls.rp1`，先看那一份再抄片段。

```text
radio #optA [fillx40] "选项 A" group="grp1" checked=true
radio #optB [fillx40] "选项 B" group="grp1" checked=false stroke=$line color=$ink-2
checkbox #chkA [fillx40] "条件 A" checked=false color=$sys
combobox #cat [fillx44] options=["全部分类","分类一","分类二"] selectedIndex=0 fill=$surface-2 stroke=$line color=$ink radius=12
droplist #cat2 [fillx44] options=["甲","乙","丙"] selectedIndex=2
listbox #tags [fillx120] options=["一","二","三","四"] multiple=true selectedIndices=[0,2]
input #kw [fillx44] value="" placeholder="输入关键词" fill=$surface-2 stroke=$line color=$ink radius=12
textarea #desc [fillx104] value="" placeholder="补充说明" fill=$surface-2 stroke=$line color=$ink radius=12
```

| 控件 | 关键属性 | 动作 |
| --- | --- | --- |
| `radio` | `group`（同组互斥）、`checked` | `set-check` |
| `checkbox` | `checked` | `set-check` |
| `combobox` / `droplist` | `options`、`selectedIndex` | `set-option` |
| `listbox` | `options`、`multiple`、`selectedIndices` | `set-option` |

> **注意**：`radio` / `checkbox` **不支持** `variant`（那是按钮的实心/描边属性）。
未选中态用 `stroke` + `color` 表达，直接抄 `templates/controls.rp1` 里的写法。

读取控件当前值用 `@` 表达式：

```text
label #status [fillx20] "='选项=' + text(@optA) + ' 分类=' + @cat" fontSize=13
```

### 常用几何与外观属性

| 属性 | 说明 |
| --- | --- |
| `layout=row / column` | 排列方向 |
| `gap` | 子项间距 |
| `padding` | 内边距 |
| `radius` | 圆角 |
| `fill` / `stroke` / `strokeWidth` | 填充 / 描边 / 描边宽度 |
| `gradient` | 线性渐变字符串 |
| `fontSize` / `fontWeight` / `color` / `align` / `lineHeight` | 文本属性 |
| `justify=between / center` | 主轴对齐 |
| `goto=<页面id>` | 点击跳转（等价于 link 动作） |

## 7.6 动态面板与多态

```text
dynamic-panel #durPanel name="时长选择器" [fillx38]
  :state d30
    row #durRowd30 [fillx38] layout=row gap=8
      button #d15Ond30 name="时长15秒-未选" [fillx38] "15 秒" variant=secondary fontSize=12
        +onClick [{"type":"set-variable","variable":"duration","value":15},
                  {"type":"set-panel-state","target":"durPanel","state":"d15"}]
      button #d30Ond30 name="时长30秒-选中" [fillx38] "30 秒" fill=$gold color=#1A1205 fontSize=12 fontWeight=600
        +onClick [{"type":"set-variable","variable":"duration","value":30}]
```

> **关键规则**：第一个 state 是初始态；每个 state 内放**一套**控件，当前选中项用实心强调色，其余用描边次要态。这样文本与样式永远不会错位（见 docs/04 的 D2 条）。

## 7.7 重复器与数据绑定

```text
repeater #shotList name="分镜列表" dataset=shots key=id w=fill h=372 rowHeight=92 pageSize=4
  :template
    box #shotRow name="分镜条目" [fillx92] layout=row gap=10 padding=8 radius=14 fill=$surface-2
      badge #sceneNo name="场次编号" [fillx40] text={"item":"no"} fill=$surface-3 color=$accent fontSize=12
      label #shotTitle name="镜头标题" [fillx22] text={"item":"title"} fontSize=14 fontWeight=600 color=$ink
```

| 要点 | 说明 |
| --- | --- |
| `dataset` / `key` | 数据源与行主键 |
| `rowHeight` / `pageSize` | 行高与每页行数（决定容器高度） |
| `{"item":"字段"}` | 行内文本绑定 |
| OnItemLoad | 运行时按当前行做 set-text（由编译器生成） |

## 7.8 交互动作

```text
+onClick [{"type":"link","page":"parse"}]
+onClick [{"type":"set-variable","variable":"optCount","value":"已应用 3 项优化建议"}]
+onClick [{"type":"set-panel-state","target":"parsePanel","state":"loading"}]
+onClick [{"type":"set-text","target":"applyStatus","text":"已应用 3 项优化建议"}]
```

| 动作 | 用途 |
| --- | --- |
| `link` | 跳转页面 |
| `set-variable` | 写全局变量（跨页可读） |
| `set-panel-state` | 切换动态面板状态 |
| `set-text` | 改文本（本页立即可见） |

> **状态类按钮一律双写** set-variable 加 set-text，避免「数据变了界面没变」。

## 7.9 变量绑定到文本

```text
label #styleNow name="当前风格摘要" [fillx20]
      "='当前风格：' + var.style + ' · 时长 ' + text(var.duration) + ' 秒'"
label #paintStatus name="重绘状态" [fillx20] text={"variable":"paintState"} fontSize=12 color=$ink-3
```

- `text={"variable":"名字"}` 绑定全局变量。
- `=` 开头是表达式，可拼接变量与函数（`text()` 把数字转成字符串）。

## 7.10 缩进与书写规范

```text
page #x name="页" device=iphone-x      ← 0 缩进
  phone-shell #shell ...                ← 2 空格
    label #y ...                        ← 4 空格
      :state cyber                     ← 与同级控件同缩进（4）
        row #z ...                     ← 6 空格
          +onClick [...]               ← 10 空格（紧随所属元件）
      :template                        ← 与 repeater 同级
```

| 规则 | 原因 |
| --- | --- |
| 统一 2 空格缩进 | DSL 靠缩进表达层级 |
| `:state` 与 `:template` 用冒号前缀 | 编译器的块语法 |
| 事件行紧跟所属元件 | 事件归属于上一个元件 |
| **改完必须编译加审计** | 缩进错了肉眼看不出来 |

## 7.11 调试技巧

1. **渲染图是唯一可靠的调试手段**。改一处，编译，看图。
2. 编译输出里的 `language-ir.json` 与 `compile-plan.json` 能看到编译器怎么理解你的源码。
3. 二分法：注释掉一半页面，看问题是否消失。
4. 怀疑缩进问题时，把整块删掉重打一遍（比逐行调缩进快）。
