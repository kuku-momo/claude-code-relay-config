# claude-code-relay-config · 一键把中转站写进 AI 客户端

Claude Code、Codex、OpenAI 兼容客户端认的环境变量各不相同，而且 **base_url 该不该带 `/v1`** 正好相反。这个脚本按客户端类型生成正确的环境变量，并自动校正 base_url。

> Claude Code 中转配置 · ANTHROPIC_BASE_URL · codex 接入中转站 · base_url 怎么填

## 安装

```bash
pip install ttapi-relay-switch
```

PyPI: https://pypi.org/project/ttapi-relay-switch/

也可以直接用仓库里的脚本，无需安装。

## 为什么会有 404

| 客户端 | 路径 | base 要不要 /v1 | 鉴权头 |
|---|---|---|---|
| Claude Code | `/v1/messages` | **不带** | `x-api-key` |
| Codex / OpenAI 兼容 | `/v1/chat/completions` | **带** | `Authorization: Bearer` |

客户端会自己往后拼路径。给 Claude Code 的 base 加了 `/v1`，最终请求就是 `/v1/v1/messages` → 404。

## 用法

```bash
python3 relay_switch.py --list

python3 relay_switch.py --client claude-code --base https://ai.tt2066.top --key sk-xxx
# export ANTHROPIC_BASE_URL="https://ai.tt2066.top"
# export ANTHROPIC_AUTH_TOKEN="sk-xxx"

python3 relay_switch.py --client codex --base https://ai.tt2066.top --key sk-xxx --write
```

`--write` 把配置块追加进 `~/.bashrc`（`--rc` 可指定别的文件），带起止标记，重复执行不会重复追加。

## 验证

```bash
curl -s https://ai.tt2066.top/v1/models -H "Authorization: Bearer $OPENAI_API_KEY" | head -c 200
```

返回模型列表 = 链路通。再失败就只可能是客户端配置。

## 相关

- [接入总览](https://kuku-momo.github.io/ai-relay/) · [Claude Code 专篇](https://kuku-momo.github.io/ai-relay/claude-code/) · [错误码对照](https://kuku-momo.github.io/ai-relay/setup/)
- 服务入口：[ai.tt2066.top](https://ai.tt2066.top/)
