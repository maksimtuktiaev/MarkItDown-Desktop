"""Run on the target operating system after installing requirements.txt."""

from importlib.metadata import distributions
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

from create_icon import main as create_icon


ROOT = Path(__file__).resolve().parent
NAME = "MarkItDown Desktop"
SLUG = "markitdown-desktop"
VERSION = "1.0.1"
WIX_EXTENSION = "WixToolset.BootstrapperApplications.wixext/6.0.2"


def run(*args):
    subprocess.run([str(arg) for arg in args], cwd=ROOT, check=True)


def smoke_test(executable):
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "self-test.txt"
        run(executable, "--self-test", report)
        if report.read_text(encoding="utf-8") != "OK":
            raise RuntimeError("Packaged conversion failed.")


def package_windows(release, bundle):
    smoke_test(bundle / (NAME + ".exe"))
    product = release / f"{SLUG}-{VERSION}-windows-x64.msi"
    run(os.environ.get("WIX_EXE", "wix"), "build", "Installer.wxs", "-arch", "x64",
        "-pdbtype", "none", "-out", product)
    certificate = os.environ.get("WINDOWS_CERT_SHA1")
    if certificate:
        sign_windows(product, certificate)
    setup = release / f"{SLUG}-{VERSION}-windows-x64-setup.exe"
    wix = os.environ.get("WIX_EXE", "wix")
    run(wix, "extension", "add", "-g", WIX_EXTENSION)
    run(wix, "build", "Setup.wxs", "-arch", "x64", "-ext", WIX_EXTENSION.split("/")[0],
        "-pdbtype", "none", "-out", setup)
    if certificate:
        engine = release / "burn-engine.exe"
        run(wix, "burn", "detach", setup, "-engine", engine)
        sign_windows(engine, certificate)
        run(wix, "burn", "reattach", setup, "-engine", engine, "-o", setup)
        engine.unlink()
        sign_windows(setup, certificate)


def sign_windows(path, certificate):
    run("signtool", "sign", "/sha1", certificate, "/fd", "SHA256", "/tr",
        "http://timestamp.digicert.com", "/td", "SHA256", path)
    run("signtool", "verify", "/pa", path)


def copy_license_notices(bundle):
    notices = bundle / "Licenses"
    for distribution in distributions():
        for entry in distribution.files or ():
            if not any(folder.endswith(".dist-info") for folder in entry.parts[:-1]):
                continue
            if "licenses" not in entry.parts and not entry.name.upper().startswith(("LICENSE", "NOTICE", "COPYING")):
                continue
            source = Path(distribution.locate_file(entry))
            if source.is_file():
                destination = notices / Path(*entry.parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if python_license.is_file():
        notices.mkdir(exist_ok=True)
        shutil.copy2(python_license, notices / "Python-LICENSE.txt")


def build_windows(dist):
    backend = "MarkItDown Backend"
    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--console",
        "--name", backend, "--collect-all", "magika", "--collect-all", "markitdown",
        "--copy-metadata", "markitdown", "windows_backend.py")
    bundle = dist / NAME
    if bundle.exists():
        shutil.rmtree(bundle)
    bundle.mkdir()
    shutil.move(dist / backend, bundle / "backend")
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    run(compiler, "/nologo", "/target:winexe", "/optimize+", "/codepage:65001",
        "/reference:System.Windows.Forms.dll", "/reference:System.Drawing.dll",
        "/win32icon:MarkItDown.ico", f"/out:{bundle / (NAME + '.exe')}", "MarkItDownDesktop.cs")
    copy_license_notices(bundle)


def package_macos(release, dist):
    app = dist / (NAME + ".app")
    smoke_test(app / "Contents/MacOS" / NAME)
    developer = os.environ.get("APPLE_SIGN_IDENTITY")
    notary = os.environ.get("APPLE_NOTARY_PROFILE")
    if bool(developer) != bool(notary):
        raise RuntimeError("Both APPLE_SIGN_IDENTITY and APPLE_NOTARY_PROFILE are required for distribution signing.")
    if developer:
        run("codesign", "--verify", "--deep", "--strict", app)
    with tempfile.TemporaryDirectory() as directory:
        image_root = Path(directory)
        run("ditto", app, image_root / app.name)
        (image_root / "Applications").symlink_to("/Applications")
        image = release / f"{SLUG}-{VERSION}-macos-{platform.machine()}.dmg"
        image.unlink(missing_ok=True)
        run("hdiutil", "create", "-volname", NAME, "-srcfolder", image_root, "-format", "UDZO", image)
    if developer:
        run("codesign", "--force", "--timestamp", "--sign", developer, image)
        run("xcrun", "notarytool", "submit", image, "--keychain-profile", notary, "--wait")
        run("xcrun", "stapler", "staple", image)
        run("xcrun", "stapler", "validate", image)


def package_linux(release, bundle):
    smoke_test(bundle / NAME)
    with tempfile.TemporaryDirectory() as directory:
        stage = Path(directory)
        shutil.copytree(bundle, stage / "opt" / SLUG, symlinks=True)
        metadata = stage / "DEBIAN"
        metadata.mkdir()
        (metadata / "control").write_text(
            f"Package: {SLUG}\nVersion: {VERSION}\nSection: utils\nPriority: optional\n"
            "Architecture: amd64\nMaintainer: MarkItDown Desktop\n"
            "Depends: libc6 (>= 2.35), libx11-6, libxext6, libxft2, libxrender1, libfontconfig1, xdg-utils, libglib2.0-bin\n"
            "Description: Convert local documents to Markdown\n", encoding="utf-8")
        menu = stage / "usr/share/applications"
        menu.mkdir(parents=True)
        (menu / (SLUG + ".desktop")).write_text(
            "[Desktop Entry]\nType=Application\nName=MarkItDown Desktop\n"
            f'Exec="/opt/{SLUG}/{NAME}"\nIcon={SLUG}\nTerminal=false\nCategories=Utility;\n',
            encoding="utf-8")
        icon_dir = stage / "usr/share/icons/hicolor/256x256/apps"
        icon_dir.mkdir(parents=True)
        shutil.copy2(ROOT / "MarkItDown.png", icon_dir / (SLUG + ".png"))
        run("dpkg-deb", "--root-owner-group", "--build", stage,
            release / f"{SLUG}_{VERSION}_amd64.deb")


def main():
    if sys.platform in {"win32", "linux"} and platform.machine().lower() not in {"amd64", "x86_64"}:
        raise RuntimeError("Windows and Linux builds currently target x64.")
    create_icon()
    release = ROOT / "release"
    release.mkdir(exist_ok=True)
    dist = ROOT / "dist"
    if sys.platform == "win32":
        build_windows(dist)
        package_windows(release, dist / NAME)
        return
    icon = {"win32": "MarkItDown.ico", "darwin": "MarkItDown.icns"}.get(sys.platform, "MarkItDown.png")
    signing = os.environ.get("APPLE_SIGN_IDENTITY") if sys.platform == "darwin" else None
    options = ["--codesign-identity", signing, "--osx-entitlements-file", "macos-entitlements.plist"] if signing else []
    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed",
        "--name", NAME, "--icon", icon, "--osx-bundle-identifier", "local.markitdown.desktop",
        "--add-data", "MarkItDown.png:.", "--collect-all", "tkinterdnd2",
        "--collect-all", "magika", "--collect-all", "markitdown", "--copy-metadata", "markitdown",
        *options, "app.py")
    if sys.platform == "darwin":
        package_macos(release, dist)
    elif sys.platform == "linux":
        package_linux(release, dist / NAME)


if __name__ == "__main__":
    main()
