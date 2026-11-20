"""Start Claude Code against local Ollama only, with the existing pipeline tool."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import urllib.request

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--idea')
    parser.add_argument('--seconds', type=int, default=30, choices=range(10, 61), metavar='10..60')
    parser.add_argument('--scenes', type=int, default=3, choices=range(1, 9), metavar='1..8')
    parser.add_argument('--output-dir')
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--trace', action='store_true')
    args = parser.parse_args()
    claude = shutil.which('claude')
    if not claude:
        packages = Path.home() / 'AppData' / 'Local' / 'Microsoft' / 'WinGet' / 'Packages'
        matches = list(packages.glob('Anthropic.ClaudeCode*/claude.exe'))
        if matches:
            claude = str(matches[0])
    if not claude:
        raise FileNotFoundError('Claude Code is missing')
    spec = importlib.util.spec_from_file_location('shorts_pipeline', HERE / 'make-short.py')
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    models = pipeline.ensure_ollama()['models']
    if 'shorts-agent:latest' not in {item['name'] for item in models}:
        raise ValueError('The local shorts-agent profile is missing. Nothing was downloaded.')
    env = os.environ.copy()
    env.update(ANTHROPIC_BASE_URL='http://127.0.0.1:11434', ANTHROPIC_AUTH_TOKEN='ollama',
               ANTHROPIC_API_KEY='', ANTHROPIC_DEFAULT_HAIKU_MODEL='shorts-agent',
               ANTHROPIC_DEFAULT_SONNET_MODEL='shorts-agent', ANTHROPIC_DEFAULT_OPUS_MODEL='shorts-agent',
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1', DISABLE_AUTOUPDATER='1',
               MAX_THINKING_TOKENS='0', CLAUDE_CODE_MAX_OUTPUT_TOKENS='2048',
               CLAUDE_CODE_GIT_BASH_PATH=r'C:\Program Files\Git\bin\bash.exe',
               PYTHONIOENCODING='utf-8')
    command = [claude, '--bare', '--model', 'shorts-agent', '--setting-sources', '',
               '--strict-mcp-config', '--tools', 'Bash,Read', '--allowedTools', 'Read',
               'Bash(../work/shorts-env/Scripts/python.exe ./make-short.py *)',
               '--system-prompt', (HERE / 'CLAUDE.md').read_text(encoding='utf-8'),
               '--max-turns', '6']
    if args.idea:
        task = (f'Create a Russian local Shorts video. Topic: {args.idea}\n'
                f'Target duration: {args.seconds} seconds. Scene count: {args.scenes}. '
                'Execute the existing pipeline exactly once with the Bash tool now. '
                'Use a 300000 millisecond timeout for the Bash tool. No preliminary file reads are needed.')
        if args.output_dir:
            task += f'\nUse this exact output directory: {args.output_dir}'
        if args.plan_only:
            task += '\nOnly create the script: include --plan-only. Do not render a video.'
        command += ['-p', task]
    if args.trace:
        command += ['--output-format', 'stream-json', '--verbose']
    elif args.json:
        command += ['--output-format', 'json']
    result = subprocess.run(command, cwd=HERE, env=env)
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
