# 独立验收说明

从本目录上一级（交付根）直接打开 `index.html`。准备浏览器的新本地配置，以 1280×900、768×900、390×844 三个尺寸分别完成下列流程。测试只访问本地参考页。

1. 检查首屏、整页、课程详情、空态、有一章完成和持久化画面。根目录 screenshots 提供每个尺寸六张真实当前版本证据。
2. 分类及搜索：六门总数、3 个题类各 2 门、Science+water=1、Design+water=0、cOdE=2、Clear filters 恢复六门及输入焦点。精确期望见 `../assets/inputs.md`。
3. 用键盘 Tab 到 Water 的课程按钮并以 Enter 开启详情。Tab 到第一章复选框后按 Space，计数变1/3，再按 Space 返回0/3。随后分别勾选三章、取消第一章；第二第三仍被勾选，2/3。
4. Esc 关闭并返回原触发按钮。重新从根 index.html 打开；Water 的两章仍完成，其余课仍为0。逐个开启6门，检查18章文本与图版，对每个关闭进行焦点复原。
5. 在 Type 完成一章，Water2+Type1=共3章。点击 Reset progress，六门全0并且重新打开仍0。该测试用新配置不接触其他网页用户数据。
6. 用开发者工具检查无横向溢出（scrollWidth≤innerWidth）、0外网HTTP/HTTPS/WS请求、0页面JS异常，主要按钮可见且触控区≥44 CSS px。

`browser-results.json` 保存了实际隔离 Edge 的每个视口断言和 PASS/FAIL，非模拟 DOM。移动尺寸为浏览器真实内核的触屏模拟，不声明已验实体手机。

运行 `python tests/verify-source.py` 可复验静态交付结构、输入数据、合法本地图版、颜色对比、浏览器记录、截图和文件哈希。此验证脚本不访问网络；网站本身无Python或Node运行依赖。另有 scrollbar-results.json（32项原生滚动专项，桌面两个尺寸及触屏模拟）与 scrollbar-hover.json（真实悬停截图色值计数）；scrollbar-source-parity.json 对比前版源文件。进入页面及课程详情，使用滚轮、拖动滚动柄、Page Down、触屏滑动；浏览器强制颜色模拟时确认恢复系统滚动条。screenshots/scrollbar 中有同视口、同位置的新旧原始截图、实际悬停及对照图。

所有判定以 [rubric.csv](../rubric.csv) 明确的 Yes/No 条件为准。

