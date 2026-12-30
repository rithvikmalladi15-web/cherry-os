"""Find and clear space that is safe to clear: caches, thumbnails and the trash."""
import os
import shutil
from pathlib import Path

PLACES = (("Thumbnails", ".cache/thumbnails"), ("App caches", ".cache"),
          ("Trash", ".local/share/Trash"))


def size(folder):
    total = 0
    for root, _, names in os.walk(folder):
        for name in names:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


def clear(folder):
    """Remove what is inside, never following links, keeping the folder itself."""
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        return
    for item in folder.iterdir():
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item, ignore_errors=True)
        else:
            try:
                item.unlink()
            except OSError:
                pass


def human(count):
    for unit in ("B", "KB", "MB"):
        if count < 1000:
            return "%d %s" % (count, unit)
        count /= 1000
    return "%.1f GB" % count
