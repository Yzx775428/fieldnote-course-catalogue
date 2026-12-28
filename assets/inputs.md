# Input packet｜素材与设计交接

- [course-data.json](course-data.json)：唯一内容输入，6个记录，各有3章。字段 id、topic、title、description、duration、level、art、alt、chapters；章字段 id、title、minutes、note、practice。
- [design-reference.svg](design-reference.svg)：原创桌面目录、移动目录和详情构想板（是设计资料，不是浏览器截图）。真实成品截图在 screenshots。
- [art/](art/)：6 张不同教学原绘 SVG 和一枚原创工作室标识。图名与记录 art 对应：type.svg、water.svg、grid.svg、color.svg、light.svg、state.svg；mark.svg 是标识。
- `reference/course-data.js` 是相同 JSON 的脚本包装，让直接双击本地 HTML 即可加载，不使用 file-fetch。

## 视觉规范

**Fieldnote 学习工作室**：课堂笔记感，而非新闻、销售或企业仪表盘。采取暖白纸面 `#f4f4ef`、深蓝墨 `#1e344d`、强调蓝 `#2d5482`、灰蓝辅助文字 `#566777`；大标题系统衬线、卡片和控件系统无衬线。圆角12/8px，8px间距体系（8/16/24/32/48），信息结构优先；无远程字体加载。

- 桌面：导览 → 学习标题/进度面板并列 → 分类+搜索 → 3列卡片。
- 平板：两列课程，顶部适配；手机：标题、进度、工具栏纵排，单列可读。
- 课程详情：原绘图、准确对象标题、进度与3个章卡；每章真实有简短知识及实践题和可逆勾选。使用本地浏览器状态保存进度。
- 参考原理采用已实际读取的专业 UI 技能：编辑式双色字体层级、视觉焦点、8px间距、响应式栅格和图片比例；CSS 采用原生浏览器标准，自写界面和 SVG。

## 精确验收序列

默认：type, water, grid, color, light, state。Design：type,color；Science：water,light；Code：grid,state。  
输入 `  wAtEr  ` 得 water；Science 与 water 组合得 water；Design 与 water 组合得空状态；`cOdE` 得 grid,state。

完成身份使用课程 id + 对应三个章节的布尔数组，不按累计点击次数记录。

