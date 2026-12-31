"""Stages the installed Codice runtime and creates a VS Code VSIX using stdlib."""

import argparse
import json
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape


EXTENSION_ROOT = Path(__file__).resolve().parent.parent
RUNTIME_REQUIRED_DIRECTORIES = (
    "interprete",
    "librerias",
)
RUNTIME_OPTIONAL_DIRECTORIES = (
    "ejemplos",
    "manual",
    "assets",
    "plantillas",
)


def copy_runtime(source):
    source = source.resolve()
    executable = source / "codice"
    if not executable.is_file():
        executable = source / "codice.exe"
    if not executable.is_file():
        raise FileNotFoundError("No se encontró el intérprete: {}".format(executable))
    for name in RUNTIME_REQUIRED_DIRECTORIES:
        if not (source / name).is_dir():
            raise FileNotFoundError("No se encontró la carpeta: {}".format(source / name))

    target = EXTENSION_ROOT / "runtime"
    if target.is_symlink() or target.resolve().parent != EXTENSION_ROOT.resolve():
        raise ValueError("La carpeta runtime de destino no es segura.")
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    staging = Path(tempfile.mkdtemp(prefix=".runtime-stage-", dir=str(EXTENSION_ROOT)))
    backup = None
    try:
        shutil.copy2(str(executable), str(staging / executable.name))
        for name in RUNTIME_REQUIRED_DIRECTORIES + RUNTIME_OPTIONAL_DIRECTORIES:
            candidate = source / name
            if not candidate.is_dir() and name in RUNTIME_OPTIONAL_DIRECTORIES:
                candidate = target / name
            if not candidate.is_dir():
                if name in RUNTIME_REQUIRED_DIRECTORIES:
                    raise FileNotFoundError("No se encontró la carpeta: {}".format(source / name))
                continue
            shutil.copytree(str(candidate), str(staging / name), ignore=ignore)

        if target.exists():
            backup = Path(tempfile.mkdtemp(prefix=".runtime-backup-", dir=str(EXTENSION_ROOT)))
            backup.rmdir()
            target.rename(backup)
        try:
            staging.rename(target)
        except OSError:
            if backup is not None:
                backup.rename(target)
                backup = None
            raise
    finally:
        if staging.exists():
            shutil.rmtree(str(staging))
        if backup is not None and backup.exists():
            shutil.rmtree(str(backup))
    return target


def content_types_xml():
    return """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="vsixmanifest" ContentType="text/xml" />
  <Default Extension="json" ContentType="application/json" />
  <Default Extension="js" ContentType="application/javascript" />
  <Default Extension="md" ContentType="text/plain" />
  <Default Extension="txt" ContentType="text/plain" />
  <Default Extension="xml" ContentType="text/xml" />
  <Default Extension="svg" ContentType="image/svg+xml" />
  <Default Extension="png" ContentType="image/png" />
  <Default Extension="ico" ContentType="image/vnd.microsoft.icon" />
  <Default Extension="codice" ContentType="text/plain" />
  <Default Extension="py" ContentType="text/plain" />
  <Default Extension="pdf" ContentType="application/pdf" />
  <Default Extension="exe" ContentType="application/octet-stream" />
  <Override PartName="/extension.vsixmanifest" ContentType="text/xml" />
</Types>
"""


def vsix_manifest(package, publisher):
    identity = package["name"]
    display_name = escape(package["displayName"])
    description = escape(package["description"])
    engine = escape(package["engines"]["vscode"])
    version = package["version"]
    return """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="{identity}" Version="{version}" Publisher="{publisher}" />
    <DisplayName>{display_name}</DisplayName>
    <Description xml:space="preserve">{description}</Description>
    <Categories>Programming Languages,Snippets</Categories>
    <Tags>codice,códice,spanish,language,interpreter</Tags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{engine}" />
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code" Version="[1.80.0,)" />
  </Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" />
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" />
    <Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE" />
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/resources/codice-icon.png" />
  </Assets>
</PackageManifest>
""".format(
        identity=identity,
        version=version,
        publisher=publisher,
        display_name=display_name,
        description=description,
        engine=engine,
    )


def stage_extension(stage, runtime, publisher):
    extension_stage = stage / "extension"
    extension_stage.mkdir()
    excluded = {"runtime", "release", "scripts", "__pycache__"}
    for item in EXTENSION_ROOT.iterdir():
        if item.name in excluded:
            continue
        destination = extension_stage / item.name
        if item.is_dir():
            shutil.copytree(str(item), str(destination), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(str(item), str(destination))
    shutil.copytree(str(runtime), str(extension_stage / "runtime"))

    package_path = extension_stage / "package.json"
    package = json.loads(package_path.read_text(encoding="utf-8"))
    package["publisher"] = publisher
    package_path.write_text(
        json.dumps(package, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    (stage / "extension.vsixmanifest").write_text(
        vsix_manifest(package, publisher),
        encoding="utf-8",
    )
    (stage / "[Content_Types].xml").write_text(
        content_types_xml(),
        encoding="utf-8",
    )
    return package


def create_vsix(stage, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    with zipfile.ZipFile(
        str(output),
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for item in stage.rglob("*"):
            if item.is_file():
                archive.write(str(item), item.relative_to(stage).as_posix())


def main():
    parser = argparse.ArgumentParser(description="Empaqueta la extensión de Códice para VS Code.")
    default_runtime = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Codice")
    parser.add_argument("--runtime-source", default=default_runtime)
    parser.add_argument("--publisher-id", default="YasmanyCrdenasMorejn")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", args.publisher_id):
        parser.error("publisher-id solo puede contener letras, números y guiones.")

    runtime = copy_runtime(Path(args.runtime_source))
    package = json.loads((EXTENSION_ROOT / "package.json").read_text(encoding="utf-8"))
    output = EXTENSION_ROOT / "release" / "codice-lenguaje-{}.vsix".format(package["version"])
    with tempfile.TemporaryDirectory(prefix="codice-vsix-") as temp_dir:
        stage = Path(temp_dir)
        stage_extension(stage, runtime, args.publisher_id)
        create_vsix(stage, output)

    size_mib = output.stat().st_size / (1024 * 1024)
    print("VSIX generado: {}".format(output))
    print("Tamaño: {:.1f} MiB".format(size_mib))


if __name__ == "__main__":
    main()
