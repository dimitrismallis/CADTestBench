import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given in prompt) ---
        bottom_len = 0.628103
        top_len = 0.240157
        height = 0.722001
        top_shift_right = 0.009237  # relative to bottom center
        thickness = 0.011084
        translate_left = 0.018474
    
        # Derived geometry check (approx base angle)
        inset = (bottom_len - top_len) / 2.0
        base_angle_deg = math.degrees(math.atan2(height, inset)) if abs(inset) > 1e-12 else 90.0
    
        print("[Step 0 - Params] bottom_len=", bottom_len, "top_len=", top_len, "height=", height)
        print("[Step 0 - Params] thickness=", thickness, "top_shift_right=", top_shift_right, "translate_left=", translate_left)
        print(f"[Step 0 - Derived] inset per side={inset:.6f}, implied base_angle≈{base_angle_deg:.2f} deg (target ~70 deg)")
        print(f"[Step 0 - Derived] {'PASS' if abs(base_angle_deg-70) < 7.5 else 'MISMATCH: base angle not ~70 (check dims)'}")
    
        # --- Step 1: Create trapezium sketch (closed wire) ---
        # Bottom edge centered at x=0 on y=0. Top edge centered at x=top_shift_right on y=height.
        bl = (-bottom_len / 2.0, 0.0)
        br = ( bottom_len / 2.0, 0.0)
        tr = (top_shift_right + top_len / 2.0, height)
        tl = (top_shift_right - top_len / 2.0, height)
    
        # Build as a single closed polyline wire
        sketch = (
            cq.Workplane("XY")
            .polyline([bl, br, tr, tl])
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Inspect resulting wire bbox and edge count
        wire = sketch.val()
        bb_w = wire.BoundingBox()
        expected_y_span = height
        # Expected x span: between min(x of all vertices) and max(x of all vertices)
        xs = [bl[0], br[0], tr[0], tl[0]]
        expected_x_span = (max(xs) - min(xs))
        print(f"[Step 1 - Sketch wire] BoundingBox: xlen={bb_w.xlen:.6f}, ylen={bb_w.ylen:.6f}, zlen={bb_w.zlen:.6f}")
        print(f"[Step 1 - Sketch wire] Expected spans: xlen≈{expected_x_span:.6f}, ylen={expected_y_span:.6f}, zlen≈0")
        print(f"[Step 1 - Sketch wire] Edges: {sketch.edges().size()} (expected: 4)")
        print(f"[Step 1 - Sketch wire] {'PASS' if abs(bb_w.ylen-expected_y_span) < 1e-6 and abs(bb_w.xlen-expected_x_span) < 1e-6 and sketch.edges().size()==4 else 'MISMATCH: wire spans/edges'}")
    
        # --- Step 2: Extrude to plate thickness ---
        plate = sketch.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid = plate.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_area = height * (bottom_len + top_len) / 2.0
        expected_vol = expected_area * thickness
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} (expected zlen={thickness:.6f})")
        print(f"[Step 2 - Extrude] Volume: {vol:.9f}, expected≈{expected_vol:.9f}")
        print(f"[Step 2 - Extrude] Faces: {plate.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Planar faces: {plate.faces('%Plane').size()} (expected: 6)")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.zlen-thickness) < 1e-6 and plate.faces().size()==6 else 'MISMATCH: thickness or faces'}")
    
        # --- Step 3: Translate left to center properly ---
        result = plate.translate((-translate_left, 0, 0))
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        cen3 = solid3.Center()
        print(f"[Step 3 - Translate] BoundingBox xmin={bb3.xmin:.6f}, xmax={bb3.xmax:.6f}, xlen={bb3.xlen:.6f}")
        print(f"[Step 3 - Translate] Center: x={cen3.x:.6f}, y={cen3.y:.6f}, z={cen3.z:.6f}")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb3.zlen-thickness) < 1e-6 and abs(bb3.ylen-height) < 1e-6 else 'MISMATCH: bbox after translation'}")
    
        # --- Final object verification ---
        TOL = 5e-6
        final = result.val()
        bbF = final.BoundingBox()
        volF = final.Volume()
    
        # Overall extents
        assert abs(bbF.ylen - height) < TOL, f"Overall Y span: expected {height}, got {bbF.ylen}"
        assert abs(bbF.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bbF.zlen}"
    
        # Volume
        rel_err = abs(volF - expected_vol) / expected_vol if expected_vol else 0.0
        assert rel_err < 0.01, f"Volume: expected≈{expected_vol}, got {volF} (rel err {rel_err:.4f})"
    
        # Topology
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Verify top edge center X after translation (should be top_shift_right - translate_left)
        top_face = result.faces(">Z")
        assert top_face.size() == 1, f"Top face selection: expected 1, got {top_face.size()}"
        top_edge = top_face.edges(">Y")
        assert top_edge.size() >= 1, f"Top edge selection: expected >=1, got {top_edge.size()}"
        te_center_x = top_edge.val().CenterOfBoundBox().x
        expected_top_center_x = top_shift_right - translate_left
        assert abs(te_center_x - expected_top_center_x) < 1e-4, (
            f"Top edge center X: expected {expected_top_center_x}, got {te_center_x}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00999141/gpt_generated.stl')
