$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
python .\local_web_demo.py --host 127.0.0.1 --port 8765
