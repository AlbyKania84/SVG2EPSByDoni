@echo off
setlocal
echo === Build SVG2EPS Converter (.exe) ===

rem --- Cari Python resmi (hindari python bawaan Inkscape yang tidak punya pip) ---
set PY=
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -m pip --version >nul 2>nul
    if not errorlevel 1 set PY=py -3
)

if not defined PY (
    for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)" 2^>nul') do set PYEXE=%%i
    echo "%PYEXE%" | find /i "Inkscape" >nul
    if not errorlevel 1 set PYEXE=
    if defined PYEXE (
        "%PYEXE%" -m pip --version >nul 2>nul
        if not errorlevel 1 set PY="%PYEXE%"
    )
)

if not defined PY goto nopython
echo Python yang dipakai: %PY%

%PY% -m pip install --upgrade pip pyinstaller tkinterdnd2 pillow
if errorlevel 1 goto err

if not exist icon.png (
    echo Membuat icon.ico ...
    %PY% make_icon.py
)

%PY% -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name "SVG2EPS-Converter" ^
    --icon "icon.ico" ^
    --add-data "icon.ico;." ^
    --add-data "icon.png;." ^
    --collect-all tkinterdnd2 ^
    svg2eps_converter.py
if errorlevel 1 goto err

echo.
echo Selesai! File ada di: dist\SVG2EPS-Converter.exe
echo (Opsional) Buka installer.iss dengan Inno Setup lalu klik Compile untuk membuat Setup.exe
pause
exit /b 0

:nopython
echo.
echo Python resmi tidak ditemukan (yang terdeteksi hanya Python bawaan Inkscape).
echo Solusi:
echo   1. Unduh Python 3.12 dari https://www.python.org/downloads/windows/
echo   2. Saat instal, CENTANG "Add python.exe to PATH" dan biarkan "py launcher" aktif
echo   3. Tutup jendela ini, lalu jalankan build_exe.bat lagi
pause
exit /b 1

:err
echo.
echo Build gagal. Lihat pesan error di atas.
pause
exit /b 1
