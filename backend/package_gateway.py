"""Build a source-only Appwrite Python Function archive from an explicit allowlist."""
import io
import tarfile
from pathlib import Path

MODULES=("cloud","config","contact_fields","documents","live","mail","main","models","posting_apis","public_portal","schema")
PACKAGES={"appwrite","fastapi","pydantic","httpx","urllib3","certifi","lxml","pypdf","python-docx","reportlab",
          "python-multipart","cryptography","websockets"}


def package(destination):
    base=Path(__file__).resolve().parent
    destination.parent.mkdir(parents=True,exist_ok=True)
    pins=[line for line in (base/"requirements.txt").read_text().splitlines() if line.partition("==")[0] in PACKAGES]
    if len(pins)!=len(PACKAGES):
        raise ValueError("A gateway package is missing a version pin.")
    with tarfile.open(destination,"w:gz") as archive:
        for name in MODULES:
            archive.add(base/(name+".py"),arcname="backend/"+name+".py")
        archive.add(base/"function_entry.py",arcname="main.py")
        for name,data in (("requirements.txt",("\n".join(pins)+"\n").encode()),("backend/__init__.py",b"")):
            info=tarfile.TarInfo(name)
            info.size=len(data)
            archive.addfile(info,io.BytesIO(data))


if __name__=="__main__":
    target=Path("build/cloud-api.tar.gz")
    package(target)
    print(target.resolve())
