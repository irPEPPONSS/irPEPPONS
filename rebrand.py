import re,sys,pathlib
# usage: rebrand.py <src/AmericasLauncher folder> <owner/repo that publishes the irPeppons releases>
root=pathlib.Path(sys.argv[1]); repo=sys.argv[2]
assert re.fullmatch(r'[\w.-]+/[\w.-]+',repo)
def rd(p): return p.read_bytes().decode('utf-8-sig'), p.read_bytes()[:3]==b'\xef\xbb\xbf'
def wr(p,t,b): p.write_bytes((b'\xef\xbb\xbf' if b else b'')+t.encode())
n=0
for p in root.rglob('*'):
    if p.suffix not in('.cs','.xaml'): continue
    t,b=rd(p); o=t
    t=re.sub(r'Americas Launcher','irPeppons',t)
    # message box titles, asset URIs, log file name, prose
    t=t.replace('"AmericasLauncher", MessageBox','"irPeppons", MessageBox').replace('"AmericasLauncher", choices','"irPeppons", choices')
    t=re.sub(r'("AmericasLauncher",)(\s*\n\s*MessageBox)',r'"irPeppons",\2',t)
    t=t.replace(',,,/AmericasLauncher;component',',,,/irPeppons;component')
    t=t.replace('$"AmericasLauncher-{DateTime','$"irPeppons-{DateTime')
    if p.name.startswith('Localizer.') or p.suffix=='.xaml' or p.name=='MainWindow.WorldSmith.cs':
        t=re.sub(r'(?<![/\w.:"])AmericasLauncher(?![\w;])(?!\.(Services|Controls|Models|MainWindow))',lambda m: m.group() if re.search(r'(namespace|using)\s$',t[max(0,m.start()-12):m.start()]) else 'irPeppons',t)
    t=t.replace('Americas-Launcher-Status','irPeppons-Status')
    if t!=o: wr(p,t,b); n+=1
def sub(f,a,c):
    p=root/f; t,b=rd(p); nl='\r\n' if '\r\n' in t else '\n'
    a=a.replace('\n',nl); c=c.replace('\n',nl)
    assert t.count(a)==1,(f,a,t.count(a)); wr(p,t.replace(a,c),b)
sub('AmericasLauncher.csproj','<AssemblyName>AmericasLauncher</AssemblyName>','''<AssemblyName>irPeppons</AssemblyName>
    <Product>irPeppons</Product>
    <Company>irPeppons</Company>
    <AssemblyTitle>irPeppons</AssemblyTitle>
    <Copyright>Based on AmericasLauncher by isaac-btw and contributors (GPL-3.0)</Copyright>''')
sub('Services/GamePaths.cs','{ "AmericasLauncher.exe",','{ "irPeppons.exe", "AmericasLauncher.exe",')
U='Services/LauncherUpdateService.cs'
sub(U,'ExeName = "AmericasLauncher.exe"','ExeName = "irPeppons.exe"')
# Auto Update is always on. Only an irPeppons zip is ever installed, never the original's.
sub(U,'if (!name.EndsWith(".zip", StringComparison.OrdinalIgnoreCase)','if (!name.StartsWith("irPeppons", StringComparison.OrdinalIgnoreCase) || !name.EndsWith(".zip", StringComparison.OrdinalIgnoreCase)')
sub(U,'/AmericasLauncher-{escapedTag}-win-x64.zip";','/irPeppons-{escapedTag}-win-x64.zip";')
M='MainWindow.xaml.cs'
sub(M,'AutoUpdateToggle.IsChecked = _config.AutoUpdate;','AutoUpdateToggle.IsChecked = true;   // irPeppons: always on, the setting in config.json is left alone')
sub(M,'AutoUpdateToggle.Content = _config.AutoUpdate ? "Auto Update: ON" : "Auto Update: OFF";','AutoUpdateToggle.Content = "Auto Update: ON";')
sub(M,'LauncherUpdateService.CurrentVersionString, _config.AutoUpdate))','LauncherUpdateService.CurrentVersionString, true))')
sub(M,'if (_config.AutoUpdate && res.IsUpdateAvailable','if (res.IsUpdateAvailable')
sub(M,'found, but its download is not ready yet.";','found, but there is no irPeppons version of it yet.";')
t,b=rd(root/M)
t2=re.sub(r'(private void AutoUpdate_Changed\(object sender, RoutedEventArgs e\)\s*\{).*?\n(    \})',r'\1 /* always on */\n\2',t,flags=re.S)
assert t2!=t; wr(root/M,t2,b)
sub('MainWindow.xaml','x:Name="AutoUpdateToggle" Style="{StaticResource SettingsSwitchRow}" Tag="&#xE777;" Content="Auto Update: OFF" IsChecked="False"','x:Name="AutoUpdateToggle" IsEnabled="False" Style="{StaticResource SettingsSwitchRow}" Tag="&#xE777;" Content="Auto Update: ON" IsChecked="True"')
sub(U,'Repo = "isaac-btw/AmericasLauncher"','Repo = "'+repo+'"')
# the mirror only has the original's releases
sub(U,'when (UsesMirror(ex) &&','when (repoHasMirror && UsesMirror(ex) &&')
sub(U,'    private const string ExeName','    private static readonly bool repoHasMirror = false;\n    private const string ExeName')
# the irPeppons logo and icon, beside this script
here=pathlib.Path(__file__).resolve().parent/'assets'
for a,b in(('logo.png','logo.png'),('logo.ico','americas-logo.ico'),('background.jpg','background.jpg')):
    assert (root/'assets'/b).is_file(),b
    (root/'assets'/b).write_bytes((here/a).read_bytes())
# release notes shown in the launcher: the name only, links stay valid
for p in (root.parent.parent/'release-notes').glob('*.md'):
    t,b=rd(p); o=t
    t=re.sub(r'Americas Launcher|(?<![/\w.-])AmericasLauncher(?![\w-])','irPeppons',t)
    if t!=o: wr(p,t,b)
# cover art (runner banners, and the runner portraits that are cut from it)
covers=root/'assets'/'covers'; covers.mkdir(exist_ok=True)
for p in covers.glob('cover.*'): p.unlink()
(covers/'cover.png').write_bytes((here/'cover.png').read_bytes())
sys.path.insert(0,str(here.parent)); import style; style.apply(root,rd,wr)
print(n,'files')
