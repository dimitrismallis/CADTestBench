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
        base_length = 100.0   # X
        base_width  = 60.0    # Y
        base_height = 5.0     # Z (slight extrusion)
    
        cut_length  = 30.0    # X - cut-out length (at midpoint of base length)
        cut_width   = 60.0    # Y - cut-out spans full width
        cut_height  = 2.0     # Z - cut-out height
    
        # Mid-height of base = 0 (centered). "Slightly above" = +0.5 from mid
        # Base spans Z: -2.5 to +2.5
        # Cut-out bottom at Z = +0.5, top at Z = +2.5 (cut_height = 2.0)
        cut_z_bottom = 0.5
        cut_z_center = cut_z_bottom + cut_height / 2.0  # = 1.5
    
        # --- Step 1: Base rectangle extruded ---
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = base_length * base_width * base_height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base box] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 1 - Base box] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base box] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base box] Z range: {bb.zmin:.2f} to {bb.zmax:.2f} (expected: -2.50 to 2.50)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - base_length) < 0.01 and abs(bb.ylen - base_width) < 0.01 and abs(bb.zlen - base_height) < 0.01 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Create rectangular cut-out ---
        # The cut-out is centered at X=0 (midpoint of length), Y=0, Z=cut_z_center
        # We use a box on a workplane offset to cut_z_center, then subtract
        cut_box = cq.Workplane("XY", origin=(0, 0, cut_z_center)).box(
            cut_length, cut_width, cut_height, centered=True
        )
    
        # --- Debug: Step 2 (cut box before subtraction) ---
        bb_cut = cut_box.val().BoundingBox()
        print(f"\n[Step 2 - Cut box] BoundingBox: x={bb_cut.xlen:.2f}, y={bb_cut.ylen:.2f}, z={bb_cut.zlen:.2f}")
        print(f"[Step 2 - Cut box] Z range: {bb_cut.zmin:.2f} to {bb_cut.zmax:.2f} (expected: {cut_z_bottom:.2f} to {cut_z_bottom + cut_height:.2f})")
        print(f"[Step 2 - Cut box] Center X: {bb_cut.xmin + bb_cut.xlen/2:.2f} (expected: 0.00 = midpoint of length)")
        print(f"[Step 2 - Cut box] {'PASS' if abs(bb_cut.xlen - cut_length) < 0.01 and abs(bb_cut.ylen - cut_width) < 0.01 and abs(bb_cut.zlen - cut_height) < 0.01 else 'MISMATCH: cut box dimensions wrong'}")
    
        # --- Step 3: Subtract cut-out from base ---
        result = base.cut(cut_box)
    
        # --- Debug: Step 3 ---
        bb_r = result.val().BoundingBox()
        vol_r = result.val().Volume()
        # Volume = base - cut (cut is fully inside base in X and Y, partially in Z)
        # Cut-out top = 2.5 = base top, so cut goes from 0.5 to 2.5 (fully inside base Z range)
        expected_vol_result = expected_vol - (cut_length * cut_width * cut_height)
        print(f"\n[Step 3 - After cut] BoundingBox: x={bb_r.xlen:.2f}, y={bb_r.ylen:.2f}, z={bb_r.zlen:.2f}")
        print(f"[Step 3 - After cut] Expected BB: x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 3 - After cut] Volume: {vol_r:.2f} (expected: {expected_vol_result:.2f})")
        print(f"[Step 3 - After cut] Faces: {result.faces().size()}")
        print(f"[Step 3 - After cut] Planar faces: {result.faces('%Plane').size()}")
        # The cut-out creates additional planar faces: original 6 + 4 new walls + 1 bottom of cut = 11
        # But top face is split into 2 (left and right of cut), so: 6 - 1 + 2 + 4 + 1 = 12
        print(f"[Step 3 - After cut] {'PASS' if abs(bb_r.xlen - base_length) < 0.01 and abs(bb_r.ylen - base_width) < 0.01 and abs(bb_r.zlen - base_height) < 0.01 else 'MISMATCH: result bounding box wrong'}")
        print(f"[Step 3 - After cut] Volume check: {'PASS' if abs(vol_r - expected_vol_result) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Verify cut-out position ---
        # Check that a point inside the cut-out region is NOT inside the solid
        # Point at center of cut-out: (0, 0, 1.5)
        shape = result.val()
        pt_in_cut = cq.Vector(0, 0, 1.5)
        pt_in_base = cq.Vector(40, 0, 0)   # far from cut, inside base
        pt_below_cut = cq.Vector(0, 0, 0)  # below cut (inside base, below cut-out)
        print(f"\n[Step 3 - Position checks]")
        print(f"  Point (0,0,1.5) in cut-out region - isInside: {shape.isInside(pt_in_cut)} (expected: False - it's cut out)")
        print(f"  Point (40,0,0) far from cut - isInside: {shape.isInside(pt_in_base)} (expected: True - solid base)")
        print(f"  Point (0,0,0) below cut - isInside: {shape.isInside(pt_below_cut)} (expected: True - solid below cut)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        # 1. Overall bounding box matches base dimensions
        assert abs(bb_f.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - base_width) < TOL, \
            f"Y width: expected {base_width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - base_height) < TOL, \
            f"Z height: expected {base_height}, got {bb_f.zlen}"
    
        # 2. Base is centered at origin in X and Y
        assert abs(bb_f.xmin + base_length / 2) < TOL, \
            f"X min: expected {-base_length/2}, got {bb_f.xmin}"
        assert abs(bb_f.ymin + base_width / 2) < TOL, \
            f"Y min: expected {-base_width/2}, got {bb_f.ymin}"
    
        # 3. Volume = base volume - cut-out volume
        expected_vol_final = base_length * base_width * base_height - cut_length * cut_width * cut_height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) < 0.5, \
            f"Volume: expected {expected_vol_final:.2f}, got {actual_vol:.2f}"
    
        # 4. Cut-out is at midpoint of length (X=0) — check symmetry
        # The center of mass in X should be 0 (symmetric cut)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X: expected 0 (symmetric), got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y: expected 0 (symmetric), got {com.y:.4f}"
    
        # 5. Cut-out is above mid-height: point at (0, 0, 1.5) should be outside (cut away)
        assert not result.val().isInside(cq.Vector(0, 0, 1.5)), \
            "Point (0,0,1.5) should be inside the cut-out (not solid)"
    
        # 6. Point below cut-out at (0, 0, 0) should be inside solid
        assert result.val().isInside(cq.Vector(0, 0, 0)), \
            "Point (0,0,0) should be inside the solid (below cut-out)"
    
        # 7. Point far from cut at (40, 0, 0) should be inside solid
        assert result.val().isInside(cq.Vector(40, 0, 0)), \
            "Point (40,0,0) should be inside the solid (away from cut-out)"
    
        # 8. Cut-out is at midpoint of length: points at (±40, 0, 1.5) should be solid (outside cut X range)
        assert result.val().isInside(cq.Vector(40, 0, 1.5)), \
            "Point (40,0,1.5) should be inside solid (outside cut-out X range)"
        assert result.val().isInside(cq.Vector(-40, 0, 1.5)), \
            "Point (-40,0,1.5) should be inside solid (outside cut-out X range)"
    
        # 9. Cut-out bottom is slightly above mid-height: point at (0, 0, 0.3) should be solid
        assert result.val().isInside(cq.Vector(0, 0, 0.3)), \
            "Point (0,0,0.3) should be inside solid (below cut-out bottom at z=0.5)"
    
        # 10. Face count: should be more than 6 (cut-out adds faces)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count: expected > 6 (cut-out adds faces), got {face_count}"
    
        print(f"\n[Final verification] All assertions PASSED")
        print(f"  Base: {base_length} x {base_width} x {base_height} mm")
        print(f"  Cut-out: {cut_length} x {cut_width} x {cut_height} mm at X=0 (mid-length), Z={cut_z_bottom} to {cut_z_bottom+cut_height} (above mid-height)")
        print(f"  Volume: {actual_vol:.2f} mm³")
        print(f"  Faces: {face_count}")
        print(f"  Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00002298/gpt_generated.stl')
