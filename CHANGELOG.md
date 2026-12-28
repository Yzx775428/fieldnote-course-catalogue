# 原版课程目录 + 精修滚动条

保留 Fieldnote V1.0.0 的页面结构、六门课程、18章、素材和交互。只替换原生滚动条 CSS 区块：纸蓝灰轨道 #e7ebed，墨蓝灰细柄 #b7c5d3，鼠标悬停 #91a7bd，按下 #7c97b0。支持 CSS 滚动条部件的桌面浏览器用 8px 圆头、移除旧式箭头；窄屏和触屏沿用同色标准 thin，在系统强制颜色时返回浏览器的系统大小及颜色。

Native scrolling, dragging, keyboard, touch and forced-colors behaviors were exercised in an isolated Edge browser. All original content and application code are unchanged; the only changed runtime source file is style.css, limited to the scrollbar rules. See tests/scrollbar-source-parity.json.
