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
        base_length = 80.0   # X direction
        base_width  = 40.0   # Y direction
        tier_height = 10.0   # Z height per tier
        upper_width = 20.0   # Y direction for upper tier (half of base_width)
        hole_dia    = 10.0   # diameter of through-hole
        hole_radius = hole_dia / 2.0
    
        # --- Step 1: Base rectangle extruded ---
        # Box centered in X and Y, starting at Z=0: X: -40..40, Y: -20..20, Z: 0..10
        result = (
            cq.Workplane("XY")
            .box(base_length, base_width, tier_height, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_length * base_width * tier_height
        print(f"[Step 1 - Base rect] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base rect] Expected: {base_length} x {base_width} x {tier_height}")
        print(f"[Step 1 - Base rect] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base rect] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base rect] Z range: {bb.zmin:.2f} to {bb.zmax:.2f}")
        print(f"[Step 1 - Base rect] Y range: {bb.ymin:.2f} to {bb.ymax:.2f}")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb.xlen - base_length) < 0.01 and abs(bb.ylen - base_width) < 0.01 and abs(bb.zlen - tier_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Upper tier rectangle ---
        # Upper tier: same length (80), smaller width (20), same height (10)
        # Placed at +Y end of base: Y from 0 to 20, on top of base Z: 10..20
        # Center of upper tier: X=0, Y=10, Z starts at 10
        upper_tier = (
            cq.Workplane(cq.Plane(origin=(0, upper_width / 2, tier_height),
                                  xDir=(1, 0, 0),
                                  normal=(0, 0, 1)))
            .box(base_length, upper_width, tier_height, centered=(True, True, False))
        )
    
        # --- Debug: Upper tier before union ---
        bb_ut = upper_tier.val().BoundingBox()
        print(f"[Step 2 - Upper tier alone] BoundingBox: x={bb_ut.xlen:.2f}, y={bb_ut.ylen:.2f}, z={bb_ut.zlen:.2f}")
        print(f"[Step 2 - Upper tier alone] Z range: {bb_ut.zmin:.2f} to {bb_ut.zmax:.2f}")
        print(f"[Step 2 - Upper tier alone] Y range: {bb_ut.ymin:.2f} to {bb_ut.ymax:.2f}")
        print(f"[Step 2 - Upper tier alone] X range: {bb_ut.xmin:.2f} to {bb_ut.xmax:.2f}")
        print(f"[Step 2 - Upper tier alone] {'PASS' if abs(bb_ut.zmin - tier_height) < 0.01 and abs(bb_ut.zmax - 2*tier_height) < 0.01 and abs(bb_ut.ymin - 0.0) < 0.01 and abs(bb_ut.ymax - upper_width) < 0.01 else 'MISMATCH: upper tier placement wrong'}")
    
        # Union the upper tier with the base
        result = result.union(upper_tier)
    
        # --- Debug: Step 2 after union ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_step2 = (base_length * base_width * tier_height) + (base_length * upper_width * tier_height)
        print(f"[Step 2 - After union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - After union] Expected BB: {base_length} x {base_width} x {tier_height*2}")
        print(f"[Step 2 - After union] Volume: {vol:.2f}, Expected: {expected_vol_step2:.2f}")
        print(f"[Step 2 - After union] Faces: {result.faces().size()}")
        print(f"[Step 2 - After union] Z range: {bb.zmin:.2f} to {bb.zmax:.2f}")
        print(f"[Step 2 - After union] Y range: {bb.ymin:.2f} to {bb.ymax:.2f}")
        print(f"[Step 2 - After union] {'PASS' if abs(bb.xlen - base_length) < 0.01 and abs(bb.ylen - base_width) < 0.01 and abs(bb.zlen - tier_height*2) < 0.01 and abs(vol - expected_vol_step2) < 1.0 else 'MISMATCH: union wrong'}")
    
        # --- Step 3: Circular hole through center of upper tier ---
        # Upper tier center in XY: X=0, Y=10 (midpoint of Y: 0..20)
        # Hole must pass through BOTH tiers: Z from 0 to 20 (total 20mm)
        # Strategy: build a cylinder at the exact position and subtract it
        # Cylinder center at (0, 10, 10) — middle of the full 20mm height
        # Cylinder height = 2*tier_height + 2 (extra to ensure full cut through)
        cut_height = 2 * tier_height + 2.0  # slightly oversized to guarantee full cut
        hole_cyl = (
            cq.Workplane(cq.Plane(origin=(0, upper_width / 2, -1.0),
                                  xDir=(1, 0, 0),
                                  normal=(0, 0, 1)))
            .circle(hole_radius)
            .extrude(cut_height)
        )
    
        # --- Debug: Cylinder before cut ---
        bb_cyl = hole_cyl.val().BoundingBox()
        print(f"[Step 3 - Cylinder] BoundingBox: x={bb_cyl.xlen:.2f}, y={bb_cyl.ylen:.2f}, z={bb_cyl.zlen:.2f}")
        print(f"[Step 3 - Cylinder] Z range: {bb_cyl.zmin:.2f} to {bb_cyl.zmax:.2f}")
        print(f"[Step 3 - Cylinder] Y center: {(bb_cyl.ymin + bb_cyl.ymax)/2:.2f} (expected {upper_width/2:.2f})")
        print(f"[Step 3 - Cylinder] X center: {(bb_cyl.xmin + bb_cyl.xmax)/2:.2f} (expected 0.0)")
        print(f"[Step 3 - Cylinder] {'PASS' if abs(bb_cyl.zmin - (-1.0)) < 0.01 and abs(bb_cyl.zmax - (2*tier_height+1.0)) < 0.01 else 'MISMATCH: cylinder placement wrong'}")
    
        # Cut the cylinder from the staircase solid
        result = result.cut(hole_cyl)
    
        # --- Debug: Step 3 after cut ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_vol = math.pi * hole_radius ** 2 * (2 * tier_height)
        expected_vol = expected_vol_step2 - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Hole] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 3 - Hole] Volume diff: {abs(vol - expected_vol):.4f}")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces == 1 and abs(vol - expected_vol) < 1.0 else 'MISMATCH'}")
    
        # Check hole passes through by testing points inside the hole axis
        solid = result.val()
        cx, cy = 0.0, upper_width / 2  # (0, 10)
        pt_top    = (cx, cy, tier_height * 2 - 0.5)   # near top, inside hole
        pt_mid    = (cx, cy, tier_height)               # at tier boundary
        pt_bottom = (cx, cy, 0.5)                       # near bottom, inside hole
        print(f"[Step 3 - Hole] Point near top {pt_top} is outside solid: {not solid.isInside(pt_top)} (expected True)")
        print(f"[Step 3 - Hole] Point at mid  {pt_mid} is outside solid: {not solid.isInside(pt_mid)} (expected True)")
        print(f"[Step 3 - Hole] Point near bot {pt_bottom} is outside solid: {not solid.isInside(pt_bottom)} (expected True)")
    
        # Staircase check
        pt_stair = (0.0, -10.0, 15.0)
        pt_base  = (0.0, -10.0, 5.0)
        print(f"[Step 3 - Staircase] Point {pt_stair} outside solid: {not solid.isInside(pt_stair)} (expected True)")
        print(f"[Step 3 - Staircase] Point {pt_base} inside solid: {solid.isInside(pt_base)} (expected True)")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb.xlen}"
        assert abs(bb.ylen - base_width) < TOL, \
            f"Y length: expected {base_width}, got {bb.ylen}"
        assert abs(bb.zlen - 2 * tier_height) < TOL, \
            f"Z length: expected {2*tier_height}, got {bb.zlen}"
    
        # Z range
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - 2 * tier_height) < TOL, \
            f"Z max: expected {2*tier_height}, got {bb.zmax}"
    
        # Y range
        assert abs(bb.ymin - (-base_width / 2)) < TOL, \
            f"Y min: expected {-base_width/2}, got {bb.ymin}"
        assert abs(bb.ymax - (base_width / 2)) < TOL, \
            f"Y max: expected {base_width/2}, got {bb.ymax}"
    
        # Volume check (2% tolerance)
        hole_vol = math.pi * hole_radius ** 2 * (2 * tier_height)
        expected_vol = (base_length * base_width * tier_height) + \
                       (base_length * upper_width * tier_height) - hole_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Hole passes through both tiers
        solid = result.val()
        cx, cy = 0.0, upper_width / 2
        assert not solid.isInside((cx, cy, tier_height * 2 - 0.5)), \
            f"Top of hole ({cx},{cy},{tier_height*2-0.5}) should be outside solid"
        assert not solid.isInside((cx, cy, 0.5)), \
            f"Bottom of hole ({cx},{cy},0.5) should be outside solid"
        assert not solid.isInside((cx, cy, tier_height)), \
            f"Mid of hole ({cx},{cy},{tier_height}) should be outside solid"
    
        # Staircase geometry
        assert not solid.isInside((0.0, -10.0, 15.0)), \
            "Point at upper Z but -Y side should be outside solid (staircase check failed)"
        assert solid.isInside((0.0, -10.0, 5.0)), \
            "Point at base Z on -Y side should be inside solid (base check failed)"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998843/gpt_generated.stl')
