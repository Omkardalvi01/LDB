import struct


def merge(file_a: str, file_b: str) -> list[tuple[int, str]]:
    # file_a is more recent than file_b
    a_data: list[tuple[int, str]] = read_data(file_a)
    b_data: list[tuple[int, str]] = read_data(file_b)
    a_idx = b_idx = 0
    records: list[tuple[int, str]] = []
    while True:
        if a_idx >= len(a_data) or b_idx >= len(b_data):
            break
        if a_data[a_idx] < b_data[b_idx]:
            records.append(a_data[a_idx])
            a_idx += 1
        elif a_data[a_idx] > b_data[b_idx]:
            records.append(b_data[b_idx])
            b_idx += 1
        else:
            if "$del$" != a_data[a_idx][1]:
                records.append(a_data[a_idx])
            a_idx += 1
            b_idx += 1

    while a_idx <= len(a_data):
        if "$del$" != a_data[a_idx][1]:
            records.append(a_data[a_idx])
        a_idx += 1

    while b_idx <= len(b_data):
        if "$del$" != b_data[b_idx][1]:
            records.append(b_data[b_idx])
        b_idx += 1
    return records


def read_data(file: str) -> list[tuple[int, str]]:
    data: list[tuple[int, str]] = []
    with open(file, "rb") as f:
        while True:
            raw_key = f.read(4)
            if len(raw_key) != 4:
                break
            key = struct.unpack("<i", raw_key)[0]
            val_len = struct.unpack("<i", f.read(4))[0]
            val = f.read(val_len).decode("utf-8")
            data.append((key, val))
    return data


def write_data(db_file: str, key: int, value: str):
    with open(db_file, "ab") as f:
        _ = f.write(struct.pack("<i", key))
        encoded_value = value.encode("utf-8")
        prefix_len = len(encoded_value)
        _ = f.write(struct.pack("<i", prefix_len))
        _ = f.write(encoded_value)


def compaction(file_a: str, file_b: str, out_file: str):
    merged_data = merge(file_a, file_b)
    for record in merged_data:
        write_data(out_file, record[0], record[1])
