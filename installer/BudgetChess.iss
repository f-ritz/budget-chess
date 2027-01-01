#define MyAppName "Budget Chess"
#define MyAppVersion "0.5.0"
#define MyAppPublisher "Fritz Wolfram"
#define MyAppExeName "BudgetChess.exe"
[Setup]
AppId={{0DF4CDB5-9183-4B19-BBD7-82A4C64361DF}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/f-ritz/budget-chess
DefaultDirName={localappdata}\Programs\Budget Chess
DefaultGroupName=Budget Chess
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=BudgetChess-Setup-x64
SetupIconFile=..\budget-chess.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
[Files]
Source: "..\dist\BudgetChess.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Budget Chess"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Budget Chess"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Budget Chess"; Flags: nowait postinstall skipifsilent
