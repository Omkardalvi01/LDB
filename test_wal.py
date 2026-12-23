from wal import WAL, Operation

wal = WAL()
wal.read_meta()
print(wal.details)

wal.write_wal(Operation.INSERT, 10, "value_10")
wal.write_wal(Operation.INSERT, 12, "value_12")
print(wal.read_wal())
wal.write_wal(Operation.COMMIT)
print(wal.details)

wal.write_wal(Operation.INSERT, 9, "value_9")
wal.write_wal(Operation.INSERT, 28, "value_28")
print(wal.read_wal())
wal.write_wal(Operation.COMMIT)
print(wal.details)
