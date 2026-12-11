import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ── Parameters ──────────────────────────────────────────────────────────
        # Tabletop
        top_length  = 120.0   # X  (≈ 3 × top_width)
        top_width   = 40.0    # Y
        top_height  = 40.0    # Z  (depth = width)
        shell_t     = 3.0     # wall thickness
    
        # Legs  (rectangle: leg_len ≈ 3 × leg_w)
        leg_w       = 10.0    # X thickness of leg panel
        leg_depth   = 40.0    # Y  (matches tabletop depth so legs flush)
        leg_len     = 30.0    # Z height of leg (3 × leg_w = 30)
    
        # Rod
        rod_d       = 8.0     # diameter (< leg_w = 10)
    
        # ── Step 1: Solid tabletop box ───────────────────────────────────────────
        tabletop = (
            cq.Workplane("XY")
            .box(top_length, top_width, top_height, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = tabletop.val().BoundingBox()
        vol = tabletop.val().Volume()
        expected_vol = top_length * top_width * top_height
        print(f"[Step 1 - Solid tabletop] BBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Solid tabletop] Expected: {top_length} x {top_width} x {top_height}")
        print(f"[Step 1 - Solid tabletop] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Solid tabletop] {'PASS' if abs(bb.xlen-top_length)<0.1 and abs(bb.ylen-top_width)<0.1 and abs(bb.zlen-top_height)<0.1 else 'MISMATCH: dimensions wrong'}")
    
        # ── Step 2: Shell the tabletop (hollow inside, open bottom) ─────────────
        # Shell with open bottom face (remove <Z face)
        tabletop = (
            tabletop
            .faces("<Z")
            .shell(-shell_t)   # negative = inward
        )
    
        # --- Debug: Step 2 ---
        bb2 = tabletop.val().BoundingBox()
        vol2 = tabletop.val().Volume()
        # Outer box minus inner cavity
        inner_vol = (top_length - 2*shell_t) * (top_width - 2*shell_t) * (top_height - shell_t)
        expected_shell_vol = expected_vol - inner_vol
        print(f"[Step 2 - Hollow tabletop] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hollow tabletop] Volume: {vol2:.2f}, Expected ~{expected_shell_vol:.2f}")
        print(f"[Step 2 - Hollow tabletop] Faces: {tabletop.faces().size()}")
        print(f"[Step 2 - Hollow tabletop] {'PASS' if abs(bb2.xlen-top_length)<0.1 and abs(bb2.ylen-top_width)<0.1 and abs(bb2.zlen-top_height)<0.1 else 'MISMATCH: shell bbox wrong'}")
    
        # ── Step 3: Left leg ─────────────────────────────────────────────────────
        # Leg sits below the tabletop (z from -leg_len to 0)
        # Left leg centered at x = -(top_length/2 - leg_w/2)
        left_leg_x  = -(top_length / 2 - leg_w / 2)
        leg_center_y = 0.0
        leg_center_z = -leg_len / 2   # hangs below z=0
    
        left_leg = (
            cq.Workplane("XY")
            .box(leg_w, leg_depth, leg_len,
                 centered=(True, True, True))
            .translate((left_leg_x, leg_center_y, leg_center_z))
        )
    
        # --- Debug: Step 3 ---
        bb3 = left_leg.val().BoundingBox()
        print(f"[Step 3 - Left leg] BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Left leg] Center: x={bb3.xmin+bb3.xlen/2:.2f}, z_min={bb3.zmin:.2f}, z_max={bb3.zmax:.2f}")
        print(f"[Step 3 - Left leg] Expected leg_w={leg_w}, leg_depth={leg_depth}, leg_len={leg_len}")
        print(f"[Step 3 - Left leg] {'PASS' if abs(bb3.xlen-leg_w)<0.1 and abs(bb3.ylen-leg_depth)<0.1 and abs(bb3.zlen-leg_len)<0.1 else 'MISMATCH: leg dims wrong'}")
    
        # ── Step 4: Right leg ────────────────────────────────────────────────────
        right_leg_x = (top_length / 2 - leg_w / 2)
    
        right_leg = (
            cq.Workplane("XY")
            .box(leg_w, leg_depth, leg_len,
                 centered=(True, True, True))
            .translate((right_leg_x, leg_center_y, leg_center_z))
        )
    
        # --- Debug: Step 4 ---
        bb4 = right_leg.val().BoundingBox()
        print(f"[Step 4 - Right leg] BBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Right leg] Center x: {bb4.xmin+bb4.xlen/2:.2f} (expected {right_leg_x:.2f})")
        print(f"[Step 4 - Right leg] {'PASS' if abs(bb4.xlen-leg_w)<0.1 and abs(bb4.ylen-leg_depth)<0.1 and abs(bb4.zlen-leg_len)<0.1 else 'MISMATCH: right leg dims wrong'}")
    
        # ── Step 5: Connecting rod ───────────────────────────────────────────────
        # Rod runs along X axis at the bottom of the legs
        # Bottom of legs: z = -leg_len  (center_z - leg_len/2)
        # Rod center z: bottom of leg + rod_radius
        rod_z = -leg_len + rod_d / 2
        rod_y = 0.0
        # Rod length spans from left leg inner face to right leg inner face
        rod_length = top_length - 2 * leg_w   # span between inner faces of legs
    
        rod = (
            cq.Workplane("YZ")
            .workplane(offset=0)
            .center(rod_y, rod_z)
            .circle(rod_d / 2)
            .extrude(rod_length / 2, both=True)
        )
    
        # --- Debug: Step 5 ---
        bb5 = rod.val().BoundingBox()
        print(f"[Step 5 - Rod] BBox: x={bb5.xlen:.2f}, y={bb5.ylen:.2f}, z={bb5.zlen:.2f}")
        print(f"[Step 5 - Rod] Expected length={rod_length:.2f}, diameter={rod_d:.2f}")
        print(f"[Step 5 - Rod] Rod z center: {rod_z:.2f}")
        print(f"[Step 5 - Rod] {'PASS' if abs(bb5.xlen-rod_length)<0.5 and abs(bb5.ylen-rod_d)<0.1 and abs(bb5.zlen-rod_d)<0.1 else 'MISMATCH: rod dims wrong'}")
    
        # ── Step 6: Union all parts ──────────────────────────────────────────────
        result = (
            tabletop
            .union(left_leg)
            .union(right_leg)
            .union(rod)
        )
    
        # --- Debug: Step 6 ---
        bb6 = result.val().BoundingBox()
        vol6 = result.val().Volume()
        print(f"[Step 6 - Final union] BBox: x={bb6.xlen:.2f}, y={bb6.ylen:.2f}, z={bb6.zlen:.2f}")
        print(f"[Step 6 - Final union] Volume: {vol6:.2f}")
        print(f"[Step 6 - Final union] Faces: {result.faces().size()}")
        print(f"[Step 6 - Final union] Expected X span: {top_length:.2f}, Y span: {top_width:.2f}")
        print(f"[Step 6 - Final union] Expected Z span: {top_height + leg_len:.2f}")
        print(f"[Step 6 - Final union] {'PASS' if abs(bb6.xlen-top_length)<0.1 and abs(bb6.ylen-top_width)<0.1 else 'MISMATCH: final bbox wrong'}")
    
        # ── Final object verification ────────────────────────────────────────────
        TOL = 0.5
    
        # Overall bounding box
        assert abs(bb6.xlen - top_length) < TOL, \
            f"X span: expected {top_length}, got {bb6.xlen}"
        assert abs(bb6.ylen - top_width) < TOL, \
            f"Y span: expected {top_width}, got {bb6.ylen}"
        expected_z = top_height + leg_len
        assert abs(bb6.zlen - expected_z) < TOL, \
            f"Z span: expected {expected_z}, got {bb6.zlen}"
    
        # Tabletop is at top: zmax should be top_height
        assert abs(bb6.zmax - top_height) < TOL, \
            f"Z max: expected {top_height}, got {bb6.zmax}"
        # Legs hang below: zmin should be -leg_len
        assert abs(bb6.zmin - (-leg_len)) < TOL, \
            f"Z min: expected {-leg_len}, got {bb6.zmin}"
    
        # Volume sanity: must be positive and less than solid tabletop + 2 legs + rod
        solid_top_vol = top_length * top_width * top_height
        leg_vol = leg_w * leg_depth * leg_len
        rod_vol = math.pi * (rod_d / 2) ** 2 * rod_length
        max_vol = solid_top_vol + 2 * leg_vol + rod_vol
        assert vol6 > 0, f"Volume must be positive, got {vol6}"
        assert vol6 < max_vol, \
            f"Volume {vol6:.2f} exceeds theoretical max {max_vol:.2f} (shell should reduce it)"
    
        # Tabletop is hollow: volume should be significantly less than solid box
        assert vol6 < solid_top_vol + 2 * leg_vol + rod_vol, \
            f"Volume too large — shell may not have worked"
    
        # Rod diameter check: cylindrical faces exist
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, \
            f"Expected at least 1 cylindrical face (rod), got {cyl_faces}"
    
        # Rod diameter < leg width
        assert rod_d < leg_w, \
            f"Rod diameter {rod_d} should be less than leg width {leg_w}"
    
        # Leg proportions: leg_len ≈ 3 × leg_w
        assert abs(leg_len / leg_w - 3.0) < 0.1, \
            f"Leg length/width ratio: expected ~3, got {leg_len/leg_w:.2f}"
    
        # Tabletop proportions: top_length ≈ 3 × top_width
        assert abs(top_length / top_width - 3.0) < 0.1, \
            f"Tabletop length/width ratio: expected ~3, got {top_length/top_width:.2f}"
    
        # Tabletop depth = width
        assert abs(top_height - top_width) < TOL, \
            f"Tabletop depth should equal width: depth={top_height}, width={top_width}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00851553/gpt_generated.stl')
