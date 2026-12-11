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
        # --- Step 1: Base rectangle extruded to box 1.05 x 0.375 x 0.9 ---
        # Box centered at origin: x in [-0.525, 0.525], y in [-0.1875, 0.1875], z in [-0.45, 0.45]
        base = cq.Workplane("XY").box(1.05, 0.375, 0.9)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = 1.05 * 0.375 * 0.9
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base box] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - 1.05) < 0.01 and abs(bb.ylen - 0.375) < 0.01 and abs(bb.zlen - 0.9) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Left protrusion ---
        # Left face of base box is at x = -0.525, its outward normal is -X.
        # We select the left face (<X), create a workplane there (normal = -X = outward),
        # draw a 0.6 (Y) x 0.15 (Z) rectangle centered on that face, and extrude 0.9 outward.
        # Using a custom plane with normal pointing in -X direction:
        left_plane = cq.Plane(origin=(-0.525, 0, 0), xDir=(0, 1, 0), normal=(-1, 0, 0))
        left_proto = cq.Workplane(left_plane).rect(0.6, 0.15).extrude(0.9)
    
        # --- Debug: Step 2 ---
        bb2 = left_proto.val().BoundingBox()
        vol2 = left_proto.val().Volume()
        expected_vol2 = 0.6 * 0.15 * 0.9
        print(f"[Step 2 - Left protrusion] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Left protrusion] Expected dims: 0.9 x 0.6 x 0.15")
        print(f"[Step 2 - Left protrusion] Volume: {vol2:.8f} (expected: {expected_vol2:.8f})")
        print(f"[Step 2 - Left protrusion] xmin={bb2.xmin:.6f}, xmax={bb2.xmax:.6f}")
        print(f"[Step 2 - Left protrusion] ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f}")
        print(f"[Step 2 - Left protrusion] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        # Expected: xmin=-1.425, xmax=-0.525, ymin=-0.3, ymax=0.3, zmin=-0.075, zmax=0.075
        left_x_ok = abs(bb2.xmin - (-1.425)) < 0.01 and abs(bb2.xmax - (-0.525)) < 0.01
        left_y_ok = abs(bb2.ylen - 0.6) < 0.01
        left_z_ok = abs(bb2.zlen - 0.15) < 0.01
        print(f"[Step 2 - Left protrusion] {'PASS' if left_x_ok and left_y_ok and left_z_ok else 'MISMATCH: position or dimensions wrong'}")
    
        # --- Step 3: Right protrusion ---
        # Right face of base box is at x = +0.525, its outward normal is +X.
        # Using a custom plane with normal pointing in +X direction:
        right_plane = cq.Plane(origin=(0.525, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
        right_proto = cq.Workplane(right_plane).rect(0.6, 0.15).extrude(0.9)
    
        # --- Debug: Step 3 ---
        bb3 = right_proto.val().BoundingBox()
        vol3 = right_proto.val().Volume()
        expected_vol3 = 0.6 * 0.15 * 0.9
        print(f"[Step 3 - Right protrusion] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Right protrusion] Expected dims: 0.9 x 0.6 x 0.15")
        print(f"[Step 3 - Right protrusion] Volume: {vol3:.8f} (expected: {expected_vol3:.8f})")
        print(f"[Step 3 - Right protrusion] xmin={bb3.xmin:.6f}, xmax={bb3.xmax:.6f}")
        print(f"[Step 3 - Right protrusion] ymin={bb3.ymin:.6f}, ymax={bb3.ymax:.6f}")
        print(f"[Step 3 - Right protrusion] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        # Expected: xmin=0.525, xmax=1.425, ymin=-0.3, ymax=0.3, zmin=-0.075, zmax=0.075
        right_x_ok = abs(bb3.xmin - 0.525) < 0.01 and abs(bb3.xmax - 1.425) < 0.01
        right_y_ok = abs(bb3.ylen - 0.6) < 0.01
        right_z_ok = abs(bb3.zlen - 0.15) < 0.01
        print(f"[Step 3 - Right protrusion] {'PASS' if right_x_ok and right_y_ok and right_z_ok else 'MISMATCH: position or dimensions wrong'}")
    
        # --- Step 4: Union all three parts ---
        result = base.union(left_proto).union(right_proto)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        # No overlap: protrusions are fully outside the base box
        expected_total_vol = (1.05 * 0.375 * 0.9) + 2 * (0.6 * 0.15 * 0.9)
        print(f"[Step 4 - Union] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Union] Expected: x=2.85, y=0.6, z=0.9")
        print(f"[Step 4 - Union] Volume: {vol4:.8f} (expected: {expected_total_vol:.8f})")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] xmin={bb4.xmin:.6f}, xmax={bb4.xmax:.6f}")
        print(f"[Step 4 - Union] ymin={bb4.ymin:.6f}, ymax={bb4.ymax:.6f}")
        print(f"[Step 4 - Union] zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        x_pass = abs(bb4.xlen - 2.85) < 0.01
        y_pass = abs(bb4.ylen - 0.6) < 0.01
        z_pass = abs(bb4.zlen - 0.9) < 0.01
        print(f"[Step 4 - Union] {'PASS' if x_pass and y_pass and z_pass else 'MISMATCH: bounding box wrong'}")
    
        # --- Final object verification ---
        # Extract all bounding box values as plain Python floats once
        solid = result.val()
        bb_f  = solid.BoundingBox()
    
        f_xmin = float(bb_f.xmin)
        f_xmax = float(bb_f.xmax)
        f_ymin = float(bb_f.ymin)
        f_ymax = float(bb_f.ymax)
        f_zmin = float(bb_f.zmin)
        f_zmax = float(bb_f.zmax)
        f_xlen = float(bb_f.xlen)
        f_ylen = float(bb_f.ylen)
        f_zlen = float(bb_f.zlen)
        f_vol  = float(solid.Volume())
    
        print(f"[Final] xmin={f_xmin:.8f}, xmax={f_xmax:.8f}")
        print(f"[Final] ymin={f_ymin:.8f}, ymax={f_ymax:.8f}")
        print(f"[Final] zmin={f_zmin:.8f}, zmax={f_zmax:.8f}")
        print(f"[Final] xlen={f_xlen:.8f}, ylen={f_ylen:.8f}, zlen={f_zlen:.8f}")
        print(f"[Final] Volume={f_vol:.8f}")
    
        TOL     = 0.005   # tight tolerance for dimension checks
        TOL_POS = 0.05    # generous tolerance for absolute position (floating-point safe)
    
        # --- Overall bounding box dimensions ---
        assert abs(f_xlen - 2.85) < TOL, \
            f"Overall X: expected 2.85, got {f_xlen:.8f}"
        assert abs(f_ylen - 0.6) < TOL, \
            f"Overall Y: expected 0.6, got {f_ylen:.8f}"
        assert abs(f_zlen - 0.9) < TOL, \
            f"Overall Z: expected 0.9, got {f_zlen:.8f}"
    
        # --- Symmetry: model should be centered at x=0, y=0 ---
        assert abs(f_xmin + f_xmax) < TOL_POS, \
            f"X symmetry: xmin+xmax should be ~0, got {f_xmin + f_xmax:.8f}"
        assert abs(f_ymin + f_ymax) < TOL_POS, \
            f"Y symmetry: ymin+ymax should be ~0, got {f_ymin + f_ymax:.8f}"
    
        # --- X extents: base half-width 0.525 + protrusion 0.9 = 1.425 ---
        assert abs(f_xmin - (-1.425)) < TOL_POS, \
            f"xmin: expected -1.425, got {f_xmin:.8f}"
        assert abs(f_xmax - 1.425) < TOL_POS, \
            f"xmax: expected 1.425, got {f_xmax:.8f}"
    
        # --- Z extents: box centered at z=0, half-height = 0.45 ---
        assert abs(f_zmin - (-0.45)) < TOL_POS, \
            f"zmin: expected -0.45, got {f_zmin:.8f}"
        assert abs(f_zmax - 0.45) < TOL_POS, \
            f"zmax: expected 0.45, got {f_zmax:.8f}"
    
        # --- Volume: base + 2 protrusions (no overlap since protrusions are outside base) ---
        expected_vol_final = (1.05 * 0.375 * 0.9) + 2 * (0.6 * 0.15 * 0.9)
        assert abs(f_vol - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.8f}, got {f_vol:.8f}"
    
        # --- No cylindrical faces (all planar geometry) ---
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        # --- All faces should be planar ---
        planar_faces = result.faces("%Plane").size()
        total_faces  = result.faces().size()
        assert planar_faces == total_faces, \
            f"Expected all {total_faces} faces to be planar, got {planar_faces} planar"
    
        # --- Single solid after union ---
        assert result.solids().size() == 1, \
            f"Expected 1 solid after union, got {result.solids().size()}"
    
        # --- Point containment checks ---
        # Origin inside main body
        assert solid.isInside((0, 0, 0)), \
            "Origin (0,0,0) should be inside the main body"
    
        # Points inside left and right protrusions
        assert solid.isInside((-1.0, 0, 0)), \
            "Point (-1.0, 0, 0) should be inside left protrusion"
        assert solid.isInside((1.0, 0, 0)), \
            "Point (1.0, 0, 0) should be inside right protrusion"
    
        # Points outside the model
        assert not solid.isInside((-2.0, 0, 0)), \
            "Point (-2.0, 0, 0) should be outside the model"
        assert not solid.isInside((0, 0.4, 0)), \
            "Point (0, 0.4, 0) should be outside the model (Y too large for base)"
        assert not solid.isInside((0, 0, 0.5)), \
            "Point (0, 0, 0.5) should be outside the model (Z too large)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520130/gpt_generated.stl')
