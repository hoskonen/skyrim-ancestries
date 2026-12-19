"""Run: python tools/mods/test_modedit.py  (works on a throwaway copy in F:\\ClaudeTemp)."""
import os
import shutil
import sys

ROOT = r"F:\ClaudeTemp\modedit-test"
shutil.rmtree(ROOT, ignore_errors=True)
os.environ["MODEDIT_MODS"], os.environ["MODEDIT_BACKUPS"] = ROOT + r"\mods", ROOT + r"\backups"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modedit as m  # noqa: E402

m.running = lambda exe: False
d = os.path.join(m.MODS, "Foo [SKSE]")
os.makedirs(d + r"\sub")
META = '[General]\r\nmodid=5\r\ncomments=\r\nnotes="<p>\xe4</p>"\r\nurl=\r\nhasCustomURL=false\r\n\r\n[installedFiles]\r\nurl=x\r\nsize=0\r\n'
open(d + r"\meta.ini", "wb").write(META.encode())
open(d + r"\sub\a.txt", "w").write("one")
m.backup("foo [skse]")
open(d + r"\sub\a.txt", "w").write("two")
open(d + r"\new.txt", "w").write("x")
assert [k for k, _ in m.changes(m.newest("Foo [SKSE]"), d)] == ["added", "changed"]
m.restore("Foo [SKSE]")
assert open(d + r"\sub\a.txt").read() == "one" and not os.path.exists(d + r"\new.txt")
assert len(m.stamps("Foo [SKSE]")) == 2
assert m.set_meta("Foo [SKSE]", m.meta_values(None, "https://github.com/a/b"))
got = open(d + r"\meta.ini", "rb").read().decode()
assert got == META.replace("url=\r\nhasCustomURL=false", "url=https://github.com/a/b\r\nhasCustomURL=true"), got
assert not m.set_meta("Foo [SKSE]", m.meta_values(None, "https://github.com/c/d"))      # existing value kept
assert m.set_meta("Foo [SKSE]", m.meta_values('say "hi", ok', None))
assert 'comments="say \\"hi\\", ok"\r\n' in open(d + r"\meta.ini", "rb").read().decode()
for bad in ("..", r"a\b", "nope"):
    try:
        m.mod_dir(bad)
    except SystemExit:
        continue
    raise AssertionError(bad)
shutil.rmtree(ROOT)
print("all passed")
