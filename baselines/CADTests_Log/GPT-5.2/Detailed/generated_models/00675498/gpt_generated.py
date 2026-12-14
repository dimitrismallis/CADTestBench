import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-4
    
        # Parameters (units as given)
        rect_x = 0.75
        rect_y = 0.664347
    
        trap_h = 0.374227
        trap_base_long = 0.562673
        trap_base_short = 0.280836
    
        extrude_z = 0.664347
    
        # Precompute extents
        x_left = -rect_x / 2.0
        x_right = rect_x / 2.0
        x_far = x_right + trap_h
    
        y_rect_top = rect_y / 2.0
        y_rect_bot = -rect_y / 2.0
        y_trap_long_top = trap_base_long / 2.0
        y_trap_long_bot = -trap_base_long / 2.0
        y_trap_short_top = trap_base_short / 2.0
        y_trap_short_bot = -trap_base_short / 2.0
    
        expected_x = rect_x + trap_h
        expected_y = rect_y
    
        def make_combined_sketch() -> cq.Workplane:
            # Single closed outline representing rectangle with trapezoid attached on +X side.
            outline_pts = [
                (x_left,  y_rect_top),
                (x_right, y_rect_top),
                (x_right, y_trap_long_top),
                (x_far,   y_trap_short_top),
                (x_far,   y_trap_short_bot),
                (x_right, y_trap_long_bot),
                (x_right, y_rect_bot),
                (x_left,  y_rect_bot),
            ]
            return cq.Workplane("XY").polyline(outline_pts).close()
    
        # --- Step 1: Debug-only rectangle proxy ---
        rect_proxy = cq.Workplane("XY").rect(rect_x, rect_y).extrude(0.001, combine=False)
    
        # --- Debug: Step 1 ---
        bb1, (x1, y1, z1) = _bb_info(rect_proxy.val())
        exp_vol1 = rect_x * rect_y * 0.001
        print(f"[Step 1 - Rectangle footprint] Proxy BB: x={x1:.6f}, y={y1:.6f}, z={z1:.6f} (expected {rect_x} x {rect_y} x 0.001)")
        print(f"[Step 1 - Rectangle footprint] Proxy volume: {rect_proxy.val().Volume():.9f} (expected {exp_vol1:.9f})")
        print(f"[Step 1 - Rectangle footprint] Proxy faces: {rect_proxy.faces().size()} (expected 6)")
        print(f"[Step 1 - Rectangle footprint] {'PASS' if abs(x1-rect_x) < TOL and abs(y1-rect_y) < TOL else 'MISMATCH: rectangle BB wrong'}")
    
        # --- Step 2: Debug-only combined footprint proxy (fresh sketch instance) ---
        proxy2 = make_combined_sketch().extrude(0.001, combine=False)
    
        # --- Debug: Step 2 ---
        bb2, (x2, y2, z2) = _bb_info(proxy2.val())
        # Face count for an extruded polygon with 8 edges: 2 + 8 = 10
        expected_faces_proxy2 = 10
        print(f"[Step 2 - Combined footprint] Proxy BB: x={x2:.6f}, y={y2:.6f}, z={z2:.6f} (expected {expected_x} x {expected_y} x 0.001)")
        print(f"[Step 2 - Combined footprint] Proxy faces: {proxy2.faces().size()} (expected {expected_faces_proxy2})")
        print(f"[Step 2 - Combined footprint] {'PASS' if abs(x2-expected_x) < TOL and abs(y2-expected_y) < TOL else 'MISMATCH: combined footprint BB wrong'}")
    
        # --- Step 3: Final extrude (another fresh sketch instance) ---
        result = make_combined_sketch().extrude(extrude_z)
    
        # --- Debug: Step 3 ---
        bb3, (x3, y3, z3) = _bb_info(result.val())
        print(f"[Step 3 - Extrude] BB: x={x3:.6f}, y={y3:.6f}, z={z3:.6f} (expected {expected_x} x {expected_y} x {extrude_z})")
        print(f"[Step 3 - Extrude] Volume: {result.val().Volume():.9f}")
        print(f"[Step 3 - Extrude] Faces total: {result.faces().size()} (expected 10)")
        print(f"[Step 3 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected all)")
        print(f"[Step 3 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 3 - Extrude] {'PASS' if abs(z3-extrude_z) < TOL else 'MISMATCH: extrude depth wrong'}")
    
        # --- Final object verification ---
        rect_area = rect_x * rect_y
        trap_area = trap_h * (trap_base_long + trap_base_short) / 2.0
        expected_area = rect_area + trap_area
        expected_vol = expected_area * extrude_z
    
        bbF, (xF, yF, zF) = _bb_info(result.val())
        volF = result.val().Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(xF - expected_x) < TOL, f"Overall X len: expected {expected_x}, got {xF}"
        assert abs(yF - expected_y) < TOL, f"Overall Y len: expected {expected_y}, got {yF}"
        assert abs(zF - extrude_z) < TOL, f"Overall Z len: expected {extrude_z}, got {zF}"
        assert abs(volF - expected_vol) / expected_vol < 2e-3, f"Volume: expected {expected_vol}, got {volF}"
    
        expected_total_faces = 10
        assert result.faces().size() == expected_total_faces, f"Total faces: expected {expected_total_faces}, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00675498/gpt_generated.stl')
