import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def _print_solid_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        obj = wp.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
    
        print(f"[{tag}] BoundingBox (xlen, ylen, zlen): ({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
        if expected_dims:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-2 and abs(bb.ylen - ey) < 1e-2 and abs(bb.zlen - ez) < 1e-2)
            print(f"[{tag}] Expected dims (xlen, ylen, zlen): ({ex:.3f}, {ey:.3f}, {ez:.3f})")
            print(f"[{tag}] Dims check: {'PASS' if ok else 'MISMATCH'}")
        print(f"[{tag}] Volume: {vol:.3f}")
        if expected_vol is not None:
            okv = abs(vol - expected_vol) / max(expected_vol, 1e-9) < 1e-2
            print(f"[{tag}] Expected volume: {expected_vol:.3f}")
            print(f"[{tag}] Volume check: {'PASS' if okv else 'MISMATCH'}")
        print(f"[{tag}] Faces: {faces} | Edges: {edges}")
        print(f"[{tag}] Planar faces: {wp.faces('%Plane').size()}")
        print(f"[{tag}] Cylindrical faces: {wp.faces('%Cylinder').size()} (expected: 0)")
        print("-" * 80)
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_len = 120.0          # long dimension along X
        rect_w   = 20.0           # short edge length along Y (also trapezium base length)
        trap_len = 30.0           # trapezium extension in +X direction
        trap_top = 12.0           # trapezium top edge length (< rect_w)
        height   = 10.0           # extrusion height along Z
    
        x_left = -rect_len / 2.0
        x_right = rect_len / 2.0
        y_half = rect_w / 2.0
        top_half = trap_top / 2.0
    
        def make_profile() -> cq.Workplane:
            # Single closed loop, trapezium attached to the +X short edge of rectangle.
            return (
                cq.Workplane("XY")
                .moveTo(x_left, -y_half)
                .lineTo(x_right, -y_half)                 # rectangle bottom edge
                .lineTo(x_right + trap_len, -top_half)    # trapezium lower slant
                .lineTo(x_right + trap_len, +top_half)    # trapezium far end vertical
                .lineTo(x_right, +y_half)                 # trapezium upper slant back to rectangle
                .lineTo(x_left, +y_half)                  # rectangle top edge
                .close()
            )
    
        # --- Step 1: Create and extrude the long rectangle (debug intermediate solid) ---
        rect_solid = cq.Workplane("XY").rect(rect_len, rect_w).extrude(height)
    
        # --- Debug: Step 1 ---
        expected_vol_rect = rect_len * rect_w * height
        _print_solid_state(
            "Step 1 - Rectangle extrude",
            rect_solid,
            expected_dims=(rect_len, rect_w, height),
            expected_vol=expected_vol_rect
        )
    
        # --- Step 2: Inspect combined profile via tiny extrude (use a fresh profile) ---
        expected_x = rect_len + trap_len
        expected_y = rect_w
    
        tiny_h = 0.5
        tiny = make_profile().extrude(tiny_h)
    
        # --- Debug: Step 2 ---
        _print_solid_state(
            "Step 2 - Profile (tiny extrude inspection)",
            tiny,
            expected_dims=(expected_x, expected_y, tiny_h),
            expected_vol=None
        )
    
        # --- Step 3: Extrude final combined profile (use another fresh profile) ---
        result = make_profile().extrude(height)
    
        # --- Debug: Step 3 ---
        area_rect = rect_len * rect_w
        area_trap = (rect_w + trap_top) / 2.0 * trap_len
        expected_vol_total = (area_rect + area_trap) * height
    
        _print_solid_state(
            "Step 3 - Combined profile extrude",
            result,
            expected_dims=(expected_x, expected_y, height),
            expected_vol=expected_vol_total
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
    
        assert abs(bb.xmin - x_left) < TOL, f"xmin: expected {x_left}, got {bb.xmin}"
        assert abs(bb.xmax - (x_right + trap_len)) < TOL, f"xmax: expected {x_right + trap_len}, got {bb.xmax}"
        assert abs(bb.ymin - (-y_half)) < TOL, f"ymin: expected {-y_half}, got {bb.ymin}"
        assert abs(bb.ymax - (y_half)) < TOL, f"ymax: expected {y_half}, got {bb.ymax}"
    
        vol = solid.Volume()
        assert abs(vol - expected_vol_total) / expected_vol_total < 1e-2, (
            f"Volume: expected ~{expected_vol_total}, got {vol}"
        )
    
        # Extrusion should yield exactly 1 top face and 1 bottom face
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        # No curved faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # All faces should be planar for this prismatic shape
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == total_faces, f"Planar faces: expected {total_faces}, got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670457/gpt_generated.stl')
