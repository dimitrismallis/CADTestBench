import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        square_side = 40.0
        rect_w = 6.0
        rect_h = 2.0 * rect_w
        thickness = 5.0
    
        half_s = square_side / 2.0
        half_rh = rect_h / 2.0
    
        expected_x = square_side + 2 * rect_w
        expected_y = square_side
        expected_area = square_side * square_side + 2 * (rect_w * rect_h)
        expected_vol = expected_area * thickness
    
        # --- Step 1: Build the closed top profile by explicitly tracing the outer perimeter ---
        # The shape is a square with two rectangular tabs centered on left/right edges.
        # Perimeter points (counter-clockwise), starting at top-left corner of square.
        pts = [
            (-half_s,  half_s),                        # square top-left
            ( half_s,  half_s),                        # square top-right
            ( half_s,  half_rh),                       # down to start of right tab region
            ( half_s + rect_w,  half_rh),              # out to right tab outer
            ( half_s + rect_w, -half_rh),              # down along tab outer
            ( half_s, -half_rh),                       # back to square right edge
            ( half_s, -half_s),                        # down to square bottom-right
            (-half_s, -half_s),                        # to square bottom-left
            (-half_s, -half_rh),                       # up to start of left tab region
            (-half_s - rect_w, -half_rh),              # out to left tab outer
            (-half_s - rect_w,  half_rh),              # up along tab outer
            (-half_s,  half_rh),                       # back to square left edge
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .polyline(pts[1:])   # draws through remaining points
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Still 2D wire pending; edges reflect the profile.
        # Use .extrude(0.1) temporarily? Avoid; just inspect pending wire bounding using .val() after .wire().
        wire_wp = profile.wire()
        wire = wire_wp.val()
        bb1 = wire.BoundingBox()
        print(f"[Step 1 - Top profile wire] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - Top profile wire] Expected extents: x={expected_x:.2f}, y={expected_y:.2f}")
        print(f"[Step 1 - Top profile wire] Edges: {wire_wp.edges().size()} (expected: 12)")
        ok1 = (abs(bb1.xlen - expected_x) < 0.05) and (abs(bb1.ylen - expected_y) < 0.05) and (wire_wp.edges().size() == 12)
        print(f"[Step 1 - Top profile wire] {'PASS' if ok1 else 'MISMATCH: wire not as expected'}")
    
        # --- Step 2: Extrude the closed sketch to thickness ---
        result = profile.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BB: x={expected_x:.2f}, y={expected_y:.2f}, z={thickness:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.2f} (expected ~{expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        ok2 = (
            result.solids().size() == 1 and
            abs(bb2.xlen - expected_x) < 0.05 and
            abs(bb2.ylen - expected_y) < 0.05 and
            abs(bb2.zlen - thickness) < 0.05
        )
        print(f"[Step 2 - Extrude] {'PASS' if ok2 else 'MISMATCH: extrusion not as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-2
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        bb = solid.BoundingBox()
        assert abs(bb.xlen - expected_x) < 0.05, f"X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 0.05, f"Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < 0.05, f"Z length: expected {thickness}, got {bb.zlen}"
    
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected ~0, got {c.y}"
        assert abs(c.z - thickness / 2.0) < 0.05, f"Center Z: expected ~{thickness/2.0}, got {c.z}"
    
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        assert solid.isInside((0, 0, thickness / 2.0), tolerance=1e-6), "Expected center point to be inside the solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997065/gpt_generated.stl')
