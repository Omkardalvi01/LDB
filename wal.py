import os
import struct
from enum import Enum
from os import path


class Operation(Enum):
    COMMIT = 1
    INSERT = 2
    DELETE = 3


class WAL:
    def __init__(self, wal_file: str = "wal.bin", meta_file: str = "meta.txt"):
        self.allowed_meta_fields: set[str] = set(
            {"LAST UPDATED", "COMMIT_IDX", "COMMIT_OFFSET"}
        )
        self.details: dict[str, int] = {}
        self.wal_file: str = (
            wal_file if wal_file.endswith(".bin") else wal_file + ".bin"
        )
        self.meta_file: str = (
            meta_file if meta_file.endswith(".txt") else meta_file + ".txt"
        )
        self.initialize()

    def write_wal(
        self, op: Operation, key: int | None = None, value: str | None = None
    ):
        with open("wal.bin", "ab") as f:
            if op == Operation.COMMIT:
                offset = f.tell()
                self.details["COMMIT_OFFSET"] = offset
                self.details["COMMIT_IDX"] = self.details["COMMIT_IDX"] + 1
                self.write_meta()
            else:
                if key is None or value is None:
                    raise ValueError("INSERT/DELETE requires key and value")
                _ = f.write(struct.pack("<i", key))
                uval = value.encode("utf-8")
                _ = f.write(struct.pack("<i", len(uval)))
                _ = f.write(uval)

    def read_wal(self) -> list[tuple[int, str]]:
        data = {}
        with open("wal.bin", "rb") as f:
            _ = f.seek(self.details["COMMIT_OFFSET"])
            while True:
                start = f.read(4)
                if len(start) < 4:
                    break
                key = struct.unpack("<i", start)[0]
                val_sz = struct.unpack("<i", f.read(4))[0]
                val = f.read(val_sz).decode("utf-8")
                if val == "$del$":
                    del data[key]
                else:
                    data[key] = val
        return [(k, v) for k, v in data.items()]

    def read_meta(self):
        # serperator is -
        with open(self.meta_file, "r") as f:
            content = f.readlines()
            for record in content:
                data = record.split("-")
                self.details[data[0]] = int(data[1])

    def write_meta(self):
        with open(self.meta_file, "w") as f:
            f.writelines(
                [f"{field}-{value}\n" for field, value in self.details.items()]
            )

    def initialize(self):
        if not path.exists(self.meta_file):
            with open(self.meta_file, "w") as f:
                content = "COMMIT_IDX-0\nCOMMIT_OFFSET-0"
                _ = f.write(content)
        self.read_meta()  # initializes details
        if not path.exists(self.wal_file):
            with open(self.wal_file, "wb") as f:
                pass
