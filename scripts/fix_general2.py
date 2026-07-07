import sys, os
sys.stdout.reconfigure(encoding="utf-8")

path = "E:\\YOLO-based Proposal Generator\\utils\\general.py"
with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Find Compute conf block
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if "# Compute conf" in line:
        start_idx = i
    if start_idx is not None and "# Filter by class" in lines[i]:
        end_idx = i
        break

if start_idx is None or end_idx is None:
    print(f"FAIL: markers not found (start={start_idx}, end={end_idx})")
    sys.exit(1)

print(f"Bad block: lines {start_idx+1} to {end_idx+1}")

new_blocks = '''        # Compute conf
        if nc > 0:
            x[:, 5:] *= x[:, 4:5]  # conf = obj_conf * cls_conf (standard YOLO)
        # else: nc=0 (proposal mode) - x[:, 4:5] is already the final conf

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
                conf = x[:, 4:5]
                j = torch.zeros_like(conf)
                x = torch.cat((box, conf, j, mask), 1)[conf.view(-1) > conf_thres]
'''

result = lines[:start_idx] + [new_blocks] + lines[end_idx:]
with open(path, "w", encoding="utf-8") as f:
    f.writelines(result)

content = open(path, "r", encoding="utf-8").read()
try:
    compile(content, path, "exec")
    print("OK: syntax verified")
except SyntaxError as e:
    print(f"FAIL: {e}")
