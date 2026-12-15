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
        # Parameters
        base_length = 0.75      # length of U base (X direction)
        u_width = 0.3           # depth of bracket (Y direction, extrusion depth)
        wall_thickness = 0.075  # thickness of U walls in X
        base_height = 0.15      # height of base bar (Z)
        total_height = 0.45     # total height of bracket (Z)
        arm_height = total_height - base_height  # 0.30
        cap_extra = 0.45        # cap wider than u_width by this amount
        cap_width = u_width + cap_extra  # 0.75 (Y direction)
        cap_height = base_height  # 0.15
    
        # Strategy: Build the U-shaped bracket as a 2D profile in XZ plane,
        # extruded in Y direction. The U opens in the +X/-X direction (between arms).
        # 
        # Profile (XZ plane, viewed from front):
        # - Base bar: full width (base_length=0.75) x base_height (0.15) at bottom
        # - Left arm: wall_thickness (0.075) x arm_height (0.30) on left side
        # - Right arm: wall_thickness (0.075) x arm_height (0.30) on right side
        # - Cap: base_length (0.75) x cap_height (0.15) at top
        # 
        # The U opening is the space between the arms: 
        #   x from -base_length/2+wall_thickness to +base_length/2-wall_thickness
        #   z from base_height to total_height-cap_height
        #   = x from -0.300 to +0.300, z from 0.15 to 0.30
        #
        # This profile is extruded in Y by u_width (0.3).
        # The cap is wider in Y: extruded by cap_width (0.75), centered in Y.
        #
        # Build as: U-frame extruded by u_width, PLUS cap extruded by cap_width.
    
        # --- Step 1: Build the U-frame profile (XZ plane) and extrude in Y ---
        # U-frame = base bar + left arm + right arm (no cap yet)
        # Profile in XZ: 
        #   Outer rect: base_length x total_height
        #   Inner cutout: (base_length - 2*wall_thickness) x arm_height, at top
        # 
        # Draw the U profile as a closed wire in XZ plane:
        # Points (x, z) going around the U shape:
        # Start at bottom-left corner, go clockwise:
        # (-0.375, 0) -> (0.375, 0) -> (0.375, 0.45) -> (0.300, 0.45) ->
        # (0.300, 0.15) -> (-0.300, 0.15) -> (-0.300, 0.45) -> (-0.375, 0.45) -> close
    
        half_len = base_length / 2       # 0.375
        inner_half = half_len - wall_thickness  # 0.300
    
        # Build U profile on XZ plane (Y is extrusion direction)
        u_profile = (
            cq.Workplane("XZ")
            .moveTo(-half_len, 0)
            .lineTo(half_len, 0)
            .lineTo(half_len, total_height)
            .lineTo(inner_half, total_height)
            .lineTo(inner_half, base_height)
            .lineTo(-inner_half, base_height)
            .lineTo(-inner_half, total_height)
            .lineTo(-half_len, total_height)
            .close()
            .extrude(u_width)
        )
    
        # --- Debug: Step 1 ---
        bb1 = u_profile.val().BoundingBox()
        print(f"[Step 1 - U frame] BoundingBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - U frame] X range: {bb1.xmin:.4f} to {bb1.xmax:.4f}")
        print(f"[Step 1 - U frame] Y range: {bb1.ymin:.4f} to {bb1.ymax:.4f}")
        print(f"[Step 1 - U frame] Z range: {bb1.zmin:.4f} to {bb1.zmax:.4f}")
        print(f"[Step 1 - U frame] Expected: x={base_length}, y={u_width}, z={total_height}")
        vol1 = u_profile.val().Volume()
        # Expected volume: outer rect - inner cutout
        vol_outer = base_length * total_height * u_width
        vol_inner = (base_length - 2*wall_thickness) * arm_height * u_width
        vol_u_expected = vol_outer - vol_inner
        print(f"[Step 1 - U frame] Volume: {vol1:.6f} (expected: {vol_u_expected:.6f})")
        print(f"[Step 1 - U frame] Faces: {u_profile.faces().size()}")
        pass1 = (abs(bb1.xlen - base_length) < 0.001 and abs(bb1.ylen - u_width) < 0.001 
                 and abs(bb1.zlen - total_height) < 0.001)
        print(f"[Step 1 - U frame] {'PASS' if pass1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Build the cap (wider in Y, at top of bracket) ---
        # Cap: base_length x cap_width x cap_height
        # z from (total_height - cap_height) to total_height = 0.30 to 0.45
        # Centered in Y (y from -cap_width/2 to cap_width/2)
        cap_z_start = total_height - cap_height  # 0.30
        cap = (cq.Workplane("XY")
               .transformed(offset=cq.Vector(0, 0, cap_z_start))
               .box(base_length, cap_width, cap_height, centered=(True, True, False)))
    
        # --- Debug: Step 2 ---
        bb2 = cap.val().BoundingBox()
        print(f"[Step 2 - Cap] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Cap] Z range: {bb2.zmin:.4f} to {bb2.zmax:.4f}")
        print(f"[Step 2 - Cap] Y range: {bb2.ymin:.4f} to {bb2.ymax:.4f}")
        print(f"[Step 2 - Cap] Expected: {base_length} x {cap_width} x {cap_height}, z={cap_z_start} to {total_height}")
        pass2 = (abs(bb2.xlen - base_length) < 0.001 and abs(bb2.ylen - cap_width) < 0.001 
                 and abs(bb2.zlen - cap_height) < 0.001)
        print(f"[Step 2 - Cap] {'PASS' if pass2 else 'MISMATCH: cap dimensions wrong'}")
    
        # --- Step 3: Union U-frame and cap ---
        result = u_profile.union(cap)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Union] Z range: {bb3.zmin:.4f} to {bb3.zmax:.4f}")
        print(f"[Step 3 - Union] Y range: {bb3.ymin:.4f} to {bb3.ymax:.4f}")
        print(f"[Step 3 - Union] Expected: x={base_length}, y={cap_width}, z={total_height}")
        vol3 = result.val().Volume()
        print(f"[Step 3 - Union] Volume: {vol3:.6f}")
        # Expected: U frame + cap - overlap (cap overlaps top of U frame)
        vol_cap = base_length * cap_width * cap_height
        vol_u_top = base_length * u_width * cap_height  # top portion of U frame (full width, u_width deep)
        # Actually the U frame top is two arms: 2 * wall_thickness * u_width * cap_height
        vol_arm_top = 2 * wall_thickness * u_width * cap_height
        vol_expected_total = vol_u_expected + vol_cap - vol_arm_top
        print(f"[Step 3 - Union] Expected volume (approx): {vol_expected_total:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        pass3 = (abs(bb3.xlen - base_length) < 0.001 and abs(bb3.ylen - cap_width) < 0.001 
                 and abs(bb3.zlen - total_height) < 0.001)
        print(f"[Step 3 - Union] {'PASS' if pass3 else 'MISMATCH: overall dimensions wrong'}")
    
        # --- Debug: Probe points ---
        solid = result.val()
        # U opening: x=0, y=0, z=0.225 (between arms, above base, below cap)
        open_z = base_height + (cap_z_start - base_height) / 2  # 0.225
        probe_open = cq.Vector(0, 0, open_z)
        probe_base = cq.Vector(0, 0, base_height / 2)
        probe_left_arm = cq.Vector(-half_len + wall_thickness/2, 0, base_height + arm_height/2)
        probe_right_arm = cq.Vector(half_len - wall_thickness/2, 0, base_height + arm_height/2)
        probe_cap = cq.Vector(0, 0, cap_z_start + cap_height / 2)
        # Point in cap extension (outside u_width in Y)
        probe_cap_ext = cq.Vector(0, u_width/2 + 0.1, cap_z_start + cap_height/2)
        print(f"[Probes] U opening (0,0,{open_z:.3f}) inside: {solid.isInside(probe_open)} (expect False)")
        print(f"[Probes] Base center (0,0,{base_height/2:.3f}) inside: {solid.isInside(probe_base)} (expect True)")
        print(f"[Probes] Left arm inside: {solid.isInside(probe_left_arm)} (expect True)")
        print(f"[Probes] Right arm inside: {solid.isInside(probe_right_arm)} (expect True)")
        print(f"[Probes] Cap center (0,0,{cap_z_start+cap_height/2:.3f}) inside: {solid.isInside(probe_cap)} (expect True)")
        print(f"[Probes] Cap extension (0,{u_width/2+0.1:.3f},{cap_z_start+cap_height/2:.3f}) inside: {solid.isInside(probe_cap_ext)} (expect True)")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - cap_width) < TOL, \
            f"Y length: expected {cap_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - total_height) < TOL, \
            f"Z height: expected {total_height}, got {bb_final.zlen}"
        assert abs(bb_final.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - total_height) < TOL, \
            f"Z max: expected {total_height}, got {bb_final.zmax}"
    
        vol_final = result.val().Volume()
        assert vol_final > 0, f"Volume should be positive, got {vol_final}"
        bb_vol = base_length * cap_width * total_height
        assert vol_final < bb_vol, \
            f"Volume {vol_final} should be less than bounding box volume {bb_vol}"
    
        # U opening should be hollow (outside solid)
        assert not solid.isInside(probe_open), \
            f"U opening center (0,0,{open_z}) should be outside solid"
    
        # Structural parts should be inside solid
        assert solid.isInside(probe_base), \
            f"Base center should be inside solid"
        assert solid.isInside(probe_left_arm), \
            f"Left arm center should be inside solid"
        assert solid.isInside(probe_right_arm), \
            f"Right arm center should be inside solid"
        assert solid.isInside(probe_cap), \
            f"Cap center should be inside solid"
    
        # Cap extends beyond U width in Y
        assert solid.isInside(probe_cap_ext), \
            f"Cap extension point should be inside solid"
    
        # Point outside U arms in Y at arm level should be outside solid
        probe_outside_y_arm = cq.Vector(0, u_width/2 + 0.1, open_z)
        assert not solid.isInside(probe_outside_y_arm), \
            f"Point outside U arms in Y at arm level should be outside solid"
    
        print("[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00034256/gpt_generated.stl')
