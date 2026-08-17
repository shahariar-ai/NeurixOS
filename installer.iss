; Neurix OS — Inno Setup installer script
; Compile this with Inno Setup (jrsoftware.org, free) to produce a proper
; Windows setup wizard: NeurixOS_Setup.exe

[Setup]
AppName=Neurix OS
AppVersion=1.0
AppPublisher=FutureTech.ai
AppPublisherURL=https://futuretech.ai
DefaultDirName={autopf}\NeurixOS
DefaultGroupName=Neurix OS
OutputDir=installer_output
OutputBaseFilename=NeurixOS_Setup
SetupIconFile=config\icon.ico
Compression=lzma
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "dist\NeurixOS\*"; DestDir: "{app}"; Excludes: ".env"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: ".env.example"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Neurix OS"; Filename: "{app}\NeurixOS.exe"; IconFilename: "{app}\config\icon.ico"
Name: "{group}\Uninstall Neurix OS"; Filename: "{uninstallexe}"
Name: "{commondesktop}\Neurix OS"; Filename: "{app}\NeurixOS.exe"; IconFilename: "{app}\config\icon.ico"; Tasks: desktopicon

[Run]
Filename: "notepad.exe"; Parameters: """{app}\.env.example"""; Description: "Open .env.example to add your API keys (save it as .env in the same folder)"; Flags: postinstall skipifsilent unchecked
Filename: "{app}\NeurixOS.exe"; Description: "Launch Neurix OS now"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\data"