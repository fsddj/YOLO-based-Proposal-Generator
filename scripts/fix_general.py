import sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = "E:\\YOLO-based Proposal Generator\\utils\\general.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# Find the bad block
start_marker = "    # Compute conf\n"
# Find the "# Filter by class" line AFTER the bad block
end_marker = "\n        # Filter by class"

start = content.find(start_marker)
end = content.find(end_marker, start)

if start < 0 or end < 0:
    print(f"FAIL: markers not found (start={start}, end={end})")
    sys.exit(1)

# Build correctly indented replacement (8-space base indent, inside the for loop)
replacement = """        # Compute conf
        if nc > 0:
            x[:, 5:] *= x[:, 4:5]  # conf = obj_conf * cls_conf (standard YOLO)
        # else: nc=0 (proposal mode) — x[:, 4:5] is already the final conf

        # Box/Mask
        box = xywh2xyxy(x[:, :4])  # center_x, center_y, width, height) to (x1, y1, x2, y2)
        mask = x[:, mi:]  # zero columns if no masks

        # Detections matrix nx6 (xyxy, conf, cls)
        if multi_label:
            i, j = (x[:, 5:mi] > conf_thres).nonzero(as_tuple=False).T
            x = torch.cat((box[i], x[i, 5 + j, None], j[:, None].float(), mask[i]), 1)
        else:  # best class only
            if nc > 0:
                conf, j = x[:, 5:mi].max(1, keepdim=True)
                x = torch.cat((box, conf, j.float(), mask), 1)[conf.view(-1) > conf_thres]
            else:
                # Proposal mode: nc=0, use obj_conf directly, assign class=0
                conf = x[:, 4:5]
                j = torch.zeros_like(conf)
                x = torch.cat((box, conf, j, mask), 1)[conf.view(-1) > conf_thres]"""

content = content[:start] + replacement + content[end:]

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

# Verify
compile(content, path, "exec")
print("OK: general.py fixed and syntax verified")
import sys, os
sys.stdout.reconfigure(encoding="utf-8")

path = "E:\\YOLO-based Proposal Generator\\utils\\general.py"
with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Find where the indentation goes wrong.
# The block starts after "            continue" and before "        # Filter by class"
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if "            continue" in line and start_idx is None:
        start_idx = i + 1  # start after this line
    if start_idx is not None and "        # Filter by class" in line:
        end_idx = i
        break

if start_idx is None or end_idx is None or start_idx >= end_idx:
    print(f"FAIL: markers not found (start={start_idx}, end={end_idx})")
    sys.exit(1)

print(f"Bad block: lines {start_idx+1}-{end_idx+1}")

# Build the correctly-indented replacement block (8-space indent, inside for loop)
replacement_lines = [
    "        # Compute conf\n",
    "        if nc > 0:\n",
    "            x[:, 5:] *= x[:, 4:5]  # conf = obj_conf * cls_conf (standard YOLO)\n",
    "        # else: nc=0 (proposal mode) - x[:, 4:5] is already the final conf\n",
    "\n",
    "        # Box/Mask\n",
    "        box = xywh2xyxy(x[:, :4])  # center_x, center_y, width, height) to (x1, y1, x2, y2)\n",
    "        mask = x[:, mi:]  # zero columns if no masks\n",
    "\n",
    "        # Detections matrix nx6 (xyxy, conf, cls)\n",
    "        if multi_label:\n",
    "            i, j = (x[:, 5:mi] > conf_thres).nonzero(as_tuple=False).T\n",
    "            x = torch.cat((box[i], x[i, 5 + j, None], j[:, None].float(), mask[i]), 1)\n",
    "        else:  # best class only\n",
    "            if nc > 0:\n",
    "                conf, j = x[:, 5:mi].max(1, keepdim=True)\n",
    "                x = torch.cat((box, conf, j.float(), mask), 1)[conf.view(-1) > conf_thres]\n",
    "            else:\n",
    "                # Proposal mode: nc=0, use obj_conf directly, assign class=0\n",
    "                conf = x[:, 4:5]\n",
    "                j = torch.zeros_like(conf)\n",
    "                x = torch.cat((box, conf, j, mask), 1)[conf.view(-1) > conf_thres]\n",
    "            \n",
]

# Replace the bad block
new_lines = lines[:start_idx] + replacement_lines + lines[end_idx:]

with open(path, "w", encoding="utf-8") as f:
    f.writelines(new_lines)

# Verify syntax
content = "".join(new_lines)
try:
    compile(content, path, "exec")
    print("OK: general.py fixed and syntax verified")
except SyntaxError as e:
    print(f"FAIL: syntax error: {e}")
import sys, os
sys.stdout.reconfigure(encoding="utf-8")

path = "E:\\YOLO-based Proposal Generator\\utils\\general.py"
with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Find the "# Compute conf" block by looking for "x[:, 5:]" pattern
start_idx = None
for i, line in enumerate(lines):
    if "# Compute conf" in line:
        start_idx = i
        break

if start_idx is None:
    print("FAIL: # Compute conf not found")
    sys.exit(1)

# Find the end - blank line before "# Filter by class"
end_idx = None
for i in range(start_idx, len(lines)):
    if "# Filter by class" in line:
        end_idx = i
        break

if end_idx is None:
    print("FAIL: # Filter by class not found")
    sys.exit(1)

print(f"Bad block: lines {start_idx+1} to {end_idx+1}")

# Build correctly-indented replacement (all at 8-space base indent)
new_lines = [
    "        # Compute conf\n",
    "        if nc > 0:\n",
    "            x[:, 5:] *= x[:, 4:5]  # conf = obj_conf * cls_conf (standard YOLO)\n",
    "        # else: nc=0 (proposal mode) - x[:, 4:5] is already the final conf\n",
    "\n",
    "        # Box/Mask\n",
    "        box = xywh2xyxy(x[:, :4])  # center_x, center_y, width, height) to (x1, y1, x2, y2)\n",
    "        mask = x[:, mi:]  # zero columns if no masks\n",
    "\n",
    "        # Detections matrix nx6 (xyxy, conf, cls)\n",
    "        if multi_label:\n",
    "            i, j = (x[:, 5:mi] > conf_thres).nonzero(as_tuple=False).T\n",
    "            x = torch.cat((box[i], x[i, 5 + j, None], j[:, None].float(), mask[i]), 1)\n",
    "        else:  # best class only\n",
    "            if nc > 0:\n",
    "                conf, j = x[:, 5:mi].max(1, keepdim=True)\n",
    "                x = torch.cat((box, conf, j.float(), mask), 1)[conf.view(-1) > conf_thres]\n",
    "            else:\n",
    "                conf = x[:, 4:5]\n",
    "                j = torch.zeros_like(conf)\n",
    "                x = torch.cat((box, conf, j, mask), 1)[conf.view(-1) > conf_thres]\n",
]

# Replace
result = lines[:start_idx] + new_lines + lines[end_idx:]
with open(path, "w", encoding="utf-8") as f:
    f.writelines(result)

# Verify
content = "".join(result)
try:
    compile(content, path, "exec")
    print("OK: syntax verified")
except SyntaxError as e:
    print(f"FAIL: {e}")
