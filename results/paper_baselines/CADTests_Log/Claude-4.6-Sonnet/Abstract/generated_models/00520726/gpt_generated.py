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
        side = 8.0          # square side length (mm)
        height = 9.6        # extrusion height (~1.2x side, standard Lego brick)
        wall = 1.6          # wall thickness
        stud_radius = 2.4   # stud radius
        stud_height = height / 7.0  # ~1/7th of brick height
    
        # --- Step 1: Extrude a square to create the base brick body ---
        # Box: side x side x height, centered in XY, bottom at Z=0
        result = cq.Workplane("XY").box(side, side, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side * side * height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Base box] Expected: {side} x {side} x {height}")
        print(f"[Step 1 - Base box] Volume: {vol:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - side) < 0.01 and abs(bb.ylen - side) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Hollow out the box (shell), keeping the top face, removing bottom ---
        # Shell with negative thickness removes material inward; we open the bottom face
        result = result.faces("<Z").shell(-wall)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        # Expected volume: outer box - inner cavity
        # Inner cavity: (side - 2*wall) x (side - 2*wall) x (height - wall) starting from bottom
        inner_vol = (side - 2*wall) * (side - 2*wall) * (height - wall)
        expected_vol2 = expected_vol - inner_vol
        print(f"[Step 2 - Hollow shell] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Hollow shell] Volume: {vol2:.3f}, Expected approx: {expected_vol2:.3f}")
        print(f"[Step 2 - Hollow shell] Faces: {result.faces().size()}")
        print(f"[Step 2 - Hollow shell] {'PASS' if abs(bb2.xlen - side) < 0.01 and abs(bb2.ylen - side) < 0.01 and abs(bb2.zlen - height) < 0.01 else 'MISMATCH: bounding box changed unexpectedly'}")
    
        # --- Step 3: Add stud (cylinder) on top center ---
        # The stud is a circle extruded upward from the top face center
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(stud_radius)
            .extrude(stud_height)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        stud_vol = math.pi * stud_radius**2 * stud_height
        expected_vol3 = expected_vol2 + stud_vol
        print(f"[Step 3 - Stud] BoundingBox: x={bb3.xlen:.3f}, y={bb3.ylen:.3f}, z={bb3.zlen:.3f}")
        print(f"[Step 3 - Stud] Expected Z height: {height + stud_height:.3f}")
        print(f"[Step 3 - Stud] Volume: {vol3:.3f}, Expected approx: {expected_vol3:.3f}")
        print(f"[Step 3 - Stud] Cylindrical faces: {result.faces('%Cylinder').size()} (expected >= 1)")
        print(f"[Step 3 - Stud] Total faces: {result.faces().size()}")
        print(f"[Step 3 - Stud] Z extent: {bb3.zlen:.3f}, Expected: {height + stud_height:.3f}")
        print(f"[Step 3 - Stud] {'PASS' if abs(bb3.zlen - (height + stud_height)) < 0.1 else 'MISMATCH: Z height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.05
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - side) < TOL, f"X extent: expected {side}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - side) < TOL, f"Y extent: expected {side}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - (height + stud_height)) < TOL, \
            f"Z extent: expected {height + stud_height:.3f}, got {bb_final.zlen:.3f}"
    
        # Volume: shell + stud (approximate, within 10%)
        vol_final = result.val().Volume()
        assert vol_final > 0, f"Volume must be positive, got {vol_final}"
        # Shell volume should be less than solid box
        assert vol_final < expected_vol + stud_vol + 1.0, \
            f"Volume too large: {vol_final:.3f} vs expected max {expected_vol + stud_vol:.3f}"
        # Volume should be more than just the walls (at least 30% of solid)
        assert vol_final > 0.3 * expected_vol, \
            f"Volume too small (shell too thin?): {vol_final:.3f}"
    
        # Cylindrical faces: at least 1 for the stud outer surface
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face (stud), got {cyl_faces}"
    
        # Stud height check: top of stud should be at height + stud_height
        assert abs(bb_final.zmax - (height + stud_height)) < TOL, \
            f"Top Z: expected {height + stud_height:.3f}, got {bb_final.zmax:.3f}"
    
        # Bottom should be at Z=0
        assert abs(bb_final.zmin - 0.0) < TOL, \
            f"Bottom Z: expected 0.0, got {bb_final.zmin:.3f}"
    
        # Stud radius check: stud diameter should be <= side
        assert stud_radius * 2 <= side + TOL, \
            f"Stud diameter {stud_radius*2} exceeds brick side {side}"
    
        # Stud height should be ~1/7 of brick height
        assert abs(stud_height - height / 7.0) < TOL, \
            f"Stud height: expected {height/7.0:.3f}, got {stud_height:.3f}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Brick: {side}x{side}x{height}mm, Stud height: {stud_height:.3f}mm")
        print(f"[Final] Total height: {height + stud_height:.3f}mm")
        print(f"[Final] Volume: {vol_final:.3f} mm³")
        print(f"[Final] Cylindrical faces: {cyl_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520726/gpt_generated.stl')
