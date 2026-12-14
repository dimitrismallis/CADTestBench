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
        L = 0.0625   # length (short dimension)
        W = 0.75     # width (long/elongated dimension)
        H = 0.0034   # height (thickness)
    
        # --- Step 1: Floor rectangle ---
        # Flat on XY plane, centered at origin
        # Dimensions: L(X) x W(Y) x H(Z)
        floor = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = floor.val().BoundingBox()
        vol1 = floor.val().Volume()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Floor] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Floor] Expected:    x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 1 - Floor] Volume: {vol1:.8f} (expected: {expected_vol1:.8f})")
        print(f"[Step 1 - Floor] Faces: {floor.faces().size()} (expected: 6)")
        print(f"[Step 1 - Floor] {'PASS' if abs(bb1.xlen - L) < 1e-5 and abs(bb1.ylen - W) < 1e-5 and abs(bb1.zlen - H) < 1e-5 else 'MISMATCH: floor dimensions wrong'}")
    
        # --- Step 2: Wall rectangle ---
        # The wall is perpendicular to the floor, connected along the elongated edge (W=0.75, Y-axis).
        # Wall dimensions: thickness=H(X) x W(Y) x height=L(Z)
        # The wall's inner face (right face) aligns with the floor's outer edge at x = -L/2
        # The wall's bottom edge aligns with the floor's top face at z = H/2
        # Wall center: x = -L/2 - H/2, y = 0, z = H/2 + L/2
    
        wall_cx = -L/2 - H/2
        wall_cy = 0.0
        wall_cz = H/2 + L/2
    
        wall = cq.Workplane("XY").box(H, W, L, centered=True).translate((wall_cx, wall_cy, wall_cz))
    
        # --- Debug: Step 2 ---
        bb2 = wall.val().BoundingBox()
        vol2 = wall.val().Volume()
        expected_vol2 = H * W * L
        print(f"[Step 2 - Wall] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Wall] Expected:    x={H:.6f}, y={W:.6f}, z={L:.6f}")
        print(f"[Step 2 - Wall] Volume: {vol2:.8f} (expected: {expected_vol2:.8f})")
        print(f"[Step 2 - Wall] Center: ({bb2.xmin + bb2.xlen/2:.6f}, {bb2.ymin + bb2.ylen/2:.6f}, {bb2.zmin + bb2.zlen/2:.6f})")
        print(f"[Step 2 - Wall] Expected center: ({wall_cx:.6f}, {wall_cy:.6f}, {wall_cz:.6f})")
        print(f"[Step 2 - Wall] Faces: {wall.faces().size()} (expected: 6)")
        print(f"[Step 2 - Wall] {'PASS' if abs(bb2.xlen - H) < 1e-5 and abs(bb2.ylen - W) < 1e-5 and abs(bb2.zlen - L) < 1e-5 else 'MISMATCH: wall dimensions wrong'}")
    
        # --- Step 3: Verify connection (shared edge) ---
        # Floor top face at z = +H/2
        # Wall bottom face at z = wall_cz - L/2 = H/2 + L/2 - L/2 = H/2  ✓
        # Floor left face at x = -L/2
        # Wall right face at x = wall_cx + H/2 = -L/2 - H/2 + H/2 = -L/2  ✓
        floor_top_z = H / 2
        wall_bottom_z = wall_cz - L / 2
        floor_left_x = -L / 2
        wall_right_x = wall_cx + H / 2
        print(f"[Step 3 - Connection] Floor top z={floor_top_z:.6f}, Wall bottom z={wall_bottom_z:.6f}")
        print(f"[Step 3 - Connection] Floor left x={floor_left_x:.6f}, Wall right x={wall_right_x:.6f}")
        print(f"[Step 3 - Connection] Edge match z: {'PASS' if abs(floor_top_z - wall_bottom_z) < 1e-6 else 'MISMATCH'}")
        print(f"[Step 3 - Connection] Edge match x: {'PASS' if abs(floor_left_x - wall_right_x) < 1e-6 else 'MISMATCH'}")
    
        # --- Step 4: Combine into a compound using makeCompound ---
        compound = cq.Compound.makeCompound([floor.val(), wall.val()])
        result = cq.Workplane("XY").add(compound)
    
        # --- Debug: Step 4 ---
        bb_all = compound.BoundingBox()
        # X spans from wall left (-L/2 - H) to floor right (+L/2): xlen = L + H
        # Y spans full W
        # Z spans from floor bottom (-H/2) to wall top (H/2 + L): zlen = H + L
        expected_xlen = L + H
        expected_ylen = W
        expected_zlen = H + L   # from -H/2 to H/2+L => total = H + L
        print(f"[Step 4 - Combined] BoundingBox: x={bb_all.xlen:.6f}, y={bb_all.ylen:.6f}, z={bb_all.zlen:.6f}")
        print(f"[Step 4 - Combined] Expected X: {expected_xlen:.6f}, Y: {expected_ylen:.6f}, Z: {expected_zlen:.6f}")
        print(f"[Step 4 - Combined] xmin={bb_all.xmin:.6f}, xmax={bb_all.xmax:.6f}")
        print(f"[Step 4 - Combined] zmin={bb_all.zmin:.6f}, zmax={bb_all.zmax:.6f}")
        num_solids = result.solids().size()
        print(f"[Step 4 - Combined] Number of solids: {num_solids}")
        print(f"[Step 4 - Combined] {'PASS' if num_solids == 2 else 'MISMATCH: expected 2 solids'}")
        print(f"[Step 4 - Combined] BBox X {'PASS' if abs(bb_all.xlen - expected_xlen) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 4 - Combined] BBox Y {'PASS' if abs(bb_all.ylen - expected_ylen) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 4 - Combined] BBox Z {'PASS' if abs(bb_all.zlen - expected_zlen) < 1e-5 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-5
    
        # Check floor dimensions
        floor_solid = floor.val()
        bb_f = floor_solid.BoundingBox()
        assert abs(bb_f.xlen - L) < TOL, f"Floor X: expected {L}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - W) < TOL, f"Floor Y: expected {W}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - H) < TOL, f"Floor Z: expected {H}, got {bb_f.zlen}"
        assert abs(floor_solid.Volume() - L * W * H) < 1e-8, \
            f"Floor volume: expected {L*W*H}, got {floor_solid.Volume()}"
    
        # Check wall dimensions
        wall_solid = wall.val()
        bb_w = wall_solid.BoundingBox()
        assert abs(bb_w.xlen - H) < TOL, f"Wall X: expected {H}, got {bb_w.xlen}"
        assert abs(bb_w.ylen - W) < TOL, f"Wall Y: expected {W}, got {bb_w.ylen}"
        assert abs(bb_w.zlen - L) < TOL, f"Wall Z: expected {L}, got {bb_w.zlen}"
        assert abs(wall_solid.Volume() - H * W * L) < 1e-8, \
            f"Wall volume: expected {H*W*L}, got {wall_solid.Volume()}"
    
        # Check connection: shared edge at x=-L/2, z=H/2
        assert abs(floor_top_z - wall_bottom_z) < TOL, \
            f"Connection Z mismatch: floor top={floor_top_z}, wall bottom={wall_bottom_z}"
        assert abs(floor_left_x - wall_right_x) < TOL, \
            f"Connection X mismatch: floor left={floor_left_x}, wall right={wall_right_x}"
    
        # Check perpendicularity via face normals:
        # Floor has faces with normals in +Z and -Z (horizontal)
        # Wall has faces with normals in +X and -X (vertical)
        floor_top_faces = floor.faces(">Z").size()
        floor_bottom_faces = floor.faces("<Z").size()
        wall_left_faces = wall.faces("<X").size()
        wall_right_faces = wall.faces(">X").size()
        assert floor_top_faces == 1, f"Floor top face count: expected 1, got {floor_top_faces}"
        assert floor_bottom_faces == 1, f"Floor bottom face count: expected 1, got {floor_bottom_faces}"
        assert wall_left_faces == 1, f"Wall left face count: expected 1, got {wall_left_faces}"
        assert wall_right_faces == 1, f"Wall right face count: expected 1, got {wall_right_faces}"
    
        # Check combined bounding box using compound
        bb_combined = compound.BoundingBox()
    
        # X: from wall left edge (-L/2 - H) to floor right edge (+L/2) => xlen = L + H
        expected_combined_xlen = L + H
        assert abs(bb_combined.xlen - expected_combined_xlen) < TOL, \
            f"Combined X: expected {expected_combined_xlen}, got {bb_combined.xlen}"
    
        # Y: full width W
        expected_combined_ylen = W
        assert abs(bb_combined.ylen - expected_combined_ylen) < TOL, \
            f"Combined Y: expected {expected_combined_ylen}, got {bb_combined.ylen}"
    
        # Z: from floor bottom (-H/2) to wall top (H/2 + L) => zlen = H + L
        expected_combined_zlen = H + L
        assert abs(bb_combined.zlen - expected_combined_zlen) < TOL, \
            f"Combined Z: expected {expected_combined_zlen}, got {bb_combined.zlen}"
    
        # Check xmin, xmax
        assert abs(bb_combined.xmin - (-L/2 - H)) < TOL, \
            f"Combined xmin: expected {-L/2 - H:.6f}, got {bb_combined.xmin:.6f}"
        assert abs(bb_combined.xmax - L/2) < TOL, \
            f"Combined xmax: expected {L/2:.6f}, got {bb_combined.xmax:.6f}"
    
        # Check zmin, zmax
        assert abs(bb_combined.zmin - (-H/2)) < TOL, \
            f"Combined zmin: expected {-H/2:.6f}, got {bb_combined.zmin:.6f}"
        assert abs(bb_combined.zmax - (H/2 + L)) < TOL, \
            f"Combined zmax: expected {H/2 + L:.6f}, got {bb_combined.zmax:.6f}"
    
        # Check total volume (two separate solids, no overlap)
        total_volume = sum(s.Volume() for s in result.solids().vals())
        expected_total_volume = 2 * L * W * H
        assert abs(total_volume - expected_total_volume) < 1e-8, \
            f"Total volume: expected {expected_total_volume}, got {total_volume}"
    
        # Check number of solids
        assert result.solids().size() == 2, \
            f"Expected 2 solids, got {result.solids().size()}"
    
        # Check each solid has 6 faces
        for i, s in enumerate(result.solids().vals()):
            face_count = len(s.Faces())
            assert face_count == 6, f"Solid {i} face count: expected 6, got {face_count}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00002221/gpt_generated.stl')
