from redblacktree import rbtree

from config import logger
from db import DB
from wal import WAL, Operation


class Controller:
    def __init__(self, wal_file: str, meta_file: str):
        self.tree: rbtree = rbtree()
        self.spare_tables: list[dict[int, int]] = []
        self.wal: WAL = WAL(wal_file, meta_file)
        self.db: list[DB] = []
        self.initialize_tree()
        self.initialize_db()
        self.tree_threshold: int = 4

    def initialize_tree(self):
        data = self.wal.read_wal()
        if data:
            for key, val in data:
                self.tree.insert(key, val)

    def initialize_db(self):
        curr_idx: int = 0
        while curr_idx <= self.wal.details["COMMIT_IDX"]:
            self.db.append(DB(f"block{curr_idx}.bin"))
            self.db[-1].read_db()
            curr_idx += 1

    def write_kv(self, oprt: Operation, key: int, val: str):
        if self.tree.depth() >= self.tree_threshold:
            self.flush(self.wal)
            self.tree = rbtree()
            self.db.append(DB(f"block{self.wal.details['COMMIT_IDX']}"))
        self.wal.write_wal(oprt, key, val)
        self.tree.insert(key, val)

    def flush(self, wal: WAL):
        for key, val in self.tree.inorder():
            self.db[-1].write_to_db(key, val)
        self.db[-1].read_db()
        wal.write_wal(Operation.COMMIT)

    def read_kv(self, key: int):
        if key in self.tree:
            return 1, self.tree[key]
        else:
            for i in range(len(self.db) - 2, -1, -1):
                logger.info(f"Looking for key:{key} in block{i}")
                d, val = self.db[i].get_from_db(key)
                # if d is not present returns 0 else 1(for present or deleted)
                if not d:
                    continue
                if val != "":
                    return 1, val
        return 0, ""
