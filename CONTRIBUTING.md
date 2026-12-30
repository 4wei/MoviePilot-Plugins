# Contributing / 贡献指南

感谢参与贡献。请遵循以下约定：

## 目录结构

- `plugins.v3/<plugin_id_lower>/`：MoviePilot V3 插件源码与运行时构建产物（`dist/assets/`）。
- `tests/v3/<plugin_id_lower>/`：对应插件的 `pytest` 单元测试与脱敏检查。
- `site/`：中英双语 VitePress 文档站点。
- `package.v3.json`：插件市场索引清单。

## 本地开发与校验

```bash
# 1. Python 语法检查
python3 -m py_compile plugins.v3/directresourcesearch/*.py

# 2. 单元测试与脱敏门禁
pytest -v tests/v3/directresourcesearch/

# 3. 前端构建（Vue 3 Module Federation）
cd plugins.v3/directresourcesearch/frontend
npm install
npm run build
```

## 提交红线

- 不得提交任何个人内网 IP（如 `192.168.x.x`）、个人 NAS 路径、API Key、Cookie、Token 或私密日志。
- 不得内置任何站点列表、Jackett/Prowlarr 索引规则或受版权保护的资源链接。
- 文档与测试示例请使用合法公开内容（如 `Ubuntu`、`Debian`、`LibreOffice`、`Python`）。
- 公共类与函数请提供清晰的中文文档字符串（与 MoviePilot V3 规范一致）。
