import re, sys
sys.stdout.reconfigure(encoding='utf-8')

path = "E:\\YOLO-based Proposal Generator\\val.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

start = content.find("# Compute metrics")
end = content.find("    # Print speeds")
if start < 0 or end < 0 or start >= end:
    print(f"FAIL: markers not found (start={start}, end={end})")
    sys.exit(1)

# Remove the old # Print results per class block too
# Find the actual end: after Print results per class, before # Print speeds
new_block = """    # Compute metrics
    stats = [torch.cat(x, 0).cpu().numpy() for x in zip(*stats)]  # to numpy

    # === Proposal metrics ===
    if proposal_recall_list:
        proposal_recall = torch.cat(proposal_recall_list, dim=0)  # (n_images, niou)
        mean_recall = proposal_recall.mean(dim=0)  # (niou,)
        r50 = mean_recall[0].item()   # Recall@IoU=0.5
        r75 = mean_recall[5].item() if len(mean_recall) > 5 else 0.0  # Recall@IoU=0.75
        ar = mean_recall.mean().item()  # Average Recall (0.5:0.95)
        avg_proposals = n_total_proposals / seen if seen > 0 else 0.0
        avg_gts = n_total_gts / seen if seen > 0 else 0.0
    else:
        r50 = r75 = ar = 0.0
        avg_proposals = avg_gts = 0.0

    mp = mr = ar
    map50 = r50
    map = ar

    pf = "%22s" + "%11i" * 3 + "%11.3g" * 4
    LOGGER.info(pf % ("Proposal", seen, n_total_gts, n_total_proposals, r50, r75, ar))
    if n_total_gts == 0:
        LOGGER.warning("WARNING no labels found in " + task + " set, cannot compute proposal recall")
"""

content = content[:start] + new_block + content[end:]
with open(path, "w", encoding="utf-8") as f:
    f.write(content)
print("OK: val.py patched successfully")
print(f"Stats section replaced: {start}..{end}")
