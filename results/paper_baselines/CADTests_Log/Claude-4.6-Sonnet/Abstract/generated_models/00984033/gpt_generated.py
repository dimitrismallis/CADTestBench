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
        plate_length = 200.0   # X dimension
        plate_width  = 100.0   # Y dimension
        plate_thick  = 5.0     # Z dimension
    
        hole_diameter = 10.0   # diameter of each circular cutout
        hole_radius   = hole_diameter / 2.0
    
        # Hole centers: near top-left corner, aligned along X (length direction)
        # Plate X range: [-100, 100], Y range: [-50, 50]
        # Top-left corner: X=-100, Y=50
        # Place holes near top-left: Y = 30 (20mm from top edge)
        # X positions: -70, -50, -30 (30mm from left edge, then 20mm spacing)
        hole_y      = 30.0
        hole_x_start = -70.0
        hole_spacing = 20.0
        hole_positions = [
            (hole_x_start + i * hole_spacing, hole_y)
            for i in range(3)
        ]
    
        # --- Step 1: Create the base rectangular plate ---
        result = cq.Workplane("XY").box(plate_length, plate_width, plate_thick)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_length * plate_width * plate_thick
        print(f"[Step 1 - Base Plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Plate] Expected:    x={plate_length:.2f}, y={plate_width:.2f}, z={plate_thick:.2f}")
        print(f"[Step 1 - Base Plate] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base Plate] Faces: {result.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base Plate] {'PASS' if abs(bb.xlen - plate_length) < 0.01 and abs(bb.ylen - plate_width) < 0.01 and abs(bb.zlen - plate_thick) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut three circular holes near top-left, along the length ---
        # Use pushPoints to place hole centers, then cutThruAll
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(hole_positions)
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol_each = math.pi * hole_radius**2 * plate_thick
        expected_vol2 = expected_vol - 3 * hole_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected 3, one per hole)")
        print(f"[Step 2 - Holes] Total faces: {result.faces().size()} (expected 6 + 3*2 = 12 for 3 through-holes)")
        print(f"[Step 2 - Holes] Volume PASS: {abs(vol2 - expected_vol2) < 0.5}")
        print(f"[Step 2 - Holes] Cyl faces {'PASS' if cyl_faces == 3 else 'MISMATCH: expected 3 cylindrical faces'}")
    
        # --- Step 3: Verify hole positions by checking geometry ---
        # Check that the solid is NOT present at hole centers (holes go through)
        solid = result.val()
        for i, (hx, hy) in enumerate(hole_positions):
            # Point inside the hole (at mid-thickness)
            pt_inside_hole = (hx, hy, 0.0)
            # Point just outside the hole radius (should be inside solid)
            pt_outside_hole = (hx + hole_radius + 1.0, hy, 0.0)
            inside_hole = solid.isInside(pt_inside_hole)
            outside_hole = solid.isInside(pt_outside_hole)
            print(f"[Step 3 - Hole {i+1}] Center ({hx:.1f}, {hy:.1f}, 0): isInside={inside_hole} (expected False - it's a hole)")
            print(f"[Step 3 - Hole {i+1}] Near ({hx + hole_radius + 1.0:.1f}, {hy:.1f}, 0): isInside={outside_hole} (expected True - solid material)")
    
        # Check that holes are in the top-left region
        print(f"[Step 3 - Position] Hole Y={hole_y:.1f} (top-left region, plate top edge at Y=50.0)")
        print(f"[Step 3 - Position] Hole X range: {hole_x_start:.1f} to {hole_x_start + 2*hole_spacing:.1f} (left region, plate left edge at X=-100.0)")
        print(f"[Step 3 - Position] Holes are in top-left: {'PASS' if hole_y > 0 and hole_x_start < 0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box should match the plate (holes don't change outer dimensions)
        assert abs(bb_final.xlen - plate_length) < TOL, \
            f"X length: expected {plate_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - plate_width) < TOL, \
            f"Y width: expected {plate_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - plate_thick) < TOL, \
            f"Z thickness: expected {plate_thick}, got {bb_final.zlen}"
    
        # Volume: plate minus 3 cylindrical holes
        vol_final = result.val().Volume()
        hole_vol_total = 3 * math.pi * hole_radius**2 * plate_thick
        expected_vol_final = plate_length * plate_width * plate_thick - hole_vol_total
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # Exactly 3 cylindrical faces (one per hole)
        assert result.faces("%Cylinder").size() == 3, \
            f"Cylindrical faces: expected 3, got {result.faces('%Cylinder').size()}"
    
        # Total faces: 6 (box) + 3 (cylinder walls) + 3*2 (top/bottom rings) = 12
        # Actually: 2 flat faces (top/bottom) each have 3 holes punched = still 2 faces but with holes
        # So: 2 (top/bottom) + 4 (sides) + 3 (cylinder walls) = 9 faces
        total_faces = result.faces().size()
        assert total_faces == 9, \
            f"Total faces: expected 9, got {total_faces}"
    
        # Holes should be through-holes: points at hole centers should be outside the solid
        solid_final = result.val()
        for i, (hx, hy) in enumerate(hole_positions):
            assert not solid_final.isInside((hx, hy, 0.0)), \
                f"Hole {i+1} at ({hx}, {hy}, 0): expected point to be outside solid (inside hole)"
    
        # Holes are in the top-left region: Y > 0 (top half), X < 0 (left half)
        assert hole_y > 0, f"Holes should be in top half (Y>0), got hole_y={hole_y}"
        assert hole_x_start < 0, f"Holes should start in left half (X<0), got hole_x_start={hole_x_start}"
        assert hole_x_start + 2 * hole_spacing < 0, \
            f"All holes should be in left half (X<0), rightmost hole X={hole_x_start + 2*hole_spacing}"
    
        # Holes are symmetric among themselves: equal spacing
        for i in range(1, 3):
            x_prev = hole_positions[i-1][0]
            x_curr = hole_positions[i][0]
            assert abs((x_curr - x_prev) - hole_spacing) < TOL, \
                f"Hole spacing {i}: expected {hole_spacing}, got {x_curr - x_prev}"
    
        # All holes at same Y (aligned along length)
        for i, (hx, hy) in enumerate(hole_positions):
            assert abs(hy - hole_y) < TOL, \
                f"Hole {i+1} Y: expected {hole_y}, got {hy}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00984033/gpt_generated.stl')
