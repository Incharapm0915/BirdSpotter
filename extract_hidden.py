import re

pairs = {}

# 1) Open your real log file (fixed Windows path)
with open(r"C:\Users\vinay\Downloads\CT20254709993_Address Abyss-DB240eE209\ip_logs_DB240eE209.txt",
          "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()

        # IPv4: 92.7.X.Y  -> index = X (decimal), char = (Y % 16) as hex
        m4 = re.match(r"92\.7\.(\d+)\.(\d+)$", line)
        if m4:
            idx = int(m4.group(1))
            y = int(m4.group(2))
            ch = format(y % 16, "x")      # last hex nibble
            pairs[idx] = ch
            continue

        # IPv6-like: 2510:a1:X::Y -> index = X (hex), char = Y (hex digit/string)
        m6 = re.match(r"2510:a1:([0-9a-f]+)::([0-9a-f]+)$", line)
        if m6:
            idx = int(m6.group(1), 16)
            ch = m6.group(2)
            pairs[idx] = ch
            continue

# 2) Build the flag string from indices
max_idx = max(pairs)
flag = ["?"] * (max_idx + 1)
for i, ch in pairs.items():
    flag[i] = ch

inside = "".join(flag)
print("HQX{" + inside + "}")
