"""Read tiny original-image samples with bounded HTTP ranges, never full archives."""

import hashlib
import io
import time
import urllib.request
from collections import OrderedDict
from pathlib import Path


class RangeReader(io.RawIOBase):
    """Seekable, ETag-pinned remote file with a strict transfer budget."""

    def __init__(self, url, budget=32 * 1024**2, cache_dir=None):
        self.url, self.budget, self.transferred, self.position = url, budget, 0, 0
        self.cache = OrderedDict()
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r:
            self.size, self.etag = int(r.headers["Content-Length"]), r.headers.get("ETag")
        if not self.etag:
            raise ValueError("Remote archive lacks ETag")
        self.disk_cache = None
        if cache_dir is not None:
            key = hashlib.sha256(f"{url}:{self.etag}".encode()).hexdigest()
            self.disk_cache = Path(cache_dir) / key
            self.disk_cache.mkdir(parents=True, exist_ok=True)

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + (0 if whence == 0 else self.position if whence == 1 else self.size)
        if not 0 <= self.position <= self.size:
            raise ValueError("Invalid remote seek")
        return self.position

    def read(self, size=-1):
        size = self.size - self.position if size < 0 else min(size, self.size - self.position)
        if not size:
            return b""
        if size > 16 * 1024**2:
            raise ValueError("Remote ZIP transfer budget exceeded")
        result = []
        while size:
            block = self.position // (2 * 1024**2) * (2 * 1024**2)
            if block not in self.cache:
                end = min(block + 2 * 1024**2, self.size) - 1
                self.cache[block] = self._range(block, end)
                if len(self.cache) > 4:
                    self.cache.popitem(last=False)
            self.cache.move_to_end(block)
            offset = self.position - block
            payload = self.cache[block][offset : offset + size]
            result.append(payload)
            self.position += len(payload)
            size -= len(payload)
        return b"".join(result)

    def _range(self, start, end):
        size = end - start + 1
        cache_path = self.disk_cache / f"{start}-{end}.bin" if self.disk_cache else None
        if cache_path is not None and cache_path.exists():
            payload = cache_path.read_bytes()
            if len(payload) != size:
                raise ValueError("Cached remote block has invalid size; preserve and inspect")
            return payload
        if self.transferred + size > self.budget:
            raise ValueError("Remote ZIP transfer budget exceeded")
        request = urllib.request.Request(
            self.url, headers={"Range": f"bytes={start}-{end}", "If-Range": self.etag}
        )
        for attempt in range(5):
            try:
                with urllib.request.urlopen(request, timeout=90) as response:
                    if (
                        response.status != 206
                        or response.headers.get("ETag") != self.etag
                        or response.headers.get("Content-Range")
                        != f"bytes {start}-{end}/{self.size}"
                    ):
                        raise ValueError("Range/ETag mismatch; full archive download refused")
                    self.transferred += size
                    payload = response.read(size + 1)
                if len(payload) != size:
                    raise OSError("Incomplete remote range")
                if cache_path is not None:
                    temporary = cache_path.with_suffix(".tmp")
                    temporary.write_bytes(payload)
                    temporary.replace(cache_path)
                return payload
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2**attempt)
