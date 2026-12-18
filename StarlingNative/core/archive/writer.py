"""Empacotamento determinístico dos arquivos compilados em `.smod`."""
from __future__ import annotations

import zipfile
from pathlib import Path

from ..diagnostics import CompileError
from ..validation.common import diagnostic

FIXED_ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def write_smod(package: dict[str, bytes], output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(package.items()):
            info = zipfile.ZipInfo(name, FIXED_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    with zipfile.ZipFile(tmp) as archive:
        if archive.testzip() is not None:
            tmp.unlink(missing_ok=True)
            raise CompileError([diagnostic(str(output), "erro ao reler o .smod recém-gerado")])
    tmp.replace(output)
    return output
