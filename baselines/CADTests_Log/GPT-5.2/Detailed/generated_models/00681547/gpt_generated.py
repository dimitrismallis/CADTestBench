import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (as given) ---
        rect_length = 0.043025   # along X
        rect_width  = 0.985934   # along Y
        extrude_h   = 1.39258    # along Z
    
        # Derived per prompt (interpreting "height of the box" as 2D rectangle length in X)
        top_edge_len_raw = rect_length - 1.19693
        cut_from_side_raw = 0.5 * (rect_width - 0.563939)
    
        # Clamp cut amount to valid range
        cut_from_side = max(0.0, min(rect_width / 2.0, cut_from_side_raw))
    
        # Avoid degenerate top edge
        EPS = max(1e-6, rect_length * 1e-3)
        top_edge_len = max(EPS, min(rect_length, top_edge_len_raw))
        x_inset_each = 0.5 * (rect_length - top_edge_len)
    
        print("[Params]")
        print(f"  rect_length={rect_length}, rect_width={rect_width}, extrude_h={extrude_h}")
        print(f"  top_edge_len_raw={top_edge_len_raw} -> effective top_edge_len={top_edge_len} (EPS={EPS})")
        print(f"  cut_from_side_raw={cut_from_side_raw} -> effective cut_from_side={cut_from_side}")
        print(f"  x_inset_each={x_inset_each}")
    
        # Base rectangle extents (centered)
        xL = -rect_length / 2.0
        xR =  rect_length / 2.0
        yB = -rect_width / 2.0
        yT =  rect_width / 2.0
    
        # Hexagon points (counter-clockwise)
        pts = [
            (xL, yB),
            (xR, yB),
            (xR, yT - cut_from_side),
            (xR - x_inset_each, yT),
            (xL + x_inset_each, yT),
            (xL, yT - cut_from_side),
        ]
    
        # Segment lengths (for soft debugging)
        seglens = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            seglens.append(math.hypot(x2 - x1, y2 - y1))
        min_segl = min(seglens)
    
        def make_profile() -> cq.Workplane:
            # Fresh profile each time (pending wires are consumed by extrude)
            return cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 1: Inspect 2D profile via thin extrusion ---
        tmp_thk = 0.01
        tmp = make_profile().extrude(tmp_thk)
    
        bb1 = tmp.val().BoundingBox()
        vol1 = tmp.val().Volume()
        approx_area = vol1 / tmp_thk if tmp_thk != 0 else float("nan")
    
        print("[Step 1 - Hex profile (thin extrude inspection)]")
        print(f"  Min segment length={min_segl:.9g} (should be > 0)")
        print(f"  BB: xlen={bb1.xlen:.6f} (exp~{rect_length:.6f}), ylen={bb1.ylen:.6f} (exp~{rect_width:.6f}), zlen={bb1.zlen:.6f} (exp~{tmp_thk:.6f})")
        print(f"  Approx area={approx_area:.9f}")
        print(f"  Faces={tmp.faces().size()} (expected 8 for hex prism with tiny height)")
        print(f"  Cyl faces={tmp.faces('%Cylinder').size()} (expected 0)")
        print("  " + ("PASS" if min_segl > 0 and abs(bb1.xlen-rect_length) < 1e-6 and abs(bb1.ylen-rect_width) < 1e-6 else "MISMATCH"))
    
        # --- Step 2: Final extrusion ---
        result = make_profile().extrude(extrude_h)
    
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        print("[Step 2 - Final tile extrusion]")
        print(f"  BB: xlen={bb2.xlen:.6f} (exp~{rect_length:.6f}), ylen={bb2.ylen:.6f} (exp~{rect_width:.6f}), zlen={bb2.zlen:.6f} (exp~{extrude_h:.6f})")
        print(f"  Volume={vol2:.9f}")
        print(f"  Faces total={result.faces().size()} (expected 8 for a clean hex prism)")
        print(f"  Planar faces={result.faces('%Plane').size()} (expected all planar)")
        print("  " + ("PASS" if abs(bb2.zlen-extrude_h) < 1e-6 else "MISMATCH: extrusion height wrong"))
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - rect_length) < TOL, f"X size: expected {rect_length}, got {bb.xlen}"
        assert abs(bb.ylen - rect_width)  < TOL, f"Y size: expected {rect_width}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h)   < TOL, f"Z size: expected {extrude_h}, got {bb.zlen}"
    
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all planar, got planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # For a proper hex prism, expect 8 faces
        assert result.faces().size() == 8, f"Face count: expected 8 for hex prism, got {result.faces().size()}"
    
        # Volume consistency check
        expected_vol = approx_area * extrude_h
        rel_err = abs(vol2 - expected_vol) / expected_vol if expected_vol != 0 else float("inf")
        assert rel_err < 5e-4, f"Volume: expected {expected_vol}, got {vol2} (rel_err={rel_err})"
    
        # Intent parameter checks (effective values used)
        realized_top_edge = abs(pts[3][0] - pts[4][0])
        assert abs(realized_top_edge - top_edge_len) < 1e-9, (
            f"Top edge length: expected {top_edge_len}, got {realized_top_edge}"
        )
        realized_cut = yT - pts[2][1]
        assert abs(realized_cut - cut_from_side) < 1e-9, (
            f"Corner cut-from-side: expected {cut_from_side}, got {realized_cut}"
        )
    
        # Non-degenerate
        assert solid.Volume() > 0, f"Volume: expected > 0, got {solid.Volume()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681547/gpt_generated.stl')
