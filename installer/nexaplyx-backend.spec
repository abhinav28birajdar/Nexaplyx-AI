from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

root = Path(SPECPATH).parent

a = Analysis(
    [str(root / "backend" / "main.py")],
    pathex=[str(root)],
    datas=collect_data_files("playwright") + collect_data_files("reportlab"),
    hiddenimports=collect_submodules("playwright") + [
        "keyring.backends.Windows", "uvicorn.logging", "uvicorn.loops.asyncio",
        "uvicorn.protocols.http.h11_impl", "uvicorn.lifespan.on"
    ],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="nexaplyx-backend", console=True, upx=False)
bundle = COLLECT(exe, a.binaries, a.datas, name="nexaplyx-backend", upx=False)
