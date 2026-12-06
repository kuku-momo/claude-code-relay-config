#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 API 中转站配置写进各种 AI 客户端的正确位置。

不同客户端认不同的环境变量名和路径，手抄容易错。这个脚本做三件事：
  1) 打印该客户端应该设的环境变量（可直接复制）
  2) --write 时把它们写进 shell 启动文件或 Windows 用户环境
  3) 检查 base_url 该不该带 /v1（这是 404 的头号来源）

用法:
    python3 relay_switch.py --client claude-code --base https://ai.tt2066.top --key sk-xxx
    python3 relay_switch.py --client codex --base https://ai.tt2066.top/v1 --key sk-xxx --write
    python3 relay_switch.py --list
"""
import argparse, os, sys

CLIENTS = {
    'claude-code': {
        'desc': 'Claude Code（Anthropic 协议，base 不带 /v1）',
        'env': {'ANTHROPIC_BASE_URL': '{base}', 'ANTHROPIC_AUTH_TOKEN': '{key}'},
        'strip_v1': True,
    },
    'codex': {
        'desc': 'Codex CLI（OpenAI 协议，base 带 /v1）',
        'env': {'OPENAI_BASE_URL': '{base}', 'OPENAI_API_KEY': '{key}'},
        'strip_v1': False,
    },
    'openai-compat': {
        'desc': '任意 OpenAI 兼容客户端',
        'env': {'OPENAI_BASE_URL': '{base}', 'OPENAI_API_KEY': '{key}'},
        'strip_v1': False,
    },
    'anthropic-compat': {
        'desc': '任意 Anthropic 兼容客户端',
        'env': {'ANTHROPIC_BASE_URL': '{base}', 'ANTHROPIC_API_KEY': '{key}'},
        'strip_v1': True,
    },
}


def normalize(base, strip_v1):
    b = base.rstrip('/')
    if strip_v1 and b.endswith('/v1'):
        b = b[:-3]
        return b, True
    if not strip_v1 and not b.endswith('/v1'):
        return b + '/v1', True
    return b, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--client', choices=sorted(CLIENTS))
    ap.add_argument('--base')
    ap.add_argument('--key')
    ap.add_argument('--write', action='store_true', help='写进 shell 启动文件')
    ap.add_argument('--rc', default=os.path.expanduser('~/.bashrc'))
    a = ap.parse_args()

    if a.list or not a.client:
        for k, v in CLIENTS.items():
            print('%-18s %s' % (k, v['desc']))
        return 0

    if not a.base:
        ap.error('--base 必填，例如 https://ai.tt2066.top')

    spec = CLIENTS[a.client]
    base, fixed = normalize(a.base, spec['strip_v1'])
    if fixed:
        print('# 已自动校正 base_url：%s -> %s' % (a.base, base), file=sys.stderr)

    lines = []
    for k, tpl in spec['env'].items():
        v = tpl.format(base=base, key=a.key or '<YOUR_API_KEY>')
        lines.append('export %s="%s"' % (k, v))

    print('# ' + spec['desc'])
    print('\n'.join(lines))

    if a.write:
        marker = '# >>> relay-switch (%s) >>>' % a.client
        block = '\n'.join(['', marker] + lines + ['# <<< relay-switch <<<'])
        with open(a.rc, 'a', encoding='utf-8') as f:
            f.write(block + '\n')
        print('\n已写入 %s（重开终端或 source 后生效）' % a.rc, file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
