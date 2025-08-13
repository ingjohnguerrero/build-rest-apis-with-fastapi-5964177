from dataclasses import dataclass
from datetime import datetime
from threading import Lock
from uuid import uuid4


@dataclass
class VM:
    cpu_count: int
    mem_size_gb: int
    image: str 


_lock = Lock()
_records = {}


def insert(vm: VM):
    """Insert a sale into the database."""
    key = uuid4().hex
    with _lock:
        _records[key] = vm
    return key


def get(key) -> VM:
    """Get a sale from the database."""
    with _lock:
        return _records.get(key)
