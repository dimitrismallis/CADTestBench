import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        top_length = 80.0   # X dimension of tabletop
        top_width  = 50.0   # Y dimension of tabletop
        top_height = 5.0    # Z thickness of tabletop
    
        leg_size   = 5.0    # square leg cross-section (X and Y)
        leg_height = 40.0   # leg length (Z, downward)
    
        # Tabletop is centered at origin: X in [-40,40], Y in [-25,25], Z in [-2.5, 2.5]
        # Legs attach at bottom of tabletop (Z = -2.5) and go down to Z = -2.5 - 40 = -42.5
        # Leg centers (X): ±(top_length/2 - leg_size/2) = ±37.5
        # Leg centers (Y): ±(top_width/2  - leg_size/2) = ±22.5
        leg_x = top_length / 2 - leg_size / 2   # 37.5
        leg_y = top_width  / 2 - leg_size / 2   # 22.5
    
        # Bottom of tabletop in Z
        top_bottom_z = -top_height / 2           # -2.5
    
        # --- Step 1: Create the tabletop ---
        tabletop = cq.Workplane("XY").box(top_length, top_width, top_height)
    
        # --- Debug: Step 1 ---
        bb = tabletop.val().BoundingBox()
        vol = tabletop.val().Volume()
        expected_vol = top_length * top_width * top_height
        print(f"[Step 1 - Tabletop] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Tabletop] Expected:    x={top_length:.2f}, y={top_width:.2f}, z={top_height:.2f}")
        print(f"[Step 1 - Tabletop] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Tabletop] Faces: {tabletop.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Tabletop] {'PASS' if abs(bb.xlen - top_length) < 0.01 and abs(bb.ylen - top_width) < 0.01 and abs(bb.zlen - top_height) < 0.01 else 'MISMATCH: tabletop dimensions wrong'}")
    
        # --- Step 2: Create four legs ---
        # Each leg is a box of leg_size x leg_size x leg_height
        # Centered at (±leg_x, ±leg_y) in XY, and centered in Z at top_bottom_z - leg_height/2
        leg_center_z = top_bottom_z - leg_height / 2   # -2.5 - 20 = -22.5
    
        leg_positions = [
            ( leg_x,  leg_y),
            (-leg_x,  leg_y),
            ( leg_x, -leg_y),
            (-leg_x, -leg_y),
        ]
    
        legs = []
        for i, (lx, ly) in enumerate(leg_positions):
            leg = (
                cq.Workplane("XY")
                .box(leg_size, leg_size, leg_height,
                     centered=(True, True, True))
                .translate((lx, ly, leg_center_z))
            )
            legs.append(leg)
    
            # --- Debug: Step 2 (each leg) ---
            bb_leg = leg.val().BoundingBox()
            print(f"[Step 2 - Leg {i+1}] BoundingBox: "
                  f"x=[{bb_leg.xmin:.2f},{bb_leg.xmax:.2f}], "
                  f"y=[{bb_leg.ymin:.2f},{bb_leg.ymax:.2f}], "
                  f"z=[{bb_leg.zmin:.2f},{bb_leg.zmax:.2f}]")
            print(f"[Step 2 - Leg {i+1}] xlen={bb_leg.xlen:.2f}, ylen={bb_leg.ylen:.2f}, zlen={bb_leg.zlen:.2f}")
            print(f"[Step 2 - Leg {i+1}] Volume: {leg.val().Volume():.2f} (expected: {leg_size*leg_size*leg_height:.2f})")
            print(f"[Step 2 - Leg {i+1}] {'PASS' if abs(bb_leg.zmin - (top_bottom_z - leg_height)) < 0.01 and abs(bb_leg.zmax - top_bottom_z) < 0.01 else 'MISMATCH: leg Z position wrong'}")
    
        # --- Step 3: Union tabletop and all four legs ---
        result = tabletop
        for leg in legs:
            result = result.union(leg)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_top  = top_length * top_width * top_height
        expected_vol_legs = 4 * leg_size * leg_size * leg_height
        expected_vol_total = expected_vol_top + expected_vol_legs  # no overlap since legs flush at bottom
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Union] Expected BB: x={top_length:.2f}, y={top_width:.2f}, z={top_height + leg_height:.2f}")
        print(f"[Step 3 - Union] Volume: {vol:.2f}")
        print(f"[Step 3 - Union] Expected volume (approx): {expected_vol_total:.2f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Solids: {result.solids().size()}")
        print(f"[Step 3 - Union] BB Z range: [{bb.zmin:.2f}, {bb.zmax:.2f}]")
        print(f"[Step 3 - Union] Expected Z range: [{top_bottom_z - leg_height:.2f}, {top_height/2:.2f}]")
        z_ok = abs(bb.zmin - (top_bottom_z - leg_height)) < 0.01 and abs(bb.zmax - top_height/2) < 0.01
        x_ok = abs(bb.xlen - top_length) < 0.01
        y_ok = abs(bb.ylen - top_width) < 0.01
        print(f"[Step 3 - Union] {'PASS' if z_ok and x_ok and y_ok else 'MISMATCH: union bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - top_length) < TOL, \
            f"Overall X: expected {top_length}, got {bb.xlen}"
        assert abs(bb.ylen - top_width) < TOL, \
            f"Overall Y: expected {top_width}, got {bb.ylen}"
        assert abs(bb.zlen - (top_height + leg_height)) < TOL, \
            f"Overall Z: expected {top_height + leg_height}, got {bb.zlen}"
    
        # Z extents
        assert abs(bb.zmin - (top_bottom_z - leg_height)) < TOL, \
            f"Z min: expected {top_bottom_z - leg_height}, got {bb.zmin}"
        assert abs(bb.zmax - top_height / 2) < TOL, \
            f"Z max: expected {top_height/2}, got {bb.zmax}"
    
        # Volume check: tabletop + 4 legs (legs touch but don't overlap tabletop)
        vol = result.val().Volume()
        expected_vol = top_length * top_width * top_height + 4 * leg_size * leg_size * leg_height
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Single solid (fully unioned)
        assert result.solids().size() == 1, \
            f"Expected 1 solid after union, got {result.solids().size()}"
    
        # No cylindrical faces (all planar geometry)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        # Tabletop top face at Z = top_height/2
        top_faces = result.faces(">Z")
        top_bb = top_faces.val().BoundingBox()
        assert abs(top_bb.zmax - top_height / 2) < TOL, \
            f"Top face Z: expected {top_height/2}, got {top_bb.zmax}"
    
        # Bottom faces at Z = top_bottom_z - leg_height
        bot_faces = result.faces("<Z")
        bot_bb = bot_faces.val().BoundingBox()
        assert abs(bot_bb.zmin - (top_bottom_z - leg_height)) < TOL, \
            f"Bottom face Z: expected {top_bottom_z - leg_height}, got {bot_bb.zmin}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00001817/gpt_generated.stl')
