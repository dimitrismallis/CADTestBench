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
        cyl_radius   = 10.0
        cyl_height   = 40.0
        cap_radius   = 18.0
        cap_height   = 8.0
        # Cylinder is centered at origin: spans z = -20 to +20
        # Place cap near top: bottom of cap at z = cyl_height/2 - 10 = 10
        # Cap spans z = 10 to z = 18
        # Cylinder top is at z = 20, which is ABOVE cap top (z=18)
        cap_z_bottom = cyl_height / 2 - 10.0   # z = 10
    
        # Union Z extents:
        # zmin = -cyl_height/2 = -20 (from cylinder bottom)
        # zmax = cyl_height/2  = +20 (from cylinder top, which is above cap top z=18)
        union_zmin = -cyl_height / 2   # -20
        union_zmax = cyl_height / 2    # +20  (cylinder top > cap top)
        union_zlen = union_zmax - union_zmin  # 40
    
        # Volume calculation:
        # Overlap region = cylinder (r=10) within cap Z range [10, 18] → height = cap_height = 8
        cyl_vol     = math.pi * cyl_radius**2 * cyl_height
        cap_vol     = math.pi * cap_radius**2 * cap_height
        overlap_vol = math.pi * cyl_radius**2 * cap_height   # cylinder inside cap z-range
        expected_union_vol = cyl_vol + cap_vol - overlap_vol
    
        # --- Step 1: Create the base cylinder ---
        # Cylinder centered at origin: spans z = -20 to +20
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.4f}, Expected: {cyl_vol:.4f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] BBox {'PASS' if abs(bb.xlen - 2*cyl_radius) < 0.01 and abs(bb.ylen - 2*cyl_radius) < 0.01 and abs(bb.zlen - cyl_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] Volume {'PASS' if abs(vol - cyl_vol) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Create the larger cap disk near the top of the cylinder ---
        # Cap bottom at z=10, top at z=18 (cap_height=8)
        cap = (
            cq.Workplane(cq.Plane(origin=(0, 0, cap_z_bottom), normal=(0, 0, 1)))
            .circle(cap_radius)
            .extrude(cap_height)
        )
    
        # --- Debug: Step 2 (cap alone) ---
        bb_cap = cap.val().BoundingBox()
        vol_cap = cap.val().Volume()
        face_count_cap = cap.faces().size()
        print(f"\n[Step 2 - Cap Disk] BoundingBox: x={bb_cap.xlen:.2f}, y={bb_cap.ylen:.2f}, z={bb_cap.zlen:.2f}")
        print(f"[Step 2 - Cap Disk] Expected BBox: x={2*cap_radius:.2f}, y={2*cap_radius:.2f}, z={cap_height:.2f}")
        print(f"[Step 2 - Cap Disk] Volume: {vol_cap:.4f}, Expected: {cap_vol:.4f}")
        print(f"[Step 2 - Cap Disk] Face count: {face_count_cap} (expected 3: top, bottom, side)")
        print(f"[Step 2 - Cap Disk] Cap Z range: zmin={bb_cap.zmin:.2f}, zmax={bb_cap.zmax:.2f}")
        print(f"[Step 2 - Cap Disk] Expected Z range: zmin={cap_z_bottom:.2f}, zmax={cap_z_bottom + cap_height:.2f}")
        print(f"[Step 2 - Cap Disk] BBox {'PASS' if abs(bb_cap.xlen - 2*cap_radius) < 0.01 and abs(bb_cap.ylen - 2*cap_radius) < 0.01 and abs(bb_cap.zlen - cap_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Cap Disk] Volume {'PASS' if abs(vol_cap - cap_vol) < 0.1 else 'MISMATCH'}")
    
        # --- Step 3: Union the cylinder and the cap ---
        result = result.union(cap)
    
        # --- Debug: Step 3 ---
        bb_union = result.val().BoundingBox()
        vol_union = result.val().Volume()
        face_count_union = result.faces().size()
        print(f"\n[Step 3 - Union] BoundingBox: x={bb_union.xlen:.2f}, y={bb_union.ylen:.2f}, z={bb_union.zlen:.2f}")
        print(f"[Step 3 - Union] Expected BBox: x={2*cap_radius:.2f}, y={2*cap_radius:.2f}, z={union_zlen:.2f}")
        print(f"[Step 3 - Union] Z range: zmin={bb_union.zmin:.2f}, zmax={bb_union.zmax:.2f}")
        print(f"[Step 3 - Union] Expected Z range: zmin={union_zmin:.2f}, zmax={union_zmax:.2f}")
        print(f"[Step 3 - Union] Volume: {vol_union:.4f}, Expected: {expected_union_vol:.4f}")
        print(f"[Step 3 - Union] Face count: {face_count_union}")
        print(f"[Step 3 - Union] BBox {'PASS' if abs(bb_union.xlen - 2*cap_radius) < 0.01 and abs(bb_union.ylen - 2*cap_radius) < 0.01 and abs(bb_union.zlen - union_zlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Union] Volume {'PASS' if abs(vol_union - expected_union_vol) < 1.0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - 2*cap_radius) < TOL, \
            f"X extent: expected {2*cap_radius:.2f}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - 2*cap_radius) < TOL, \
            f"Y extent: expected {2*cap_radius:.2f}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - union_zlen) < TOL, \
            f"Z extent: expected {union_zlen:.2f}, got {bb_f.zlen:.4f}"
    
        # Z range: bottom at -20 (cylinder bottom), top at +20 (cylinder top)
        assert abs(bb_f.zmin - union_zmin) < TOL, \
            f"Z min: expected {union_zmin:.2f}, got {bb_f.zmin:.4f}"
        assert abs(bb_f.zmax - union_zmax) < TOL, \
            f"Z max: expected {union_zmax:.2f}, got {bb_f.zmax:.4f}"
    
        # Volume check (within 1% tolerance)
        vol_f = result.val().Volume()
        assert abs(vol_f - expected_union_vol) / expected_union_vol < 0.01, \
            f"Volume: expected ~{expected_union_vol:.2f}, got {vol_f:.4f}"
    
        # Cylindrical faces: at least 2 (cylinder body + cap side)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, \
            f"Expected at least 2 cylindrical faces, got {cyl_faces}"
    
        # Planar faces: at least 3 (bottom of cylinder, annular ring at z=10, top of cylinder)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 3, \
            f"Expected at least 3 planar faces, got {plane_faces}"
    
        # Top face: cylinder top at z=+20 (higher than cap top at z=18)
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - union_zmax) < TOL, \
            f"Top face Z center: expected {union_zmax:.2f}, got {top_face_z:.4f}"
    
        # Bottom face: cylinder bottom at z=-20
        bot_face_z = result.faces("<Z").val().Center().z
        assert abs(bot_face_z - union_zmin) < TOL, \
            f"Bottom face Z center: expected {union_zmin:.2f}, got {bot_face_z:.4f}"
    
        # Point inside the cylinder body (mid-height) should be inside the solid
        inside_cyl = result.val().isInside((0, 0, 0))
        assert inside_cyl, "Point (0,0,0) should be inside the cylinder body"
    
        # Point inside the cap (within cap radius, within cap Z range) should be inside
        inside_cap = result.val().isInside((15, 0, 14))
        assert inside_cap, "Point (15,0,14) should be inside the cap disk"
    
        # Point outside both (beyond cap radius) should NOT be inside
        outside = result.val().isInside((25, 0, 14))
        assert not outside, "Point (25,0,14) should be outside the solid"
    
        # Point above cylinder top should NOT be inside (cap top is below cylinder top)
        outside_top = result.val().isInside((0, 0, 22))
        assert not outside_top, "Point (0,0,22) should be outside the solid (above cylinder top)"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00982481/gpt_generated.stl')
