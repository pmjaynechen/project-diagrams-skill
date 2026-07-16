# Project Diagrams Skill

为项目开发前的架构评审生成可编辑 draw.io 图：

- 普通软件项目：产品架构图、系统架构图、业务流程图、开发实现流程图，共四图。
- AI 项目：在普通四图基础上增加 AI 建设与运营闭环图，共五图。

第四张图从用户第一次点击、提交、扫描、上传或 API 调用开始，展示系统运行时技术执行链，不画项目管理流程。第五张图覆盖 AI 的指标、数据、建设、评测、灰度、监控、反馈、迭代和回滚闭环。

## 安装

将 `project-diagrams` 目录复制到 Codex Skills 目录：

```bash
cp -R project-diagrams "${CODEX_HOME:-$HOME/.codex}/skills/"
```

## 使用

```text
使用 $project-diagrams 为这个普通软件项目生成开发前四图。
```

```text
使用 $project-diagrams 为这个 AI 项目生成五图和 architecture.md。
```

## 交付物

- `docs/architecture.md`
- `docs/diagrams/01_产品架构图.drawio`
- `docs/diagrams/02_系统架构图.drawio`
- `docs/diagrams/03_业务流程图.drawio`
- `docs/diagrams/04_开发实现流程图.drawio`
- AI项目增加 `docs/diagrams/05_AI建设与运营闭环图.drawio`
- 从各 `.drawio` 导出的 SVG/PNG预览

`.drawio` 是唯一图形事实源，Mermaid、SVG、PNG和截图不能替代可编辑源图。

## 目录

```text
project-diagrams/
├── SKILL.md
├── agents/openai.yaml
├── assets/architecture-template.md
├── references/diagram-standard.md
├── references/drawio-generation.md
└── scripts/validate_drawio.py
```

## 校验

```bash
python project-diagrams/scripts/validate_drawio.py docs/diagrams/*.drawio
```

结构校验后，仍需用 diagrams.net/draw.io 实际打开并检查布局和预览导出。

## License

MIT
