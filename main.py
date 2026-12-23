import logging
import sys

from controller import Controller
from wal import Operation

logging.basicConfig(
    filename="db.log",
    encoding="utf-8",
    filemode="a",
    format="{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
    level=logging.DEBUG,
)

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    cont = Controller(wal_file="wal.bin", meta_file="meta.txt")
    while True:
        command = input()
        commands = command.split(" ")
        # print(commands)
        if commands[0].lower() == "get":
            ok, val = cont.read_kv(int(commands[1]))
            if ok == -1:
                logger.info("No value was stored for this key")
            else:
                print(f"{val}")
        if commands[0].lower() == "set":
            key = int(commands[1])
            value = "".join(commands[2:])
            cont.write_kv(Operation.INSERT, key=key, val=value)
        if commands[0].lower() == "del":
            key = int(commands[1])
            cont.write_kv(Operation.DELETE, key, "$del$")
        if commands[0].lower() == "exit":
            sys.exit(0)
