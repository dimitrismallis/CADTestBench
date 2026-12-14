import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_length = 80.0   # long dimension (X)
        rect_width  = 20.0   # short dimension (Y)
        rect_height = 3.0    # extrusion height (Z)
    
        cyl_radius  = 3.0    # radius of each small cylinder
        cyl_height  = 3.0    # same as rect_height
        cyl_spacing = 8.0    # center-to-center spacing between the two cylinders (Y direction)
    
        # Cylinders placed near one end of the rectangle (left end, x = -30 from center)
        cyl_x = -(rect_length / 2) + 12.0   # 12 mm from the left end
        cyl_y1 =  cyl_spacing / 2            # +4 mm in Y
        cyl_y2 = -cyl_spacing / 2            # -4 mm in Y
    
        # --- Step 1: Base rectangle extruded ---
        base = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        print(f"[Step 1 - Base rect] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base rect] Expected: {rect_length} x {rect_width} x {rect_height}")
        print(f"[Step 1 - Base rect] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base rect] Faces: {base.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add two small cylinders on top of one end of the rectangle ---
        # We work from the top face of the base, place two circles, and extrude upward
        result = (
            base
            .faces(">Z")
            .workplane()
            .pushPoints([(cyl_x, cyl_y1), (cyl_x, cyl_y2)])
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        base_vol = rect_length * rect_width * rect_height
        cyl_vol_each = math.pi * cyl_radius**2 * cyl_height
        expected_vol2 = base_vol + 2 * cyl_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Cylinders] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cylinders] Expected Z height: {rect_height + cyl_height:.2f}")
        print(f"[Step 2 - Cylinders] Volume: {vol2:.2f}, Expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Cylinders] Cylindrical faces: {cyl_faces} (expected 2 for 2 cylinders)")
        print(f"[Step 2 - Cylinders] Total faces: {result.faces().size()}")
        print(f"[Step 2 - Cylinders] Z extent: zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f}")
        print(f"[Step 2 - Cylinders] {'PASS' if abs(bb2.zlen - (rect_height + cyl_height)) < 0.01 else 'MISMATCH: Z height wrong'}")
        print(f"[Step 2 - Cylinders] {'PASS' if cyl_faces == 2 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - rect_length) < TOL, \
            f"X length: expected {rect_length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - rect_width) < TOL, \
            f"Y width: expected {rect_width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - (rect_height + cyl_height)) < TOL, \
            f"Z height: expected {rect_height + cyl_height}, got {bb_f.zlen:.4f}"
    
        # Volume check: base + 2 cylinders (within 2% tolerance due to fused geometry)
        vol_f = result.val().Volume()
        expected_vol_f = rect_length * rect_width * rect_height + 2 * math.pi * cyl_radius**2 * cyl_height
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.02, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Cylindrical faces: exactly 2 (one per cylinder)
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 2, \
            f"Cylindrical faces: expected 2, got {n_cyl}"
    
        # Z extents: base starts at 0, cylinders reach rect_height + cyl_height
        assert abs(bb_f.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_f.zmin:.4f}"
        assert abs(bb_f.zmax - (rect_height + cyl_height)) < TOL, \
            f"Z max: expected {rect_height + cyl_height}, got {bb_f.zmax:.4f}"
    
        # Cylinders are on one end: check that cylinder centers are within the rectangle X range
        assert cyl_x > -(rect_length / 2) and cyl_x < (rect_length / 2), \
            f"Cylinder X position {cyl_x} is outside rectangle X range"
    
        # Check that a point inside a cylinder is inside the solid
        cyl_top_center = cq.Vector(cyl_x, cyl_y1, rect_height + cyl_height / 2)
        assert result.val().isInside(cyl_top_center), \
            f"Point inside cylinder 1 is not inside the solid"
    
        cyl_top_center2 = cq.Vector(cyl_x, cyl_y2, rect_height + cyl_height / 2)
        assert result.val().isInside(cyl_top_center2), \
            f"Point inside cylinder 2 is not inside the solid"
    
        # Check that a point in the middle of the rectangle (far from cylinders) is inside
        rect_mid = cq.Vector(rect_length / 4, 0, rect_height / 2)
        assert result.val().isInside(rect_mid), \
            f"Point in middle of rectangle is not inside the solid"
    
        # Check that a point above the rectangle (but not above a cylinder) is outside
        above_rect = cq.Vector(rect_length / 4, 0, rect_height + cyl_height / 2)
        assert not result.val().isInside(above_rect), \
            f"Point above rectangle (not over cylinder) should be outside the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00986814/gpt_generated.stl')
