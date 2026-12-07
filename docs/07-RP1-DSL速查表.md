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
