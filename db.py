import struct
from bisect import bisect_right
from collections import OrderedDict
from os import path

from config import logger

MAX_SIZE = 256
int_fmt = struct.Struct("<i")


class DB:
    def __init__(self, name: str = "block0.bin", blck_sz: int = 3):
        self.db_file: str = name if name.endswith(".bin") else name + ".bin"
        self.block_sz: int = blck_sz
        self.table: OrderedDict[int, int] = OrderedDict()

    def write_to_db(self, key: int, value: str):
        size = len(value)
        if size > MAX_SIZE:
            logger.critical(f"value exceeded {MAX_SIZE} so skipped")
            return
        with open(self.db_file, "ab") as f:
            offset = f.tell()
            n = f.write(struct.pack("<i", key))
            encoded_value = value.encode("utf-8")
            prefix_len = len(encoded_value)
            n += f.write(struct.pack("<i", prefix_len))
            n += f.write(encoded_value)
            logger.info(f"wrote key {key} to log at offset {offset} bytes to file")
            logger.info(f"wrote {n} bytes to file")

    def get_from_db(self, key: int) -> tuple[int, str]:
        offset = code = 0
        value = ""
        keys = list(self.table.keys())
        pos = bisect_right(keys, key) - 1
        if pos == -1:
            return 1, value
        offset = list(self.table.values())[pos]
        with open(self.db_file, "rb") as f:
            _ = f.seek(offset)
            while True:
                # avoid EOF/Partial data errors
                raw_key = f.read(int_fmt.size)
                if len(raw_key) != int_fmt.size:
                    break
                row_key = int_fmt.unpack(raw_key)[0]
                val_len = struct.unpack("<i", f.read(int_fmt.size))[0]
                if row_key != key:
                    _ = f.seek(f.tell() + val_len)
                else:
                    value = f.read(val_len).decode("utf-8")
                    if value != "$del$":
                        code = 1
                    break
        return (code, value)

    def del_db(self, key: int):
        self.write_to_db(key, "$del$")

    def read_db(self):
        count = 0
        if not path.exists(self.db_file):
            logger.error(f"data repository {self.db_file} does not exist in the system")
            return
        with open(self.db_file, "rb") as f:
            while True:
                start = f.tell()
                raw = f.read(4)
                if len(raw) != 4:
                    return
                if count % self.block_sz == 0:
                    key = struct.unpack("<i", raw)[0]
                    self.table[key] = start
                val_len = struct.unpack("<i", f.read(4))[0]
                _ = f.seek(f.tell() + val_len)
                count += 1
