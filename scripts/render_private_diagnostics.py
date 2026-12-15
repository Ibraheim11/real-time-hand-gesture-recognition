"""Private visual review montage; never save original media under public reports."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image


def render():
    root = Path("data/samples/hagrid-parity")
    plan = json.loads((root / "annotation-plan.json").read_text())
    fig, axes = plt.subplots(3, 3, figsize=(15, 15))
    for ax, (label, rows) in zip(axes.ravel(), plan.items(), strict=True):
        sid = rows[0][0]
        path = root / f"{sid}-private.png"
        if path.exists():
            with Image.open(path) as image:
                ax.imshow(image)
        ax.set_title(label)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(root / "private-review-montage.png")
    plt.close(fig)
    print("Saved private nine-class montage; excluded from Git")


if __name__ == "__main__":
    render()
