# 符号之眼 · Semiotic Eye — 一键环境搭建与验证脚本
param(
    [switch]$SkipTests,
    [switch]$CheckOnly
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "◈ 符号之眼 · Semiotic Eye — Build & Verify" -ForegroundColor Cyan
Write-Host "================================================"

# 1. Python version check
Write-Host "[1/5] 检查 Python 版本..." -ForegroundColor Yellow
$pyVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 未找到 Python，请先安装 Python 3.11+" -ForegroundColor Red
    exit 1
}
Write-Host "  $pyVersion" -ForegroundColor Green

# 2. Virtual environment
Write-Host "[2/5] 配置虚拟环境..." -ForegroundColor Yellow
if (-not (Test-Path ".venv")) {
    python -m venv .venv
    Write-Host "  已创建 .venv" -ForegroundColor Green
} else {
    Write-Host "  .venv 已存在，跳过创建" -ForegroundColor Green
}

# 3. Install dependencies
Write-Host "[3/5] 安装依赖..." -ForegroundColor Yellow
.venv/Scripts/pip install -q streamlit openai python-dotenv requests pytest
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: pip install 失败" -ForegroundColor Red
    exit 1
}
Write-Host "  依赖安装完成" -ForegroundColor Green

# 4. Syntax check
Write-Host "[4/5] 语法检查..." -ForegroundColor Yellow
$files = @("app.py", "src/client.py", "src/parser.py", "src/orchestrator.py",
           "src/renderer.py", "src/dashboard.py", "src/magazine.py",
           "src/chat.py", "src/theory_builder.py",
           "src/theories/__init__.py", "src/theories/base.py",
           "src/theories/saussure.py", "src/theories/peirce_barthes.py",
           "src/theories/hall.py", "src/theories/greimas.py",
           "src/theories/eco.py", "src/theories/lotman.py",
           "src/theories/gestalt.py", "src/theories/color_semiotics.py",
           "src/theories/user_theory.py")
foreach ($f in $files) {
    $result = .venv/Scripts/python.exe -c "import ast; ast.parse(open('$f', encoding='utf-8').read()); print('OK')" 2>&1
    if ($result -ne "OK") {
        Write-Host "  语法错误: $f" -ForegroundColor Red
        Write-Host $result
        exit 1
    }
}
Write-Host "  全部 $($files.Count) 个文件语法检查通过" -ForegroundColor Green

# 5. Import verification
Write-Host "[5/5] 导入验证..." -ForegroundColor Yellow
.venv/Scripts/python.exe -c @"
from src.theories import get_all_theories
from src.dashboard import render_card_grid
from src.orchestrator import run_pipeline, run_synthesis
from src.renderer import render_full_report
from src.magazine import MagazineRenderer
from src.chat import ChatSession
from src.theory_builder import validate_theory_json, save_theory, delete_theory
from src.client import build_client, encode_image
print('All imports OK')
"@
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 导入验证失败" -ForegroundColor Red
    exit 1
}
Write-Host "  全部模块导入成功" -ForegroundColor Green

# 6. Tests (optional)
if (-not $SkipTests -and -not $CheckOnly) {
    Write-Host ""
    Write-Host "运行测试..." -ForegroundColor Cyan
    .venv/Scripts/python.exe -m pytest tests/ -v --tb=short
    if ($LASTEXITCODE -ne 0) {
        Write-Host "测试未全部通过" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "✓ 构建验证完成" -ForegroundColor Green
