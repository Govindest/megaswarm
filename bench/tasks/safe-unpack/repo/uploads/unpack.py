"""Unpack archives uploaded by customers."""


class BadArchive(Exception):
    """The archive is damaged or breaks a rule. Nothing was extracted."""


def unpack(archive, dest, *, max_files=1000, max_bytes=50_000_000):
    """Extract a .zip, .tar, .tar.gz or .tgz (detected by content, not by name) into dest.

    Returns the sorted list of extracted files as relative paths with "/".
    dest is created if missing and may already hold files. Only regular files and
    directories are extracted. The archive is rejected with BadArchive if any entry would
    land outside dest (also through links that already exist in dest), is a link or
    special file, would overwrite an existing file, or appears twice. Limits apply to the
    data actually written, not to the sizes the archive claims.
    If anything is rejected or fails, dest is left exactly as it was before the call.
    Extracted files never get setuid, setgid or sticky bits.
    """
    raise NotImplementedError
