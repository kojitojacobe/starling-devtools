"""Leitura segura de starmods (.star, um zip)."""
from __future__ import annotations

import stat
import zipfile
from pathlib import Path, PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic

MAX_FILE_SIZE = 64 * 1024 * 1024
MAX_TOTAL_SIZE = 256 * 1024 * 1024
EXEC_EXT = {"exe", "dll", "so", "dylib", "class", "jar", "com", "bat", "cmd", "ps1", "wasm"}
EXEC_MAGIC = (b"\x7fELF", b"\0asm", b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca")


def safe_zip_name(name: str) -> bool:
    if not name or "\\" in name or ":" in name or name.startswith("/"):
        return False
    path = PurePosixPath(name)
    return all(part not in ("", ".", "..") and not part.endswith((".", " ")) for part in path.parts)


def read_archive(path: Path) -> tuple[dict[str, bytes], list[Diagnostic]]:
    errors: list[Diagnostic] = []
    files: dict[str, bytes] = {}
    folded: dict[str, str] = {}
    try:
        with zipfile.ZipFile(path) as archive:
            infos = archive.infolist()
            total = sum(info.file_size for info in infos)
            if total > MAX_TOTAL_SIZE:
                return {}, [diagnostic(str(path), f"ZIP descompactado excede o limite de {MAX_TOTAL_SIZE // 1024 // 1024} MiB")]
            for info in infos:
                name = info.filename
                if info.is_dir():
                    continue
                if not safe_zip_name(name):
                    errors.append(diagnostic(name, "caminho inseguro dentro do ZIP")); continue
                if name in files:
                    errors.append(diagnostic(name, "arquivo duplicado no ZIP")); continue
                if name.casefold() in folded:
                    errors.append(diagnostic(name, f"colide por maiúsculas/minúsculas com '{folded[name.casefold()]}'")); continue
                mode = info.external_attr >> 16
                if stat.S_ISLNK(mode):
                    errors.append(diagnostic(name, "symlink não é permitido")); continue
                if mode & 0o111:
                    errors.append(diagnostic(name, "arquivo executável não é permitido no addon")); continue
                ext = name.rpartition(".")[2].lower() if "." in PurePosixPath(name).name else ""
                if ext in EXEC_EXT:
                    errors.append(diagnostic(name, "extensão de executável não é permitida")); continue
                if info.file_size > MAX_FILE_SIZE:
                    errors.append(diagnostic(name, "arquivo excede 64 MiB")); continue
                try:
                    content = archive.read(info)
                    if content.startswith(EXEC_MAGIC) or content.startswith(b"MZ") or (content.startswith(b"#!") and content[2:3] != b"["):
                        errors.append(diagnostic(name, "cabeçalho de executável não é permitido")); continue
                    files[name] = content
                    folded[name.casefold()] = name
                except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
                    errors.append(diagnostic(name, f"não foi possível ler do ZIP: {exc}"))
    except (OSError, zipfile.BadZipFile) as exc:
        errors.append(diagnostic(str(path), f"ZIP inválido: {exc}"))
    return files, errors
