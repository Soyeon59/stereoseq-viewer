# stereoseq-viewer

A Tkinter desktop viewer for Stereo-seq spatial transcriptomics data. It draws bin coordinates on a zoomable canvas, overlays gene expression, and lets you browse and filter the underlying tables.

## Requirements

Python 3 with `numpy`, `pandas`, `matplotlib`, `tksheet` and `openpyxl` (for Excel input).

```
pip install numpy pandas matplotlib tksheet openpyxl
```

## Usage

```
python run_viewer.py
```

On start-up the viewer asks for two files:

1. **Bin position table** (CSV or Excel): one row per bin with a `CID` column and coordinates in `x`/`y` (or `bin_x`/`bin_y`).
2. **Expression table** (CSV): long format with `CID`, `gene_name` and `exp_value` columns.

The first column of each file is read as the index.

## Features

- **Viewer → Full map viewer**: the whole tissue section
- **Viewer → Expression viewer**: layer expression of selected genes over the background, with per-layer colour map, point size, transparency, offset and value range
- **File → View table**: inspect loaded tables, add more CSV tables with `+`, and right-click a table to use it as the position or expression table
- Mouse-wheel zoom on the main canvas
