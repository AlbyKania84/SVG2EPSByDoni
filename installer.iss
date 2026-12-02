; Inno Setup script - jalankan setelah build_exe.bat selesai
[Setup]
AppName=SVG to EPS Converter By Doni
AppVersion=1.7
AppPublisher=DONIISKHA APPS
DefaultDirName={autopf}\SVG2EPS Converter
DefaultGroupName=SVG2EPS Converter
OutputDir=installer_output
OutputBaseFilename=SVG2EPS-Converter-Setup
SetupIconFile=icon.ico
Compression=lzma
SolidCompression=yes
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\SVG2EPS-Converter.exe

[Files]
Source: "dist\SVG2EPS-Converter.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SVG to EPS Converter"; Filename: "{app}\SVG2EPS-Converter.exe"
Name: "{autodesktop}\SVG to EPS Converter"; Filename: "{app}\SVG2EPS-Converter.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Buat shortcut di Desktop"; Flags: unchecked

[Run]
Filename: "{app}\SVG2EPS-Converter.exe"; Description: "Jalankan aplikasi"; Flags: nowait postinstall skipifsilent
