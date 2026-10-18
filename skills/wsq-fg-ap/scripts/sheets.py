"""python3 sheets.py <out/KEY> [dpi] [per_sheet] — contact sheets of every FG/AP page."""
import glob, os, subprocess, sys
from PIL import Image
d = sys.argv[1]; dpi = sys.argv[2] if len(sys.argv) > 2 else "40"; per = int(sys.argv[3]) if len(sys.argv) > 3 else 12
png = os.path.join(d, "png"); subprocess.run(["rm", "-rf", png]); os.makedirs(png)
for pre, pat in (("fg", "FG_*.pdf"), ("ap", "Assessment_Plan_*.pdf")):
    pdf = glob.glob(os.path.join(d, pat))[0]
    subprocess.run(["/opt/homebrew/bin/pdftoppm", "-png", "-r", dpi, pdf, os.path.join(png, pre)], check=True)
    ims = [Image.open(f) for f in sorted(glob.glob(os.path.join(png, pre + "-*.png")))]
    w, h = ims[0].size; cols = per // 2 if per > 4 else per
    for s in range(0, len(ims), per):
        ch = ims[s:s + per]; rows = (len(ch) + cols - 1) // cols
        sh = Image.new("RGB", (w * cols, h * rows), "white")
        for i, im in enumerate(ch): sh.paste(im, ((i % cols) * w, (i // cols) * h))
        sh.save(os.path.join(png, f"sheet_{pre}_{s // per}.png"))
print(sorted(f for f in os.listdir(png) if f.startswith("sheet")))
