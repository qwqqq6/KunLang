"""Build and smoke-test the native Windows console distribution."""

import argparse
import platform
import runpy
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = runpy.run_path(str(ROOT / "kun.py"))["VERSION"]


def build(out: Path, work: Path) -> Path:
    if sys.platform != "win32" or platform.machine().upper() != "AMD64" or sys.maxsize < 2**32:
        raise SystemExit("Use 64-bit Python on Windows x64 to build this release.")
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    version_tuple = (*map(int, VERSION.split(".")), 0)
    version_file = work / "version.txt"
    version_file.write_text(
        f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={version_tuple}, prodvers={version_tuple}, fileType=1),
  kids=[StringFileInfo([StringTable('080404B0', [
    StringStruct('FileDescription', 'KunLang · 坤语言解释器'),
    StringStruct('ProductName', 'KunLang'),
    StringStruct('OriginalFilename', 'kun.exe'),
    StringStruct('FileVersion', '{VERSION}'),
    StringStruct('ProductVersion', '{VERSION}')
  ])]), VarFileInfo([VarStruct('Translation', [2052, 1200])])])""",
        encoding="utf-8",
    )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--onefile",
            "--console",
            "--noupx",
            "--noconfirm",
            "--log-level",
            "WARN",
            "--name",
            "kun",
            "--version-file",
            version_file,
            "--specpath",
            work,
            "--workpath",
            work,
            "--distpath",
            out,
            ROOT / "kun.py",
        ],
        cwd=ROOT,
        check=True,
    )
    exe = out / "kun.exe"
    for args, expected in [
        (["--version"], VERSION),
        (["-c", "唱(10)"], "5只2因"),
        ([str(ROOT / "examples/debut.kun")], "五票出道"),
    ]:
        result = subprocess.run(
            [exe, *args], capture_output=True, encoding="utf-8", timeout=45, check=False
        )
        if result.returncode or expected not in result.stdout:
            raise SystemExit(f"Smoke test failed: {args}: {result.stderr or result.stdout}")

    archive = out / f"KunLang-{VERSION}-windows-x64.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as package:
        package.write(exe, "kun.exe")
        for item in [ROOT / "docs/guide.md", *sorted((ROOT / "examples").glob("*.kun"))]:
            package.write(item, item.relative_to(ROOT))
        package.write(Path(sys.base_prefix) / "LICENSE.txt", "licenses/CPython.txt")
        package.writestr(
            "开始使用.txt",
            "\ufeff"
            + f"""坤语言 KunLang {VERSION} · Windows x64

双击 kun.exe 进入交互模式。输入 唱(10 == 两年半) 试试，输入 散场 退出。
在解压后的文件夹打开 PowerShell：
  .\\kun.exe --demo
  .\\kun.exe examples\\debut.kun
  .\\kun.exe examples\\demo.kun
  .\\kun.exe --help

中文手册：docs\\guide.md。请只运行可信的 .kun 文件。
包含未经修改的 CPython {platform.python_version()} 运行时组件，详见 licenses\\CPython.txt。
使用 PyInstaller 原版引导程序打包，未做数字签名。
""",
        )
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--work", type=Path, default=ROOT / "build/windows")
    args = parser.parse_args()
    print(build(args.out.resolve(), args.work.resolve()))
