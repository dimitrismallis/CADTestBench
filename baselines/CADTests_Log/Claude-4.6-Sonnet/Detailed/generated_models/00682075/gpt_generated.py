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
        # --- Step 1: Define the staircase profile polygon ---
        # The profile is a closed 2D shape in the XY plane
        # Three steps stacked vertically:
        #   Step 1 (base):   x=[0, 0.75], y=[0, 0.5]
        #   Step 2 (middle): x=[0, 0.50], y=[0.5, 1.0]
        #   Step 3 (top):    x=[0, 0.25], y=[1.0, 1.5]
    
        # Polygon vertices (counter-clockwise when viewed from +Z):
        pts = [
            (0.00, 0.00),   # 0: bottom-left
            (0.75, 0.00),   # 1: bottom-right of step 1
            (0.75, 0.50),   # 2: top-right of step 1
            (0.50, 0.50),   # 3: inner corner step 1->2
            (0.50, 1.00),   # 4: top-right of step 2
            (0.25, 1.00),   # 5: inner corner step 2->3
            (0.25, 1.50),   # 6: top-right of step 3
            (0.00, 1.50),   # 7: top-left
        ]
    
        # Build the profile using lineTo and close()
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        bb = wire.BoundingBox()
        print(f"[Step 1 - Profile] BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}], y=[{bb.ymin:.4f}, {bb.ymax:.4f}]")
        print(f"[Step 1 - Profile] xlen={bb.xlen:.4f} (expected 0.75), ylen={bb.ylen:.4f} (expected 1.50)")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb.xlen - 0.75) < 0.001 and abs(bb.ylen - 1.50) < 0.001 else 'MISMATCH: profile bounds wrong'}")
    
        # --- Step 2: Extrude the profile by 0.25 units ---
        extruded = profile.extrude(0.25)
    
        # --- Debug: Step 2 ---
        bb2 = extruded.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected: x=0.75, y=1.50, z=0.25")
        vol = extruded.val().Volume()
        # Expected volume: sum of three step volumes
        # Step 1: 0.75 * 0.5 * 0.25 = 0.09375
        # Step 2: 0.50 * 0.5 * 0.25 = 0.0625
        # Step 3: 0.25 * 0.5 * 0.25 = 0.03125
        expected_vol = 0.75*0.5*0.25 + 0.50*0.5*0.25 + 0.25*0.5*0.25
        print(f"[Step 2 - Extrude] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Face count: {extruded.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb2.xlen - 0.75) < 0.001 and abs(bb2.ylen - 1.50) < 0.001 and abs(bb2.zlen - 0.25) < 0.001 else 'MISMATCH: extrude bounds wrong'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH'}")
    
        # --- Step 3: Translate to (0.375, -0.25, -0.020659) ---
        # The current solid is at x=[0,0.75], y=[0,1.5], z=[0,0.25]
        # After translation: x=[0.375, 1.125], y=[-0.25, 1.25], z=[-0.020659, 0.229341]
        result = extruded.translate((0.375, -0.25, -0.020659))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Translate] BoundingBox:")
        print(f"  x: [{bb3.xmin:.6f}, {bb3.xmax:.6f}] len={bb3.xlen:.6f}")
        print(f"  y: [{bb3.ymin:.6f}, {bb3.ymax:.6f}] len={bb3.ylen:.6f}")
        print(f"  z: [{bb3.zmin:.6f}, {bb3.zmax:.6f}] len={bb3.zlen:.6f}")
        expected_xmin = 0.375
        expected_xmax = 0.375 + 0.75
        expected_ymin = -0.25
        expected_ymax = -0.25 + 1.50
        expected_zmin = -0.020659
        expected_zmax = -0.020659 + 0.25
        print(f"  Expected x: [{expected_xmin:.6f}, {expected_xmax:.6f}]")
        print(f"  Expected y: [{expected_ymin:.6f}, {expected_ymax:.6f}]")
        print(f"  Expected z: [{expected_zmin:.6f}, {expected_zmax:.6f}]")
        vol3 = result.val().Volume()
        print(f"[Step 3 - Translate] Volume: {vol3:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb3.xmin - expected_xmin) < 0.001 and abs(bb3.ymin - expected_ymin) < 0.001 and abs(bb3.zmin - expected_zmin) < 0.001 else 'MISMATCH: translation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - 0.75) < TOL, f"X length: expected 0.75, got {bb_f.xlen:.6f}"
        assert abs(bb_f.ylen - 1.50) < TOL, f"Y length: expected 1.50, got {bb_f.ylen:.6f}"
        assert abs(bb_f.zlen - 0.25) < TOL, f"Z length: expected 0.25, got {bb_f.zlen:.6f}"
    
        # Position checks after translation
        assert abs(bb_f.xmin - 0.375) < TOL, f"X min: expected 0.375, got {bb_f.xmin:.6f}"
        assert abs(bb_f.ymin - (-0.25)) < TOL, f"Y min: expected -0.25, got {bb_f.ymin:.6f}"
        assert abs(bb_f.zmin - (-0.020659)) < TOL, f"Z min: expected -0.020659, got {bb_f.zmin:.6f}"
    
        # Volume check
        expected_vol_final = 0.75*0.5*0.25 + 0.50*0.5*0.25 + 0.25*0.5*0.25
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) < TOL, f"Volume: expected {expected_vol_final:.6f}, got {actual_vol:.6f}"
    
        # Face count: staircase profile extruded
        # Front face (staircase polygon): 1
        # Back face (staircase polygon): 1
        # Side faces: 8 segments in profile -> 8 rectangular side faces
        # Total: 2 + 8 = 10 faces
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count} (expected 10)")
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        # Check that the solid contains a point inside step 1 (base, widest part)
        # After translation, step 1 occupies x=[0.375, 1.125], y=[-0.25, 0.25], z=[-0.020659, 0.229341]
        # A point inside step 1: (0.9, 0.0, 0.1)
        solid_shape = result.val()
        pt_step1 = cq.Vector(0.9, 0.0, 0.1)
        assert solid_shape.isInside(pt_step1), f"Point {pt_step1} should be inside step 1"
    
        # Check that a point outside the narrowest step is NOT inside
        # Step 3 (top) occupies x=[0.375, 0.625], y=[0.75, 1.25], z=[-0.020659, 0.229341]
        # A point at x=0.8, y=1.0 should be outside (beyond step 3 width)
        pt_outside = cq.Vector(0.8, 1.0, 0.1)
        assert not solid_shape.isInside(pt_outside), f"Point {pt_outside} should be outside the pedestal"
    
        print("[Final] All assertions passed!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00682075/gpt_generated.stl')
