"""irPeppons look: black, purple and white. Called by rebrand.py with the src/AmericasLauncher folder.
A place that upstream changed is skipped with a warning, so a cosmetic change never stops a release."""
import colorsys, pathlib, re

DARK = {  # brush/colour key -> colour; a tuple is the two ends of a gradient
    'Surface.Window': ('#07040C', '#0E0618'), 'Surface.Sidebar': ('#0B0613', '#050308'),
    'Surface.Card': '#120A1E', 'Surface.CardAlt': '#170D26', 'Surface.Elevated': '#23143A', 'Surface.Inset': '#0D0716',
    'Surface.Hover': '#2C1A48', 'Surface.Selected': '#35205A', 'Surface.CardGlass': '#120A1E', 'Surface.Panel': '#120A1E',
    'Surface.InfoBox': '#150C24', 'Surface.Tile': '#170D26', 'Surface.Dialog': '#100919', 'Surface.Toast': '#1D1130',
    'Border.Subtle': '#2A1844', 'Border.Strong': '#3D2463', 'Border.Input': '#3D2463', 'Border.InputHover': '#6B3FB0',
    'Border.Card': '#2E1A4C', 'Border.InfoBox': '#3A2160', 'Border.Divider': '#24143B', 'Border.Selected': '#B45CFF',
    'Border.Dock': '#40B45CFF', 'Border.Toast': '#B45CFF',
    'Text.Primary': '#FFFFFF', 'Text.Secondary': '#DAD0E8', 'Text.Tertiary': '#A899BF', 'Text.Body': '#EFE9F7',
    'Text.BodyMuted': '#CFC3E0', 'Text.Muted': '#AFA1C5', 'Text.Link': '#C58CFF', 'Text.LinkSoft': '#C58CFF', 'Text.OnHero': '#FFFFFF',
    'Accent.Blue': '#8A2BE2', 'Accent.BlueHover': '#9D45F0', 'Accent.BluePressed': '#6F1FBD', 'Accent.BlueSoft': '#2D1450',
    'Accent.BlueFill': ('#9D45F0', '#7420CF'), 'Accent.Light': '#B45CFF', 'Accent.ProgressFill': ('#D9B3FF', '#8A2BE2'),
    'Accent.Hero': ('#9A35F0', '#6A1BC9'), 'Accent.Play': '#8A2BE2', 'Accent.Strong': '#2D1450',
    'Accent.Tonal': '#23143A', 'Accent.TonalBorder': '#4A2C78', 'Accent.Gold': '#D9B3FF', 'Accent.GoldSoft': '#33B45CFF',
    'Focus.Brush': '#D9B3FF', 'Selection.Brush': '#8A2BE2', 'Nav.Hover': '#1C1030', 'Toggle.TrackOff': '#3A2A52',
    'Item.Hover': '#23143A', 'Item.Selected': '#35205A', 'Scrollbar.Thumb': '#4A2C78', 'Scrollbar.ThumbHover': '#8A2BE2',
    'Badge.NvidiaText': '#FFFFFF', 'Badge.AmdText': '#B45CFF', 'Badge.NvidiaSurface': '#2A1844', 'Badge.AmdSurface': '#2A1844',
    'Badge.InfoSurface': '#2D1450', 'Badge.InfoText': '#E6CFFF', 'Tag.New.Surface': '#2D1450', 'Tag.New.Text': '#D9B3FF',
    'Accent.Red': '#8A2BE2', 'Accent.RedHover': '#9D45F0', 'Accent.RedPressed': '#6F1FBD',
    'Color.Info': '#C58CFF', 'Color.Idle': '#A899BF',
}
LIGHT = {
    'Accent.Hero': ('#8A2BE2', '#6A1BC9'), 'Accent.Play': '#7420CF', 'Text.OnHero': '#FFFFFF', 'Accent.Gold': '#7420CF',
    'Accent.Red': '#7420CF', 'Accent.RedHover': '#8A2BE2', 'Accent.RedPressed': '#5B16B0',
    'Badge.NvidiaText': '#1A0B2E', 'Badge.AmdText': '#7420CF',
}
HEX = re.compile(r'#([0-9A-Fa-f]{2})?([0-9A-Fa-f]{6})\b')


