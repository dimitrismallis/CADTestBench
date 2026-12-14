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
        pipe_outer_r = 15.0    # pipe outer radius
        pipe_inner_r = 12.0    # pipe inner radius (hollow)
        pipe_height  = 60.0    # pipe length/height
        flange_outer_r = 25.0  # flange outer radius (wider than pipe)
        flange_thick   = 3.0   # flange thickness (very thin)
    
        # --- Step 1: Positive extrusion for the pipe outer body ---
        # Extrude the outer circle upward to form the pipe cylinder
        pipe_body = (
            cq.Workplane("XY")
            .circle(pipe_outer_r)
            .extrude(pipe_height)
        )
    
        # --- Debug: Step 1 ---
        bb = pipe_body.val().BoundingBox()
        vol = pipe_body.val().Volume()
        expected_vol = math.pi * pipe_outer_r**2 * pipe_height
        print(f"[Step 1 - Pipe outer body] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Pipe outer body] Expected bbox: x={2*pipe_outer_r:.2f}, y={2*pipe_outer_r:.2f}, z={pipe_height:.2f}")
        print(f"[Step 1 - Pipe outer body] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Pipe outer body] {'PASS' if abs(bb.zlen - pipe_height) < 0.1 else 'MISMATCH: height wrong'}")
    
        # --- Step 2: Negative extrusion — cut inner circle to make pipe hollow ---
        # Cut the inner cylinder through the full pipe height
        pipe_hollow = (
            pipe_body
            .faces(">Z").workplane()
            .circle(pipe_inner_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = pipe_hollow.val().BoundingBox()
        vol2 = pipe_hollow.val().Volume()
        expected_vol2 = math.pi * (pipe_outer_r**2 - pipe_inner_r**2) * pipe_height
        print(f"[Step 2 - Hollow pipe] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hollow pipe] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        cyl_faces = pipe_hollow.faces("%Cylinder").size()
        print(f"[Step 2 - Hollow pipe] Cylindrical faces: {cyl_faces} (expected: 2 — inner + outer)")
        print(f"[Step 2 - Hollow pipe] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Add thin flange at the bottom end ---
        # The flange is a thin ring at the bottom (z=0 face) with larger outer radius
        # Extrude downward (negative direction) from the bottom face
        pipe_with_flange = (
            pipe_hollow
            .faces("<Z").workplane()
            .circle(flange_outer_r)
            .extrude(flange_thick, combine=True)
        )
    
        # --- Debug: Step 3 ---
        bb3 = pipe_with_flange.val().BoundingBox()
        vol3 = pipe_with_flange.val().Volume()
        total_height = pipe_height + flange_thick
        expected_vol3 = (math.pi * (pipe_outer_r**2 - pipe_inner_r**2) * pipe_height
                         + math.pi * (flange_outer_r**2 - pipe_inner_r**2) * flange_thick)
        print(f"[Step 3 - With flange] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - With flange] Expected bbox z: {total_height:.2f}")
        print(f"[Step 3 - With flange] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        cyl_faces3 = pipe_with_flange.faces("%Cylinder").size()
        print(f"[Step 3 - With flange] Cylindrical faces: {cyl_faces3}")
        print(f"[Step 3 - With flange] {'PASS' if abs(bb3.zlen - total_height) < 0.1 else 'MISMATCH: total height wrong'}")
    
        # --- Step 4: Cut inner hole through the flange (make flange hollow too) ---
        # The inner bore should pass through the flange as well
        # Since cutThruAll was used, the inner hole already passes through everything.
        # Let's verify the inner hole goes through the flange by checking the bottom face.
        # Actually, cutThruAll cuts through the entire solid including the flange added after.
        # We need to re-cut the inner bore through the flange.
        result = (
            pipe_with_flange
            .faces("<Z").workplane()
            .circle(pipe_inner_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_vol4 = (math.pi * (pipe_outer_r**2 - pipe_inner_r**2) * pipe_height
                         + math.pi * (flange_outer_r**2 - pipe_inner_r**2) * flange_thick)
        print(f"[Step 4 - Final with bore through flange] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Final] Volume: {vol4:.2f}, Expected: {expected_vol4:.2f}")
        cyl_faces4 = result.faces("%Cylinder").size()
        print(f"[Step 4 - Final] Cylindrical faces: {cyl_faces4}")
        print(f"[Step 4 - Final] Total faces: {result.faces().size()}")
        vol_diff_pct = abs(vol4 - expected_vol4) / expected_vol4 * 100
        print(f"[Step 4 - Final] Volume diff: {vol_diff_pct:.2f}%")
        print(f"[Step 4 - Final] {'PASS' if vol_diff_pct < 1.0 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - 2 * flange_outer_r) < TOL, \
            f"X extent: expected {2*flange_outer_r:.2f}, got {bb_f.xlen:.2f}"
        assert abs(bb_f.ylen - 2 * flange_outer_r) < TOL, \
            f"Y extent: expected {2*flange_outer_r:.2f}, got {bb_f.ylen:.2f}"
        assert abs(bb_f.zlen - (pipe_height + flange_thick)) < TOL, \
            f"Z extent: expected {pipe_height + flange_thick:.2f}, got {bb_f.zlen:.2f}"
    
        # Volume check (pipe annulus + flange annulus)
        expected_vol_final = (math.pi * (pipe_outer_r**2 - pipe_inner_r**2) * pipe_height
                              + math.pi * (flange_outer_r**2 - pipe_inner_r**2) * flange_thick)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical faces: inner bore (1) + pipe outer (1) + flange outer (1) = 3
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 3, \
            f"Cylindrical faces: expected 3 (inner bore, pipe outer, flange outer), got {n_cyl}"
    
        # The flange should be wider than the pipe
        assert flange_outer_r > pipe_outer_r, \
            f"Flange outer radius {flange_outer_r} should be > pipe outer radius {pipe_outer_r}"
    
        # The flange should be thin relative to the pipe
        assert flange_thick < pipe_height / 5, \
            f"Flange thickness {flange_thick} should be much less than pipe height {pipe_height}"
    
        # Inner bore should be present: a point on the axis inside the pipe should be hollow
        mid_z = (pipe_height + flange_thick) / 2 + bb_f.zmin
        inner_point = cq.Vector(0, 0, mid_z)
        assert not result.val().isInside(inner_point), \
            f"Inner bore: point at axis {inner_point} should be outside (hollow), but is inside"
    
        # A point in the pipe wall should be inside
        wall_point = cq.Vector((pipe_inner_r + pipe_outer_r) / 2, 0, mid_z)
        assert result.val().isInside(wall_point), \
            f"Pipe wall: point at {wall_point} should be inside solid, but is not"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00039012/gpt_generated.stl')
