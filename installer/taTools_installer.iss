[Setup]
AppName=taTools
AppVersion=1.0
DefaultDirName={pf}\taTools
DefaultGroupName=taTools
OutputDir=installer
OutputBaseFilename=taTools_Setup
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\\taTools.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\\taTools"; Filename: "{app}\\taTools.exe"
Name: "{group}\\Uninstall taTools"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\\taTools.exe"; Description: "Launch taTools"; Flags: nowait postinstall skipifsilent