def purple(m, dark=True):
    """Blue and cyan become purple, greys get a purple tint. Status colours (red, green, yellow) stay."""
    a, rgb = m.group(1) or '', m.group(2)
    h, l, s = colorsys.rgb_to_hls(*(int(rgb[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    if l > .995 or l < .005: return m.group()
    if s < .22 or (l < .12 and s < .3):
        h, s = .745, max(s, .30 if l < .5 else .20)
        if dark and l < .3: l *= .72
    elif .47 < h < .72: h, s = .752, min(s, .82)
    else: return m.group()
    return '#' + a + ''.join('%02X' % round(v * 255) for v in colorsys.hls_to_rgb(h, l, s))


def apply(root, rd, wr):
    root = pathlib.Path(root)

    def edit(name, *subs):
        p = root / name; t, b = rd(p)
        crlf = '\r\n' in t; t = t.replace('\r\n', '\n')
        for s in subs:
            old = t
            t = s(t) if callable(s) else re.sub(s[0], s[1], t, count=s[2] if len(s) > 2 else 0, flags=re.S)
            if t == old: print('::warning::style: nothing to change in', name, '' if callable(s) else s[0][:70])
        wr(p, t.replace('\n', '\r\n') if crlf else t, b)

    def palette(keys, dark):
        def run(t):
            t = HEX.sub(lambda m: purple(m, dark), t)
            for k, v in keys.items():
                q = re.escape(k)
                if isinstance(v, tuple):
                    m = re.search(r'<LinearGradientBrush x:Key="%s".*?</LinearGradientBrush>' % q, t, re.S)
                    if m:
                        n = m.group().count('Color="'); i = iter(range(n))
                        new = re.sub(r'Color="[^"]*"', lambda _: 'Color="%s"' % (v[0] if next(i) < n / 2 else v[1]), m.group())
                        t = t.replace(m.group(), new); continue
                    v = v[0]
                t, n = re.subn(r'(<SolidColorBrush x:Key="%s" Color=")[^"]*' % q, r'\g<1>' + v, t)
                if not n: t, n = re.subn(r'(<Color x:Key="%s">)[^<]*' % q, r'\g<1>' + v, t)
                if not n: print('::warning::style: no colour', k)
            # the line under the title bar
            return re.sub(r'(<LinearGradientBrush x:Key="Surface.TopStripe".*?Color=")[^"]*(".*?Color=")[^"]*(".*?Color=")[^"]*',
                          r'\g<1>#5B16B0\2#E6CFFF\3#5B16B0', t, flags=re.S)
        return run

    nav = '<LinearGradientBrush x:Key="Nav.Checked" StartPoint="0,0" EndPoint="1,0"><GradientStop Color="%s" Offset="0"/><GradientStop Color="%s" Offset="1"/></LinearGradientBrush>'
    checked = r'<SolidColorBrush x:Key="Nav.Checked"[^>]*/>'
    edit('Themes/DarkColors.xaml', palette(DARK, True), (checked, nav % ('#8A2BE2', '#3B1470')))
    edit('Themes/LightColors.xaml', palette(LIGHT, False), (checked, nav % ('#D9BBFA', '#F0E4FD')))

    edit('Themes/ModernTheme.xaml',
         (r'(x:Key="Font.Display">)', r'\1Bahnschrift, '),
         (r'CornerRadius="8"', 'CornerRadius="12"'), (r'CornerRadius="(9|10)"', 'CornerRadius="14"'),
         # cards: rounder, with a thin purple outline
         (r'(<Style x:Key="SubPageCard" TargetType="Border">.*?)<Setter Property="BorderThickness" Value="0"/>(\s*)<Setter Property="CornerRadius" Value="12"/>',
          r'\1<Setter Property="BorderThickness" Value="1"/>\2<Setter Property="BorderBrush" Value="{DynamicResource Border.Card}"/>\2<Setter Property="CornerRadius" Value="18"/>'),
         # menu: taller rows, white marker on the purple selection
         (r'(<Style x:Key="NavRadioStyle".*?Property="Height" Value=")35', r'\g<1>38'),
         (r'(<Style x:Key="NavRadioStyle".*?TargetName="Indicator" Property="Background" Value=")\{DynamicResource Accent.Light\}', r'\1{DynamicResource Text.Primary}'),
         # mod tiles
         (r'(x:Key="Mod\.\w+"[^>]*><GradientStop Color=")[^"]*(" Offset="0"/><GradientStop Color=")[^"]*', r'\1#8A2BE2\2#1E0B38'))

    edit('MainWindow.xaml',
         (r'#5865F2|#7A5AF8', '#7420CF'), (r'#18E6A800', '#22B45CFF'), (r'#40E6A800', '#66B45CFF'),
         (r'#59F0C850', '#B45CFF'), (r'#40F0C850', '#55B45CFF'), (r'#(20|00)26BBFF', r'#\g<1>B45CFF'),
         (r'CornerRadius="14"', 'CornerRadius="18"'),
         # room for the longer Italian labels in Settings
         (r'<ColumnDefinition Width="208"/>(?=(?:(?!<ColumnDefinition Width="208"/>).)*?x:Name="SettingsRail")', '<ColumnDefinition Width="236"/>'),
         # bigger logo and name
         (r'(x:Name="SidebarLogo"[^>]*?)Width="28" Height="28"', r'\1Width="46" Height="46"'),
         (r'(x:Name="SidebarBrand" Grid.Row="0" MinHeight=")36', r'\g<1>56'),
         (r'(x:Name="SidebarBrandText".*?FontSize=")15(".*?FontWeight=")SemiBold', r'\g<1>21\2Bold', 1))

    edit('MainWindow.Sidebar.cs', (r'AddGlow\(0xFF, 0x4F, 0xA3', 'AddGlow(0xB4, 0x5C, 0xFF'), (r'AddGlow\(0x7C, 0x5C, 0xFF', 'AddGlow(0x6A, 0x1B, 0xC9'),
         (r'A\(0x24\), 0\)', 'A(0x48), 0)'), (r'A\(0x10\), 0\.45\)', 'A(0x20), 0.45)'))
    edit('WelcomeSetupWindow.xaml', (r'#C4212F', '#B45CFF'), (r'#8A3360', '#8A2BE2'), (r'#4A4F96', '#5B16B0'), (r'0B0B10', '07040C'))
    edit('MainWindow.Welcome.cs', (r'0xE0, 0x30, 0x3F', '0xD9, 0xB3, 0xFF'), (r'0x9B, 0x46, 0x80', '0x9A, 0x35, 0xF0'),
         (r'0x62, 0x69, 0xC0', '0x5B, 0x16, 0xB0'), (r'0x0B, 0x0B, 0x10', '0x07, 0x04, 0x0C'))

    # runner portraits: close crops of our own cover art, one subject per runner
    spots = [('Custom', 180, 215, 230), ('Custom2', 1080, 225, 330), ('Custom3', 1430, 170, 190), ('Darner', 1430, 170, 190), ('Sandbar', 1080, 225, 330),
             ('Vodka', 455, 235, 215), ('VodkaRdna', 655, 120, 225), ('CnfCommunity', 440, 735, 210), ('CnfAmd', 1430, 170, 190), ('Bogdy', 910, 790, 260),
             ('Lmb', 797, 440, 235), ('Tequila', 1510, 610, 190), ('FoxHound', 180, 215, 230), ('ReVictory', 1165, 485, 170), ('MiniXs', 1440, 640, 190),
             ('CnfOriginal', 455, 235, 215), ('CnfGimzzy', 797, 440, 235)]
    ids = '\n'.join(p.read_text('utf-8-sig') for p in (root / 'Models').glob('*.cs'))
    spots = [s for s in spots if re.search(r'const string %s\b' % s[0], ids)]
    edit('MainWindow.CoverArt.cs',
         (r'(\(double X, double Y, double Side\)\[\] Subjects =\s*\{).*?(\n    \};)', r'\1\n        ' + ', '.join('(%d, %d, %d)' % s[1:] for s in spots) + r',\2'),
         (r'(Known = new\(StringComparer.OrdinalIgnoreCase\)\s*\{).*?(\n    \};)', r'\1\n        ' + ', '.join('[RunnerIds.%s] = %d' % (s[0], i) for i, s in enumerate(spots)) + r',\2'))

    # The user's own pictures: an optional "grafica" folder beside the exe (cover.*, home.*, miniature.txt) wins over
    # the built-in art. It is never part of a release, so updates leave it alone.
    edit('MainWindow.Setup.cs',
         (r'(    private static System\.Windows\.Media\.Imaging\.BitmapImage\? ReadCoverArt\(\)\s*\{\n)', r'''    /// <summary>A picture from the "grafica" folder beside the launcher, or null.</summary>
    private static System.Windows.Media.Imaging.BitmapImage? ReadOwnArt(string name)
    {
        foreach (var ext in new[] { ".jpg", ".png" })
        {
            try
            {
                var file = Path.Combine(AppContext.BaseDirectory, "grafica", name + ext);
                if (!File.Exists(file)) continue;
                using var stream = File.OpenRead(file);
                var bmp = new System.Windows.Media.Imaging.BitmapImage();
                bmp.BeginInit();
                bmp.CacheOption = System.Windows.Media.Imaging.BitmapCacheOption.OnLoad;
                bmp.StreamSource = stream;
                bmp.EndInit();
                bmp.Freeze();
                return bmp;
            }
            catch (Exception) { /* unreadable: the built-in art is used */ }
        }
        return null;
    }

\1        if (ReadOwnArt("cover") is { } own) return own;
'''),
         (r'new System\.Windows\.Media\.ImageBrush\(new System\.Windows\.Media\.Imaging\.BitmapImage\(\s*new Uri\("pack://application:,,,/irPeppons;component/assets/background\.jpg"\)\)\)',
          'new System.Windows.Media.ImageBrush(ReadOwnArt("home") ?? new System.Windows.Media.Imaging.BitmapImage(\n            new Uri("pack://application:,,,/irPeppons;component/assets/background.jpg")))'))
    edit('MainWindow.CoverArt.cs',
         (r'(        var \(x, y, side\) = )(Subjects\[[^;]*);', r'\1Own.Value.TryGetValue(key, out var own) ? own : \2;'),
         (r'(    private static readonly Dictionary<string, ImageBrush> Cache)', r'''    // grafica\\\\miniature.txt: one "runner x y side" per line, in the same 1672x941 units
    private static readonly Lazy<Dictionary<string, (double, double, double)>> Own = new(() =>
    {
        var spots = new Dictionary<string, (double, double, double)>(StringComparer.OrdinalIgnoreCase);
        try
        {
            foreach (var line in System.IO.File.ReadLines(System.IO.Path.Combine(AppContext.BaseDirectory, "grafica", "miniature.txt")))
            {
                var p = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                if (p.Length == 4 && double.TryParse(p[1], CultureInfo.InvariantCulture, out var x)
                    && double.TryParse(p[2], CultureInfo.InvariantCulture, out var y)
                    && double.TryParse(p[3], CultureInfo.InvariantCulture, out var s) && s > 0) spots[p[0]] = (x, y, s);
            }
        }
        catch (Exception) { /* none */ }
        return spots;
    });

\1'''))
    # each runner uses its own portrait, not another runner's
    edit('Controls/LaunchGameCard.xaml.cs', (r', PortraitKey: RunnerIds\.\w+', ''))

    # sidebar footer: only our Discord (and Quit); no donation, GitHub or discussions buttons
    edit('MainWindow.xaml.cs', (r'https://discord\.(gg|com/invite)/\w+', 'https://discord.gg/pk4rFtXUr6'))
    edit('MainWindow.xaml',
         (r'<Button x:Name="(CoffeeButton|GithubPageButton|DiscussionsButton)"', r'<Button x:Name="\1" Visibility="Collapsed"'),
         (r'(x:Name="DiscordButton"[^>]*?Margin=")78,2,0,0', r'\g<1>0,2,0,0'),
         (r'through the questions and requests link in the bottom left\.', 'on our Discord.'))
    edit('MainWindow.Sidebar.cs',
         (r'collapsed \? 148 : 36', 'collapsed ? 76 : 36'),
         (r'(DiscordButton, collapsed \? new Thickness\(0, )76(, 0, 0\) : new Thickness\()78(, 2, 0, 0\))', r'\g<1>0\g<2>0\3'),
         (r'(QuitButton, collapsed \? new Thickness\(0, )112', r'\g<1>40'))
    edit('Services/Localizer.It.cs',
         (r'(Want a new language in the launcher\? Send your language request )through the questions and requests link in the bottom left\. \|\|\| [^\n]*',
          r'\1on our Discord. ||| Vuoi una nuova lingua nel launcher? Chiedila sul nostro Discord.'))
