$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
$env:PYTHONUTF8=1
$env:PYTHONPATH=Join-Path $pwd 'app'
$python=Join-Path $pwd 'build/venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) {
 python -m venv build/venv
 & $python -m pip install -r requirements.txt
 if ($LASTEXITCODE){exit 1}
}
& $python -B build/art.py
if ($LASTEXITCODE){exit 1}
& $python -B -m PyInstaller --noconfirm --onefile --windowed --noupx --name "Zhang Chengmeng's Laboratory" --distpath . --workpath build/pack --specpath build --icon "$pwd/build/ZCL.ico" --add-data "$pwd/app/web;web" --exclude-module torch --exclude-module torchvision --exclude-module torchaudio --exclude-module sympy --exclude-module numba --exclude-module jax --exclude-module cupy --exclude-module dask --exclude-module pyarrow --exclude-module sklearn --exclude-module matplotlib --exclude-module IPython --exclude-module pandas --exclude-module tkinter --exclude-module pytest --exclude-module scipy.datasets --exclude-module scipy.io.tests --exclude-module notebook --exclude-module sphinx --copy-metadata scipy --copy-metadata numpy app/main.py
exit $LASTEXITCODE
