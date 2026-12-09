#!/usr/bin/env python3
"""Helps choose where the art patches go.

Usage: analyze.py VIDEO OUT_DIR
Writes OUT_DIR/motion.jpg (a frame with a heat overlay of where things move, a 10 x 10 grid in fractions of width and height),
OUT_DIR/sheet.jpg (contact sheet, 1 frame per second, time stamped) and OUT_DIR/analysis.json
(size, fps, duration, camera_moves, motion per grid cell, the 5 busiest cells, cut times).
Good patches sit where something crosses (a vehicle, a train, a person walking), over interesting structure, never over a speaking face.
"""
import json, os, re, subprocess, sys
import numpy as np, cv2


def main():
    video, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    cap = cv2.VideoCapture(video); fps = cap.get(cv2.CAP_PROP_FPS) or 24; W = int(cap.get(3)); H = int(cap.get(4))
    prev = None; acc = None; n = 0; first = None; glob = []
    while True:
        ok, f = cap.read()
        if not ok: break
        if first is None: first = f.copy()
        g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f, (W // 4, H // 4)), cv2.COLOR_BGR2GRAY).astype(np.float32), (5, 5), 0)
        if prev is not None:
            d = np.abs(g - prev); acc = d if acc is None else acc + d; glob.append(float(np.median(d)))
        prev = g; n += 1
    dur = n / fps; acc = acc / max(1, n - 1); heat = acc / max(1e-6, np.percentile(acc, 99.5))
    cam = float(np.median(glob)) if glob else 0.0
    cells = [[round(float(heat[int(r * heat.shape[0] / 10):int((r + 1) * heat.shape[0] / 10), int(c * heat.shape[1] / 10):int((c + 1) * heat.shape[1] / 10)].mean()), 3) for c in range(10)] for r in range(10)]
    top = sorted(((cells[r][c], c / 10 + 0.05, r / 10 + 0.05) for r in range(10) for c in range(10)), reverse=True)[:5]
    hm = cv2.applyColorMap(np.clip(cv2.resize(heat, (W, H)) * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    vis = cv2.addWeighted(first, 0.55, hm, 0.45, 0)
    for k in range(1, 10):
        cv2.line(vis, (int(k * W / 10), 0), (int(k * W / 10), H), (255, 255, 255), 1); cv2.line(vis, (0, int(k * H / 10)), (W, int(k * H / 10)), (255, 255, 255), 1)
        cv2.putText(vis, f"{k / 10:.1f}", (int(k * W / 10) + 3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1); cv2.putText(vis, f"{k / 10:.1f}", (3, int(k * H / 10) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    cv2.imwrite(os.path.join(out, "motion.jpg"), vis)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", "fps=1,scale=200:-1,drawtext=text='%{pts\\:hms}':x=3:y=3:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x3", "-frames:v", "1", os.path.join(out, "sheet.jpg")])
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"], capture_output=True, text=True)
    cuts = sorted({round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)})
    info = {"width": W, "height": H, "fps": round(fps, 3), "duration": round(dur, 2), "camera_moves": cam > 3.0, "camera_motion": round(cam, 2),
            "cuts": cuts, "motion_grid_rows_top_to_bottom": cells, "busiest_cells_xy": [[round(x, 2), round(y, 2), s] for s, x, y in top]}
    json.dump(info, open(os.path.join(out, "analysis.json"), "w"), indent=1)
    print(f"{video}: {W}x{H}, {dur:.1f}s, camera {'moves' if cam > 3.0 else 'is still'} ({cam:.1f}), {len(cuts)} cuts, busiest cells {info['busiest_cells_xy'][:3]}")


if __name__ == "__main__":
    main()
