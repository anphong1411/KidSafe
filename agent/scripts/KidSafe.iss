#ifndef Payload
  #error Payload directory is required
#endif

[Setup]
AppId=KidSafe.Windows
AppName=KidSafe
AppVersion=1.3.1
AppPublisher=KidSafe
DefaultDirName={autopf}\KidSafe
DisableDirPage=yes
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0.10240
PrivilegesRequired=admin
OutputBaseFilename=KidSafe-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UsePreviousAppDir=no
CloseApplications=no
LicenseFile=KidSafe-Terms-Child.txt

[Messages]
WizardLicense=Điều khoản & Quyền riêng tư dành cho em
LicenseLabel=Hãy cùng ba mẹ đọc kỹ thông tin minh bạch của KidSafe trước khi cài đặt.
LicenseLabel3=Bạn và con có đồng ý tiếp tục cài đặt KidSafe với các cam kết trên không?
LicenseAccepted=&Tôi và con đã đọc và đồng ý
LicenseNotAccepted=&Không đồng ý

[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{commonprograms}\KidSafe"; Filename: "{app}\runtime\pythonw.exe"; Parameters: "-I ""{app}\agent\tray.py"" --config ""{commonappdata}\KidSafe\tray\config.json"""; WorkingDir: "{app}"

[Code]
function RunScriptAt(Path, Extra: String; ShowMode: Integer): Integer;
var
  ExitCode: Integer;
  HiddenFlag: String;
begin
  Result := -1;
  HiddenFlag := '';
  if ShowMode = SW_HIDE then
    HiddenFlag := '-WindowStyle Hidden ';
  if Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    '-NoProfile -NonInteractive -STA ' + HiddenFlag + '-ExecutionPolicy Bypass -File "' + Path + '" ' + Extra,
    ExtractFileDir(Path), ShowMode, ewWaitUntilTerminated, ExitCode) then
    Result := ExitCode;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if WizardSilent then
    Result := 'Open KidSafe Setup interactively to choose the child account and enter the pairing code.'
  else if CompareText(ExpandConstant('{app}'), ExpandConstant('{autopf}\KidSafe')) <> 0 then
    Result := 'KidSafe must be installed in its protected Program Files folder.'
  else if DirExists(ExpandConstant('{commonappdata}\KidSafe')) or
    RegKeyExists(HKLM64, 'SYSTEM\CurrentControlSet\Services\KidSafe') then
    Result := 'An existing KidSafe installation or recovery folder was found. Remove it safely before installing.';
end;

function RunKidSafeScript(ScriptName, Extra: String; ShowMode: Integer): Boolean;
begin
  Result := RunScriptAt(ExpandConstant('{app}\agent\scripts\') + ScriptName, Extra, ShowMode) = 0;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    WizardForm.StatusLabel.Caption := 'Chọn tệp kết nối và nhập mã trong cửa sổ ghép đôi.';
    WizardForm.StatusLabel.Update;
    if not RunKidSafeScript('Pair-WindowsSetup.ps1', '', SW_HIDE) then
      RaiseException('KidSafe setup did not finish. Review the pairing message before trying again.');
  end;
end;

function InitializeUninstall(): Boolean;
begin
  Result := RunKidSafeScript('Uninstall-ChildLab.ps1', '-ChildLab -BundledRuntime', SW_HIDE);
  if not Result then
    MsgBox('KidSafe could not be removed safely. Its files have been kept for DNS and service recovery.', mbError, MB_OK);
end;
