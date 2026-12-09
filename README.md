# stereoseq-viewer

Desktop viewer for Stereo-seq data (Tkinter + matplotlib).

I made this when our lab didn't have a tool to look at Stereo-seq data. It draws the bins of a tissue section and colors them by gene expression, so I could check where genes are expressed without making plots one by one.

## Install / run

```
pip install numpy pandas matplotlib tksheet openpyxl
python run_viewer.py
```

When it starts, it asks for two files:

1. bin position table (csv or xlsx): `CID`, `x`/`y` (or `bin_x`/`bin_y`)
2. expression table (csv, long format): `CID`, `gene_name`, `exp_value`

## Menus

- Viewer > Full map viewer: whole section
- Viewer > Expression viewer: add genes as layers on the gray background. Each layer has its own colormap, point size, alpha, offset and value range. Bins can be filtered by expression condition (e.g. gene A > 0.5).
- File > View table: check loaded tables, load more csv with `+`, right click to use a table as position / expression table
- mouse wheel: zoom
