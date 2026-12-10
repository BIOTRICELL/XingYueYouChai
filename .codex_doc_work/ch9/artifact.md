# 第九章工程配置版文档构建约定

## 参考文档

- 源文件：`E:/写教材/项目九_游戏UI交互与用户界面设计.docx`
- SHA-256：`1ab7586d0582362f8761dc663751b92c14bc40bcfce5e908bdf0cc8e1849caeb`
- Word 渲染页数：10 页
- 结构检查：`.codex_doc_work/ch9/inspection/项目九_游戏UI交互与用户界面设计.json`
- 样式证据：`.codex_doc_work/ch9/template-style-evidence.json`
- 包清单：`.codex_doc_work/ch9/source_package_inventory.json`
- 参考渲染：`.codex_doc_work/ch9/reference_qa/page-01.png` 至 `page-10.png`

## 版式基线

- A4 纵向；单节。
- 页边距：上、下 2.54 cm，左 2.434 cm，右 1.88 cm。
- 一级项目标题使用 `项目` 样式，16 磅、居中、加粗。
- 任务标题使用 `任务` 样式，15 磅、居中。
- 三级标题使用 `三级一、` 样式，12 磅、加粗。
- 正文使用 `Normal`，中文宋体、西文 Times New Roman，10.5 磅，首行缩进。
- 表格使用浅蓝表头、灰色细边框和隔行浅灰底；标题居中。
- 代码放在单列表格中，浅灰底，Consolas 8.4 磅。
- 配图采用源文档的两行占位框：上行为说明与制作建议，下行为图题。

## 可编辑槽位

- 可替换：正文、表格内容、代码摘录、图题、配图说明、课时与实训内容。
- 必须保留：章节名称层级、三任务结构、项目导读/目标/课时/实训/思考的章节节奏、源样式与页面尺寸。
- 输出独立文件，不覆盖源文档。

## 工程事实边界

- 依据 `SampleScene` 与 `StartMenu` 当前层级及脚本编写。
- UI 文本组件以项目真实使用的 `UnityEngine.UI.Text` 为准，不写成 TextMeshPro。
- 设置面板音量滑块当前控制 `AudioListener.volume`，不宣称已有 AudioMixer 分组。
- 当前输入覆盖鼠标、方向键、Enter/Space 与 Esc，不宣称已完成手柄导航。
- 只把 `GameOverPanel` 写成已存在的失败提示，不把未完成的结算界面写成完成项。
- 强调 HUD 初始刷新：数据脚本在 `Start` 主动广播，UI 在 `OnEnable` 订阅并立即读取当前值。

## 验收门槛

- 最终文档应能用 Microsoft Word 打开并导出 PDF。
- 必须逐页检查最终渲染，无文字溢出、空白异常页、表格跨页断裂或代码框被裁切。
- 必须运行文档结构/样式检查，确认标题、表格、代码框和页数合理。
