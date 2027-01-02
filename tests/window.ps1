# Abre beats.exe, prueba clics y teclas en su ventana (sin mover tu mouse), mide si sale sonido y guarda capturas.
# Uso: powershell -ExecutionPolicy Bypass -File tests\window.ps1 [carpeta de capturas]
param([string]$out = $env:TEMP, [string]$exe = (Join-Path $PSScriptRoot '..\beats.exe'))
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Runtime.InteropServices;
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class Enumerator {}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IEnum { int a(); int GetDefault(int flow, int role, out IDev d); }
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IDev { int Activate(ref Guid id, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
[Guid("C02216F6-8C67-4B5B-9D00-D008E73E0064"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMeter { int GetPeak(out float p); }
public class W {
 [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Ri,B; }
 [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r);
 [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
 [DllImport("user32.dll")] static extern uint GetDpiForWindow(IntPtr h);
 public static Bitmap Shot(IntPtr h, string f){ R r; GetWindowRect(h,out r); var b=new Bitmap(r.Ri-r.L,r.B-r.T); var g=Graphics.FromImage(b); var dc=g.GetHdc(); PrintWindow(h,dc,2); g.ReleaseHdc(dc); if(f!=null) b.Save(f); return b; }
 [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out R r);
 // x, y: punto de la pantalla de 256 x 240; a su izquierda va la columna de pestanas (48, x negativa).
 // La ventana entera (304 x 240) va centrada y ampliada hasta llenarla.
 public static void Click(IntPtr h, int x, int y){ R r; GetClientRect(h,out r); double k=Math.Min(r.Ri/304.0,r.B/240.0); int px=(int)((r.Ri-304*k)/2+(x+48+0.5)*k), py=(int)((r.B-240*k)/2+(y+0.5)*k); var l=(IntPtr)((py<<16)|px); PostMessage(h,0x200,IntPtr.Zero,l); System.Threading.Thread.Sleep(60); PostMessage(h,0x201,(IntPtr)1,l); System.Threading.Thread.Sleep(60); PostMessage(h,0x202,IntPtr.Zero,l); System.Threading.Thread.Sleep(250); }
 // clic en x, y y arrastra `dy` puntos (negativo: hacia arriba) sin soltar
 public static void Drag(IntPtr h, int x, int y, int dy){ R r; GetClientRect(h,out r); double k=Math.Min(r.Ri/304.0,r.B/240.0); int px=(int)((r.Ri-304*k)/2+(x+48+0.5)*k); Func<int,IntPtr> at=q=>(IntPtr)(((int)((r.B-240*k)/2+(q+0.5)*k)<<16)|px); PostMessage(h,0x200,IntPtr.Zero,at(y)); System.Threading.Thread.Sleep(60); PostMessage(h,0x201,(IntPtr)1,at(y)); System.Threading.Thread.Sleep(150); for(int i=1;i<=10;i++){ PostMessage(h,0x200,(IntPtr)1,at(y+dy*i/10)); System.Threading.Thread.Sleep(40); } PostMessage(h,0x202,IntPtr.Zero,at(y+dy)); System.Threading.Thread.Sleep(250); }
 public static void Key(IntPtr h, int vk){ PostMessage(h,0x100,(IntPtr)vk,(IntPtr)1); System.Threading.Thread.Sleep(60); PostMessage(h,0x101,(IntPtr)vk,(IntPtr)0xC0000001L); System.Threading.Thread.Sleep(250); }
 public static float Peak(int ms){ IDev d; object o; ((IEnum)new Enumerator()).GetDefault(0,0,out d); var id=typeof(IMeter).GUID; d.Activate(ref id,23,IntPtr.Zero,out o); float m=0,p; for(int t=0;t<ms;t+=20){ ((IMeter)o).GetPeak(out p); m=Math.Max(m,p); System.Threading.Thread.Sleep(20);} return m; }
}
'@
[void][W]::SetProcessDPIAware()
$quiet = [W]::Peak(600)
# que la prueba no toque tu guardado
$env:APPDATA = Join-Path $out 'beats_appdata'
Remove-Item -Recurse -Force $env:APPDATA -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $env:APPDATA | Out-Null
$p = Start-Process (Resolve-Path $exe).Path -PassThru
$null = $p.Handle
Start-Sleep -Seconds 2; $p.Refresh(); $h = $p.MainWindowHandle
[W]::Key($h, 0x5A); Start-Sleep -Milliseconds 1500      # saltea el splash
[void][W]::Shot($h, "$out\1_inicio.png")
[W]::Click($h, 76, 52)                         # SNAR paso 2: golpe
[W]::Key($h, 0x27); [W]::Key($h, 0x5A); [W]::Key($h, 0x58)     # derecha, Z y X: SNAR paso 3 con acento
[W]::Click($h, 28, 68)                         # silencia HATC
[W]::Click($h, 68, 180)                        # BASS paso 1: nota
[W]::Key($h, 0xBB); [W]::Key($h, 0xBB)         # BPM +2
[void][W]::Shot($h, "$out\2_editado.png")
[W]::Key($h, 0x09); [void][W]::Shot($h, "$out\2b_pagina2.png"); [W]::Key($h, 0x09)
# pestanas: con clic y con tecla
[W]::Click($h, -26, 102); [W]::Click($h, 40, 84); [W]::Click($h, 40, 84)      # DEM: elige GLASS HOUSE y confirma
[void][W]::Shot($h, "$out\4_dem.png")
[W]::Key($h, 0x51); [W]::Click($h, 40 + 24, 92)                               # Q: SNG; elige una posicion
[W]::Key($h, 0x58); [void][W]::Shot($h, "$out\5_sng.png")                    # X: patron siguiente
[W]::Key($h, 0x74); [W]::Click($h, 124, 52); [W]::Key($h, 0x28); [W]::Key($h, 0x5A)      # F5: MIX; volumen de SNAR, baja y silencia HATC
[W]::Key($h, 0x0D); Start-Sleep -Milliseconds 1500
[void][W]::Shot($h, "$out\6_mix.png"); [W]::Key($h, 0x0D)
[W]::Click($h, -26, 24); [void][W]::Shot($h, "$out\7_trk.png")                # TRK
[W]::Key($h, 0x70)                                                           # F1: SEQ
$before = [W]::Peak(600)
[W]::Key($h, 0x20)                             # espacio: play
$on = [W]::Peak(2500)
[void][W]::Shot($h, "$out\3_sonando.png")
$c0 = $p.TotalProcessorTime.TotalSeconds; Start-Sleep -Seconds 3; $p.Refresh(); $cpu = ($p.TotalProcessorTime.TotalSeconds - $c0) / 3 * 100
[W]::Key($h, 0x20); Start-Sleep -Milliseconds 500
$off = [W]::Peak(600)
"nivel de salida: antes de abrir {0:n3}, parado {1:n3}, sonando {2:n3}, parado otra vez {3:n3}" -f $quiet, $before, $on, $off
"CPU sonando: {0:n0}% de un nucleo, memoria {1:n0} MB" -f $cpu, ($p.WorkingSet64 / 1MB)
# OPTIONS (F10): skin GAME BOY, volumen, buffer y guardar un proyecto
[W]::Key($h, 0x79); [W]::Key($h, 0x28); [W]::Key($h, 0x28); [W]::Key($h, 0x5A)
1..5 | ForEach-Object { [W]::Key($h, 0x28) }; [W]::Key($h, 0x27)                # BUFFER: 20 ms
[W]::Key($h, 0x28); [W]::Key($h, 0x28); [W]::Key($h, 0x5A)                      # salta IDIOMA: ESTEREO encendido
[W]::Key($h, 0x28); [W]::Key($h, 0x5A); Start-Sleep -Milliseconds 1200           # SAVE AS NEW FILE
[void][W]::Shot($h, "$out\8_opciones.png")
"proyecto guardado: {0}" -f (Test-Path "$env:APPDATA\BottleBeats\projects\song1.btblood")
[W]::Key($h, 0x20); "nivel con buffer de 20 ms: {0:n3}" -f [W]::Peak(2000); [W]::Key($h, 0x20)
[W]::Click($h, -26, 141); [W]::Click($h, 60, 52); [void][W]::Shot($h, "$out\9_beats1.png")     # BEATS 1
# arrastre: el tempo de SNG sube 10 (40 puntos hacia arriba) y el volumen de OPTIONS baja
[W]::Key($h, 0x75); [W]::Key($h, 0x76); [void][W]::Shot($h, "$out\10_sng_antes.png")   # F7: SNG
[W]::Drag($h, 72, 35, -40); [void][W]::Shot($h, "$out\11_sng_arrastrado.png")
[W]::Click($h, -26, 231); [void][W]::Shot($h, "$out\12_about.png")           # ABOUT
[void]$p.CloseMainWindow()
if ($p.WaitForExit(4000)) { "cierre limpio, codigo $($p.ExitCode)" } else { 'NO CERRO'; $p.Kill() }
