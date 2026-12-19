# fps — what the SKSE plugins cost

1. `python tools/fps/skse_scan.py` lists the enabled plugins that look like they
   work on every frame (main loop, Present and update hooks, graphics imports,
   hook names in PDBs). It shows where a plugin can cost time, not how much.
   Graphics imports and hook addresses can also come from a shared library that
   the plugin never uses.
2. `fps_profile.ps1` measures it. Run it from an **administrator** PowerShell
   while standing at a spot with low FPS:

   ```powershell
   powershell -ExecutionPolicy Bypass -File tools\fps\fps_profile.ps1 -Name whiterun
   ```

   After 10 seconds it records 30 seconds of CPU samples with Windows
   Performance Recorder, then prints the report.
3. `python tools/fps/fps_report.py <file.etl>` prints the report again: CPU time
   per DLL on the main thread (`self`, `caused` and `incl`; see the top of the
   script) and on other threads.

Recordings go to `F:\ClaudeTemp\skse_fps`. Only CPU time is measured. ENB,
Community Shaders and plugins that draw extra objects also cost graphics card
time; test those by switching them off at the same spot. Skyrim Performance
Solution writes the FPS once a minute to `SPS.log`, which makes comparing easy.
