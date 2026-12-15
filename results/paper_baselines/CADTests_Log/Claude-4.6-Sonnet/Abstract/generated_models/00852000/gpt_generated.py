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
        sq_size   = 40.0   # square side length
        sq_height = 5.0    # square extrusion height
        shell_t   = 1.5    # shell wall thickness
    
        cir_r     = 5.0    # center circle radius
        cir_h     = 4.0    # center circle extrusion height (< sq_height)
    
        small_r   = 3.5    # corner circle radius (< cir_r)
        small_h   = 3.0    # corner circle extrusion height (< sq_height)
        corner_off = 14.0  # offset from center to corner circle center
    
        # --- Step 1: Square base extruded ---
        base = cq.Workplane("XY").rect(sq_size, sq_size).extrude(sq_height)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = sq_size * sq_size * sq_height
        print(f"[Step 1 - Base] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base] Expected: {sq_size} x {sq_size} x {sq_height}")
        print(f"[Step 1 - Base] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - sq_size) < 0.01 and abs(bb.ylen - sq_size) < 0.01 and abs(bb.zlen - sq_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Shell the box (hollow inside, keep top and bottom) ---
        # Shell with negative thickness hollows inward; we do NOT remove any face
        # so top and bottom are kept. We select side faces to open... 
        # Actually: shell() without face selector keeps all faces and just thins walls.
        # We want walls only hollowed, top and bottom intact → shell with no face removed.
        hollow = base.shell(-shell_t)
    
        # --- Debug: Step 2 ---
        bb2 = hollow.val().BoundingBox()
        vol2 = hollow.val().Volume()
        # Volume of hollow box (walls + top + bottom, no open face)
        outer_vol = sq_size * sq_size * sq_height
        inner_sq  = sq_size - 2 * shell_t
        inner_vol = inner_sq * inner_sq * (sq_height - 2 * shell_t)
        expected_shell_vol = outer_vol - inner_vol
        print(f"[Step 2 - Shell] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Shell] Volume: {vol2:.2f}, Expected ~{expected_shell_vol:.2f}")
        print(f"[Step 2 - Shell] Faces: {hollow.faces().size()}")
        print(f"[Step 2 - Shell] {'PASS' if abs(bb2.xlen - sq_size) < 0.01 and abs(bb2.ylen - sq_size) < 0.01 and abs(bb2.zlen - sq_height) < 0.01 else 'MISMATCH: shell dimensions wrong'}")
    
        # --- Step 3: Center circle extruded from bottom ---
        # The bottom face is at z=0, center at (0,0,0)
        # We create a cylinder centered at (0,0) on the bottom face going up cir_h
        center_cyl = (
            cq.Workplane("XY")
            .circle(cir_r)
            .extrude(cir_h)
        )
    
        # --- Debug: Step 3 ---
        bb3 = center_cyl.val().BoundingBox()
        vol3 = center_cyl.val().Volume()
        expected_cyl_vol = math.pi * cir_r**2 * cir_h
        print(f"[Step 3 - Center Cyl] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Center Cyl] Expected diameter={2*cir_r:.2f}, height={cir_h:.2f}")
        print(f"[Step 3 - Center Cyl] Volume: {vol3:.2f}, Expected: {expected_cyl_vol:.2f}")
        print(f"[Step 3 - Center Cyl] {'PASS' if abs(bb3.xlen - 2*cir_r) < 0.01 and abs(bb3.zlen - cir_h) < 0.01 else 'MISMATCH: center cyl dimensions wrong'}")
    
        # --- Step 4: Union hollow box with center cylinder ---
        result = hollow.union(center_cyl)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - Union hollow+cyl] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union hollow+cyl] Volume: {vol4:.2f}")
        print(f"[Step 4 - Union hollow+cyl] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union hollow+cyl] {'PASS' if abs(bb4.xlen - sq_size) < 0.01 and abs(bb4.zlen - sq_height) < 0.01 else 'MISMATCH: union dimensions wrong'}")
    
        # --- Step 5: Four corner circles on top of the square ---
        # Top face is at z = sq_height = 5.0
        # Corner circles centered near each corner: (±corner_off, ±corner_off)
        # Extruded upward by small_h from the top face
        corner_positions = [
            ( corner_off,  corner_off),
            (-corner_off,  corner_off),
            (-corner_off, -corner_off),
            ( corner_off, -corner_off),
        ]
    
        for (cx, cy) in corner_positions:
            corner_cyl = (
                cq.Workplane("XY")
                .workplane(offset=sq_height)   # start at top of square
                .center(cx, cy)
                .circle(small_r)
                .extrude(small_h)
            )
            result = result.union(corner_cyl)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        expected_total_z = sq_height + small_h
        print(f"[Step 5 - Corner Cyls] BoundingBox: x={bb5.xlen:.2f}, y={bb5.ylen:.2f}, z={bb5.zlen:.2f}")
        print(f"[Step 5 - Corner Cyls] Expected z_max = {expected_total_z:.2f}")
        print(f"[Step 5 - Corner Cyls] Volume: {vol5:.2f}")
        print(f"[Step 5 - Corner Cyls] Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 5 - Corner Cyls] Cylindrical faces: {cyl_faces}")
        print(f"[Step 5 - Corner Cyls] {'PASS' if abs(bb5.zlen - expected_total_z) < 0.1 else 'MISMATCH: z height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - sq_size) < TOL, f"Final X: expected {sq_size}, got {bb_f.xlen:.3f}"
        assert abs(bb_f.ylen - sq_size) < TOL, f"Final Y: expected {sq_size}, got {bb_f.ylen:.3f}"
        expected_z = sq_height + small_h
        assert abs(bb_f.zlen - expected_z) < TOL, f"Final Z: expected {expected_z}, got {bb_f.zlen:.3f}"
    
        # Z extents
        assert abs(bb_f.zmin) < TOL, f"Z min should be ~0, got {bb_f.zmin:.3f}"
        assert abs(bb_f.zmax - expected_z) < TOL, f"Z max should be ~{expected_z}, got {bb_f.zmax:.3f}"
    
        # Volume should be greater than shell alone (added cylinders)
        vol_f = result.val().Volume()
        assert vol_f > expected_shell_vol, f"Volume should exceed shell volume {expected_shell_vol:.2f}, got {vol_f:.2f}"
    
        # Cylindrical faces: center cyl (2 faces: side + top) + 4 corner cyls (2 each) = 10 min
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 5, f"Expected at least 5 cylindrical faces, got {cyl_face_count}"
    
        # Center of mass should be near x=0, y=0 (symmetric)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X should be ~0, got {com.x:.3f}"
        assert abs(com.y) < TOL, f"Center of mass Y should be ~0, got {com.y:.3f}"
    
        # The center cylinder should be inside the shape at z=2 (midpoint of cir_h=4)
        assert result.val().isInside((0, 0, 2)), "Center of shape at z=2 should be inside"
    
        # Corner cylinders: check a point inside each corner cylinder
        for (cx, cy) in corner_positions:
            test_pt = (cx, cy, sq_height + small_h / 2)
            assert result.val().isInside(test_pt), f"Corner cylinder at ({cx},{cy}) should be inside at z={sq_height + small_h/2}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00852000/gpt_generated.stl')
