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
        length = 80.0       # long side (X)
        width  = 30.0       # short side (Y)
        height = 5.0        # extrusion height (small amount)
        hole_d = 5.0        # hole diameter
        hole_r = hole_d / 2.0
    
        # Holes aligned with the shorter side (Y), towards one end (X)
        # Place 3 holes spaced evenly along Y, near the -X end
        hole_x = -length/2 + 12.0   # towards the left/one side
        hole_y_spacing = width / 4.0  # spacing between holes along Y
        hole_positions = [
            (hole_x, -hole_y_spacing),
            (hole_x,  0.0),
            (hole_x,  hole_y_spacing),
        ]
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected: {length} x {width} x {height}")
        print(f"[Step 1 - Base plate] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base plate] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base plate] Volume check: {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Three holes aligned with the shorter side, towards one end ---
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(hole_positions)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = 3 * math.pi * hole_r**2 * height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"[Step 2 - Holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.4f} (expected ~{expected_vol2:.4f})")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 3)")
        print(f"[Step 2 - Holes] Total faces: {total_faces} (expected: 6 + 3*3 = 15 for box + 3 holes)")
        print(f"[Step 2 - Holes] BBox unchanged: {'PASS' if abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - width) < 0.01 and abs(bb2.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Volume check: {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Cylindrical faces: {'PASS' if cyl_faces == 3 else 'MISMATCH'}")
    
        # --- Debug: Verify hole positions using facesIntersectedByLine ---
        solid = result.val()
        for i, (hx, hy) in enumerate(hole_positions):
            # A vertical line through each hole center should intersect 2 faces (top + bottom of hole)
            # Actually for a through-hole, a line through the center hits the cylinder wall
            # Better: check that a point just inside the hole is NOT inside the solid
            test_point = (hx, hy, 0.0)
            inside = solid.isInside(test_point)
            print(f"[Step 2 - Hole {i+1}] Center ({hx:.1f}, {hy:.1f}, 0.0) isInside solid: {inside} (expected: False = hole exists)")
            print(f"[Step 2 - Hole {i+1}] {'PASS' if not inside else 'MISMATCH: point should be outside (in hole)'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        # Bounding box should match original plate dimensions
        assert abs(bb_f.xlen - length) < TOL, f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, f"Y width: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, f"Z height: expected {height}, got {bb_f.zlen}"
    
        # Volume: plate minus 3 cylindrical holes
        vol_f = result.val().Volume()
        hole_vol_f = 3 * math.pi * hole_r**2 * height
        expected_vol_f = length * width * height - hole_vol_f
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.01, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Exactly 3 cylindrical faces (one per hole)
        cyl_f = result.faces("%Cylinder").size()
        assert cyl_f == 3, f"Cylindrical faces: expected 3, got {cyl_f}"
    
        # Holes are through-holes: points at hole centers (mid-height) should be outside the solid
        solid_f = result.val()
        for i, (hx, hy) in enumerate(hole_positions):
            pt = (hx, hy, 0.0)
            assert not solid_f.isInside(pt), \
                f"Hole {i+1} center {pt} should be outside solid (inside hole), but isInside=True"
    
        # Holes are towards one side: all hole X positions should be in the left half
        assert hole_x < 0, f"Holes should be towards the -X side, but hole_x={hole_x}"
    
        # Holes are aligned with the shorter side: all holes share the same X coordinate
        for i, (hx, hy) in enumerate(hole_positions):
            assert abs(hx - hole_x) < TOL, \
                f"Hole {i+1} X position: expected {hole_x}, got {hx}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997373/gpt_generated.stl')
