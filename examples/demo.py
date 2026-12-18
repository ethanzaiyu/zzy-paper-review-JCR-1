"""Run synthetic, local-only checks in a new private directory."""
import argparse
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "skills/zzy-paper-review-jcr-1/scripts"


def run(name, *args):
    subprocess.run([sys.executable, "-B", TOOLS / name, *args], check=True)


def demo(folder, excel):
    folder.mkdir(mode=0o700, exist_ok=False)
    paper = HERE / "paper.md"
    index = folder / "source.json"
    run("locate.py", paper, index)
    digest = json.loads(index.read_bytes())["sha256"]
    anchors = folder / "anchors.csv"
    with anchors.open("x", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([
            ["id", "sha256", "locator", "quote"],
            ["C1", digest, "L2", "新方法准确率相对提升 10%"],
            ["C1", digest, "L3", "100 个测试窗口"],
            ["C1", digest, "L4", "基线判对 80 个窗口，新方法判对 90 个窗口"],
            ["C2", digest, "L2", "可推广到不同工厂"],
            ["C2", digest, "L3", "同一台设备"],
            ["C3", digest, "L5", "已有结果在实验室达到 95% [1]"],
            ["C3", digest, "L7", "仅在实验室评估，准确率 95%"],
            ["C4", digest, "L6", "该研究完成了 20 个现场部署 [1]"],
            ["C4", digest, "L7", "未进行现场部署"],
        ])
    run("verify.py", paper, anchors, folder / "quotes.json")
    data = folder / "data"
    run("recompute.py", HERE / "metrics.csv", data)
    for name in ["refs.csv", "uses.csv", "citations.csv", "findings.csv"]:
        shutil.copyfile(HERE / name, data / name)
    run("audit.py", data, folder / "checks.csv")
    if excel:
        run("audit.py", data, folder / "review.xlsx")
    with (folder / "checks.csv").open(encoding="utf-8-sig", newline="") as f:
        statuses = [r["status"] for r in csv.DictReader(f)]
    if statuses.count("mismatch") != 1 or statuses.count("within tolerance") != 0 or \
            "reviewer: contradicts" not in statuses or "reviewer: direct" not in statuses:
        raise RuntimeError("Unexpected checks")
    print("Expected mismatch found. Citation judgments came from examples/citations.csv.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--excel", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new directory")
    demo(args.output, args.excel)
