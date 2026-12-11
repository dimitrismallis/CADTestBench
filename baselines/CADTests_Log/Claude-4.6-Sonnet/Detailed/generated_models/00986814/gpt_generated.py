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
        # --- Parameters ---
        rect_length = 0.25   # X dimension
        rect_width  = 0.75   # Y dimension
        rect_height = 0.02   # Z dimension
    
        cyl_diameter = 0.07
        cyl_radius   = cyl_diameter / 2.0   # 0.035
        cyl_height   = 0.04
    
        # Cylinder centers: next to each other along X, near one end in Y
        # Rectangle X: -0.125 to +0.125, Y: -0.375 to +0.375
        # Place cylinders near Y = +0.375 end
        # Centers at X = -0.035 and X = +0.035 (touching each other)
        # Y = 0.375 - 0.035 = 0.34 (so cylinder fits within rectangle boundary)
        cyl_y = rect_width / 2.0 - cyl_radius   # 0.375 - 0.035 = 0.34
        cyl_x1 = -cyl_radius   # -0.035
        cyl_x2 = +cyl_radius   # +0.035
    
        # --- Step 1: Base rectangle (box) ---
        result = cq.Workplane("XY").box(rect_length, rect_width, rect_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        print(f"[Step 1 - Base rectangle] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base rectangle] Expected: {rect_length} x {rect_width} x {rect_height}")
        print(f"[Step 1 - Base rectangle] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base rectangle] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base rectangle] {'PASS' if abs(bb.xlen - rect_length) < 0.001 and abs(bb.ylen - rect_width) < 0.001 and abs(bb.zlen - rect_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add first cylinder on top of rectangle near one end ---
        # Cylinders sit on top of the base (Z from rect_height/2 to rect_height/2 + cyl_height)
        cyl1 = (
            cq.Workplane("XY")
            .workplane(offset=rect_height / 2.0)   # top face at z=0.01
            .center(cyl_x1, cyl_y)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 2 - Cylinder 1] BoundingBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 2 - Cylinder 1] Expected diameter={cyl_diameter}, height={cyl_height}")
        print(f"[Step 2 - Cylinder 1] Volume: {vol1:.6f} (expected: {expected_vol1:.6f})")
        print(f"[Step 2 - Cylinder 1] {'PASS' if abs(bb1.xlen - cyl_diameter) < 0.001 and abs(bb1.ylen - cyl_diameter) < 0.001 and abs(bb1.zlen - cyl_height) < 0.001 else 'MISMATCH: cylinder 1 dimensions wrong'}")
    
        # --- Step 3: Add second cylinder ---
        cyl2 = (
            cq.Workplane("XY")
            .workplane(offset=rect_height / 2.0)
            .center(cyl_x2, cyl_y)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 3 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        expected_vol2 = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 3 - Cylinder 2] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 3 - Cylinder 2] Expected diameter={cyl_diameter}, height={cyl_height}")
        print(f"[Step 3 - Cylinder 2] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 3 - Cylinder 2] {'PASS' if abs(bb2.xlen - cyl_diameter) < 0.001 and abs(bb2.ylen - cyl_diameter) < 0.001 and abs(bb2.zlen - cyl_height) < 0.001 else 'MISMATCH: cylinder 2 dimensions wrong'}")
    
        # --- Step 4: Union all parts ---
        result = result.union(cyl1).union(cyl2)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        base_vol = rect_length * rect_width * rect_height
        cyl_vol_each = math.pi * cyl_radius**2 * cyl_height
        expected_total_vol = base_vol + 2 * cyl_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"[Step 4 - Union] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 4 - Union] Expected overall: x<={rect_length}, y<={rect_width}, z={rect_height + cyl_height}")
        print(f"[Step 4 - Union] Volume: {vol:.6f} (expected ~{expected_total_vol:.6f})")
        print(f"[Step 4 - Union] Cylindrical faces: {cyl_faces} (2 cylinders touching => 3 cylindrical faces after union)")
        print(f"[Step 4 - Union] Total faces: {total_faces}")
        print(f"[Step 4 - Union] Z extent: {bb.zlen:.4f} (expected: {rect_height + cyl_height:.4f})")
        print(f"[Step 4 - Union] {'PASS' if abs(bb.zlen - (rect_height + cyl_height)) < 0.001 else 'MISMATCH: Z height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - rect_length) < TOL, \
            f"X length: expected {rect_length}, got {bb.xlen}"
        assert abs(bb.ylen - rect_width) < TOL, \
            f"Y width: expected {rect_width}, got {bb.ylen}"
        assert abs(bb.zlen - (rect_height + cyl_height)) < TOL, \
            f"Z height: expected {rect_height + cyl_height}, got {bb.zlen}"
    
        # Volume check: base + 2 cylinders (cylinders sit on top, no overlap with base)
        base_vol = rect_length * rect_width * rect_height
        cyl_vol_each = math.pi * cyl_radius**2 * cyl_height
        expected_total_vol = base_vol + 2 * cyl_vol_each
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.05, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical faces: two touching cylinders after union produce 3 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, \
            f"Cylindrical faces: expected at least 2 (for 2 cylinders), got {cyl_faces}"
    
        # Z extents: base centered at Z=0, so zmin=-0.01, zmax=0.01+0.04=0.05
        assert abs(bb.zmin - (-rect_height / 2.0)) < TOL, \
            f"Z min: expected {-rect_height/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (rect_height / 2.0 + cyl_height)) < TOL, \
            f"Z max: expected {rect_height/2.0 + cyl_height}, got {bb.zmax}"
    
        # Cylinders are on the positive Y end
        assert bb.ymax >= rect_width / 2.0 - TOL, \
            f"Y max should be at rectangle end: {bb.ymax}"
    
        # Check that a point inside cylinder 1 is inside the solid
        cyl1_center_z = rect_height / 2.0 + cyl_height / 2.0
        assert result.val().isInside((cyl_x1, cyl_y, cyl1_center_z)), \
            f"Point inside cylinder 1 should be inside solid"
        assert result.val().isInside((cyl_x2, cyl_y, cyl1_center_z)), \
            f"Point inside cylinder 2 should be inside solid"
    
        # Check that a point in the base center is inside the solid
        assert result.val().isInside((0, 0, 0)), \
            f"Point at base center should be inside solid"
    
        # Check that a point outside the solid is NOT inside
        assert not result.val().isInside((0, 0, rect_height / 2.0 + cyl_height + 0.01)), \
            f"Point above cylinders should be outside solid"
    
        print("[Final verification] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00986814/gpt_generated.stl')
