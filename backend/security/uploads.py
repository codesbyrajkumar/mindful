import hashlib
import io
import zipfile
from pathlib import Path

from backend.config import get_settings

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}


class UploadValidationError(ValueError):
    pass


def validate_upload(
    filename: str,
    content: bytes,
) -> tuple[str, str]:
    if not filename:
        raise UploadValidationError("Filename is required")

    if "/" in filename or "\\" in filename or "\x00" in filename:
        raise UploadValidationError("Invalid filename")

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise UploadValidationError("Unsupported file type")

    if not content:
        raise UploadValidationError("Empty file")

    max_size = get_settings().max_upload_mb * 1024 * 1024

    if len(content) > max_size:
        raise UploadValidationError("File size limit exceeded")

    if extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise UploadValidationError("Invalid PDF signature")

    elif extension == ".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                entries = archive.infolist()
                names = set(archive.namelist())

                required = {
                    "[Content_Types].xml",
                    "word/document.xml",
                }

                if not required.issubset(names):
                    raise UploadValidationError("Invalid DOCX structure")

                if len(entries) > 2000:
                    raise UploadValidationError("Too many archive entries")

                total_size = sum(entry.file_size for entry in entries)

                if total_size > 50 * 1024 * 1024:
                    raise UploadValidationError("Archive expansion limit exceeded")

                if any(entry.flag_bits & 1 for entry in entries):
                    raise UploadValidationError("Encrypted archives are unsupported")

        except zipfile.BadZipFile as exc:
            raise UploadValidationError("Invalid DOCX file") from exc

    elif extension in {".txt", ".csv"}:
        if b"\x00" in content:
            raise UploadValidationError("Binary content detected")

        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise UploadValidationError("Only UTF-8 text files are supported") from exc

    file_hash = hashlib.sha256(content).hexdigest()

    return extension, file_hash
