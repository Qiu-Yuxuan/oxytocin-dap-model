import os
import numpy as np
import matplotlib.pyplot as plt

from HypoModPy.hypospikes import SpikeDat


def plot_cell_hist5_from_spike_object(cell_spike_source, output_name="cell_hist5.png", show=False):
    """
    cell_spike_source:
        就是原程序里的 self.spikedata[self.cellindex]
        也就是传给 self.cellspike.Analysis(...) 的那个对象
    """

    # 1. 用和原程序相同的分析类、相同的分析入口
    cellspike = SpikeDat()
    cellspike.Analysis(cell_spike_source)

    # 2. 取出已经算好的 5 ms histogram
    hist5 = np.array(cellspike.hist5, dtype=float)

    # 假设每个bin宽度是5 ms
    bin_width = 5
    n_bins = len(hist5)
    bin_edges = np.arange(0, (n_bins + 1) * bin_width, bin_width)

    # -------------------------------------------------
    # 方法A：推荐。直接把 hist5 当成柱状图数据画出来
    # 这和程序内部“先算 hist5，再显示”的思路更一致
    # -------------------------------------------------
    plt.figure(figsize=(10, 5))
    plt.bar(bin_edges[:-1], hist5, width=bin_width, align="edge", edgecolor="black")
    plt.xlabel("Interspike interval / Time bin (ms)")
    plt.ylabel("Count")
    plt.title("Cell Hist 5ms")
    plt.tight_layout()
    plt.savefig(output_name, dpi=300, bbox_inches="tight")
    if show:
        plt.show()
    plt.close()

    print(f"Saved: {os.path.abspath(output_name)}")





if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Plot 5ms cell histogram from HypoModPy spike data object.")
    parser.add_argument("--output", default="cell_hist5.png", help="Output image filename")
    args = parser.parse_args()

    raise SystemExit(
        "plot_cell_hist.py is a helper module for HypoModPy and must be called with a valid spike data object. "
        "Import plot_cell_hist5_from_spike_object() from your application and pass self.spikedata[self.cellindex]."
    )