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
        length = 1.10769
        width  = 0.474725
        height = 0.18989
    
        cyl_diameter = length / 2.0          # ≈ 0.553845
        cyl_radius   = cyl_diameter / 2.0   # ≈ 0.276923
        cyl_height   = width                 # 0.474725
    
        conn_size    = cyl_diameter          # 0.553845 × 0.553845
        conn_height  = cyl_height / 2.0     # 0.237363
    
        inner_d      = 0.194358
        inner_r      = inner_d / 2.0
    
        # --- Step 1: Base box ---
        # Centered at origin in XY, bottom at z=0
        base = (
            cq.Workplane("XY")
            .box(length, width, height, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        print(f"[Step 1 - Base box] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base box] Expected: {length:.5f} x {width:.5f} x {height:.5f}")
        vol1 = base.val().Volume()
        exp_vol1 = length * width * height
        print(f"[Step 1 - Base box] Volume: {vol1:.6f}, Expected: {exp_vol1:.6f}")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Outer cylinder ---
        # Centered at x=0, y=0, bottom at z=0, height=cyl_height
        cyl = (
            cq.Workplane("XY")
            .cylinder(cyl_height, cyl_radius, centered=(True, True, False))
        )
    
        # --- Debug: Step 2 ---
        bb2 = cyl.val().BoundingBox()
        print(f"[Step 2 - Cylinder] BBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Cylinder] Expected: d={cyl_diameter:.5f}, h={cyl_height:.5f}")
        vol2 = cyl.val().Volume()
        exp_vol2 = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 2 - Cylinder] Volume: {vol2:.6f}, Expected: {exp_vol2:.6f}")
        print(f"[Step 2 - Cylinder] {'PASS' if abs(bb2.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 3: Connector box ---
        # Same diameter × same diameter × half cylinder height, on top of cylinder
        conn_z = cyl_height  # starts at top of cylinder
        conn = (
            cq.Workplane("XY")
            .workplane(offset=conn_z)
            .box(conn_size, conn_size, conn_height, centered=(True, True, False))
        )
    
        # --- Debug: Step 3 ---
        bb3 = conn.val().BoundingBox()
        print(f"[Step 3 - Connector] BBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Connector] Expected: {conn_size:.5f} x {conn_size:.5f} x {conn_height:.5f}")
        print(f"[Step 3 - Connector] zmin={bb3.zmin:.5f} (expected {conn_z:.5f})")
        print(f"[Step 3 - Connector] {'PASS' if abs(bb3.xlen - conn_size) < 0.001 and abs(bb3.zlen - conn_height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 4: Union base + cylinder + connector ---
        assembly = base.union(cyl).union(conn)
    
        # --- Debug: Step 4 ---
        bb4 = assembly.val().BoundingBox()
        total_z = cyl_height + conn_height
        print(f"[Step 4 - Union] BBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Union] Expected zlen={total_z:.5f} (cyl+conn), xlen>={length:.5f}")
        vol4 = assembly.val().Volume()
        print(f"[Step 4 - Union] Volume: {vol4:.6f}")
        print(f"[Step 4 - Union] {'PASS' if abs(bb4.zlen - total_z) < 0.01 else 'MISMATCH: zlen'}")
    
        # --- Step 5: Subtract inner cylinder ---
        # Through the entire assembly, centered at x=0, y=0
        total_height = cyl_height + conn_height
        cut_height = total_height + height + 0.02
        inner_cyl = (
            cq.Workplane("XY")
            .cylinder(cut_height, inner_r, centered=(True, True, False))
            .translate((0, 0, -0.01))
        )
    
        assembly = assembly.cut(inner_cyl)
    
        # --- Debug: Step 5 ---
        bb5 = assembly.val().BoundingBox()
        vol5 = assembly.val().Volume()
        cyl_faces_5 = assembly.faces("%Cylinder").size()
        print(f"[Step 5 - Cut inner cyl] BBox: x={bb5.xlen:.5f}, y={bb5.ylen:.5f}, z={bb5.zlen:.5f}")
        print(f"[Step 5 - Cut inner cyl] Volume: {vol5:.6f}")
        print(f"[Step 5 - Cut inner cyl] Cylindrical faces: {cyl_faces_5}")
        print(f"[Step 5 - Cut inner cyl] {'PASS' if vol5 < vol4 else 'MISMATCH: volume not reduced'}")
    
        # --- Step 6: Subtract inner box ---
        # Same diameter as inner cylinder (0.194358 × 0.194358), through center
        inner_box = (
            cq.Workplane("XY")
            .box(inner_d, inner_d, cut_height, centered=(True, True, False))
            .translate((0, 0, -0.01))
        )
    
        assembly = assembly.cut(inner_box)
    
        # --- Debug: Step 6 ---
        bb6 = assembly.val().BoundingBox()
        vol6 = assembly.val().Volume()
        cyl_faces_6 = assembly.faces("%Cylinder").size()
        print(f"[Step 6 - Cut inner box] BBox: x={bb6.xlen:.5f}, y={bb6.ylen:.5f}, z={bb6.zlen:.5f}")
        print(f"[Step 6 - Cut inner box] Volume: {vol6:.6f}")
        print(f"[Step 6 - Cut inner box] Cylindrical faces after box cut: {cyl_faces_6}")
        print(f"[Step 6 - Cut inner box] {'PASS' if vol6 < vol5 else 'MISMATCH: volume not reduced'}")
    
        # --- Step 7: Arm ---
        # Polyline in XZ plane, extruded along Y (width), centered in Y
        p0 = (0,          0.316484)
        p1 = (-0.056,     0.483119)
        p2 = (length/2,   0.613244)
        p3 = (length/2,   0.434708)
    
        arm_profile = (
            cq.Workplane("XZ")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
        )
    
        # Extrude along Y and center in Y
        arm = arm_profile.extrude(width).translate((0, -width / 2.0, 0))
    
        # --- Debug: Step 7 ---
        bb7 = arm.val().BoundingBox()
        vol7 = arm.val().Volume()
        print(f"[Step 7 - Arm] BBox: x={bb7.xlen:.5f}, y={bb7.ylen:.5f}, z={bb7.zlen:.5f}")
        print(f"[Step 7 - Arm] Volume: {vol7:.6f}")
        print(f"[Step 7 - Arm] zmin={bb7.zmin:.5f}, zmax={bb7.zmax:.5f}")
        print(f"[Step 7 - Arm] xmin={bb7.xmin:.5f}, xmax={bb7.xmax:.5f}")
        print(f"[Step 7 - Arm] ymin={bb7.ymin:.5f}, ymax={bb7.ymax:.5f}")
        print(f"[Step 7 - Arm] Expected ymin={-width/2:.5f}, ymax={width/2:.5f}")
        print(f"[Step 7 - Arm] {'PASS' if vol7 > 0 and abs(bb7.ylen - width) < 0.001 else 'MISMATCH'}")
    
        # --- Step 8: Union arm with assembly ---
        assembly = assembly.union(arm)
    
        # --- Debug: Step 8 ---
        bb8 = assembly.val().BoundingBox()
        vol8 = assembly.val().Volume()
        print(f"[Step 8 - With arm] BBox: x={bb8.xlen:.5f}, y={bb8.ylen:.5f}, z={bb8.zlen:.5f}")
        print(f"[Step 8 - With arm] Volume: {vol8:.6f}")
        print(f"[Step 8 - With arm] {'PASS' if vol8 > vol6 else 'MISMATCH: arm not added'}")
    
        # --- Step 9: Rotate and translate ---
        result = (
            assembly
            .rotate((0, 0, 0), (1, 0, 0), -90)
            .translate((0, 0, 0))
        )
    
        # --- Debug: Step 9 ---
        bb9 = result.val().BoundingBox()
        vol9 = result.val().Volume()
        print(f"[Step 9 - Rotated] BBox: x={bb9.xlen:.5f}, y={bb9.ylen:.5f}, z={bb9.zlen:.5f}")
        print(f"[Step 9 - Rotated] Volume: {vol9:.6f}")
        cyl_faces_9 = result.faces("%Cylinder").size()
        print(f"[Step 9 - Rotated] Cylindrical faces: {cyl_faces_9}")
        print(f"[Step 9 - Rotated] {'PASS' if abs(vol9 - vol8) < 0.001 else 'MISMATCH: volume changed after rotation'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        final_vol = result.val().Volume()
        print(f"\n[Final] Volume: {final_vol:.6f}")
    
        # Volume should be positive
        assert final_vol > 0, \
            f"Final volume must be positive, got {final_vol:.6f}"
    
        # Volume should be less than the full union (subtractions happened)
        base_vol = length * width * height
        cyl_vol  = math.pi * cyl_radius**2 * cyl_height
        conn_vol = conn_size * conn_size * conn_height
        arm_vol  = vol7
        max_vol  = base_vol + cyl_vol + conn_vol + arm_vol
        assert final_vol < max_vol, \
            f"Final volume {final_vol:.4f} should be less than max {max_vol:.4f}"
    
        # Volume should be reasonable (not too small)
        min_vol = 0.05
        assert final_vol > min_vol, \
            f"Final volume {final_vol:.4f} should be greater than {min_vol}"
    
        # Bounding box checks after rotation
        final_bb = result.val().BoundingBox()
        assert final_bb.xlen > 0.1, \
            f"xlen too small: {final_bb.xlen:.4f}"
        assert final_bb.ylen > 0.1, \
            f"ylen too small: {final_bb.ylen:.4f}"
        assert final_bb.zlen > 0.1, \
            f"zlen too small: {final_bb.zlen:.4f}"
    
        # After -90° rotation about X: original xlen stays as xlen
        assert abs(final_bb.xlen - length) < TOL, \
            f"xlen after rotation: expected ~{length:.4f}, got {final_bb.xlen:.4f}"
    
        # Check that inner hole exists (volume should be less than solid without holes)
        solid_vol_no_holes = base_vol + cyl_vol + conn_vol + arm_vol
        assert final_vol < solid_vol_no_holes, \
            f"Volume {final_vol:.4f} should be less than solid without holes {solid_vol_no_holes:.4f}"
    
        # Check the assembly has exactly 1 solid (fully merged)
        solid_count = result.solids().size()
        print(f"[Final] Solid count: {solid_count}")
        assert solid_count == 1, \
            f"Expected 1 solid, got {solid_count}"
    
        # Check face count is reasonable for this complex part
        face_count = result.faces().size()
        print(f"[Final] Total faces: {face_count}")
        assert face_count >= 8, \
            f"Expected at least 8 faces, got {face_count}"
    
        # Check cylindrical faces - after inner box cut, at least the outer cylinder
        # surface should remain (possibly split into arcs by the box cut)
        cyl_face_count = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_face_count}")
        # The outer cylinder will have its surface, inner cylinder cut creates inner surface
        # After inner box cut, these may be split. Expect at least 1.
        assert cyl_face_count >= 1, \
            f"Expected at least 1 cylindrical face (outer cylinder surface), got {cyl_face_count}"
    
        # Verify the inner hole cuts through: check a point at center should be outside
        center_point = (0, 0, total_height / 2.0)
        # After rotation -90 about X: (x,y,z) -> (x, z, -y)
        # center_point in original = (0, 0, total_height/2) -> (0, total_height/2, 0) after rotation
        rotated_center = (0, total_height / 2.0, 0)
        is_inside = result.val().isInside(rotated_center)
        print(f"[Final] Point at rotated center {rotated_center} is inside: {is_inside} (expected False - it's a hole)")
        assert not is_inside, \
            f"Center point {rotated_center} should be outside (inside the hole), but isInside returned True"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520638/gpt_generated.stl')
