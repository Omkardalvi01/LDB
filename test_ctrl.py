from controller import Controller
from wal import Operation

controller = Controller(wal_file="wal.bin", meta_file="meta.txt")
controller.write_kv(Operation.INSERT, 1, "value_1")
controller.write_kv(Operation.INSERT, 2, "value_2")

controller.write_kv(Operation.INSERT, 3, "value_3")
controller.write_kv(Operation.INSERT, 4, "value_4")
_, val = controller.read_kv(1)
print(val)
controller.write_kv(Operation.INSERT, 5, "value_5")

_, val = controller.read_kv(5)
print(val)

controller.write_kv(Operation.INSERT, 6, "value_6")
controller.write_kv(Operation.INSERT, 7, "value_7")

_, val = controller.read_kv(4)
print(val)

print([x.db_file for x in controller.db])
print([x for x in controller.tree.inorder()])
print(controller.db[-2].table)  # should be spare dict
