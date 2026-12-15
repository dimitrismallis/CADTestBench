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
        big_radius   = 20.0   # big cylinder radius
        big_height   = 30.0   # big cylinder height
        small_radius = 15.0   # slightly smaller diameter
        small_height = 50.0   # larger height than big cylinder
    
        # --- Step 1: Big cylinder centered at origin ---
        # Centered=True means it spans Z from -big_height/2 to +big_height/2
        big_cyl = cq.Workplane("XY").cylinder(big_height, big_radius)
    
        # --- Debug: Step 1 ---
        bb1 = big_cyl.val().BoundingBox()
        vol1 = big_cyl.val().Volume()
        expected_vol1 = math.pi * big_radius**2 * big_height
        print(f"[Step 1 - Big Cylinder] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Big Cylinder] Expected BBox: x={2*big_radius:.2f}, y={2*big_radius:.2f}, z={big_height:.2f}")
        print(f"[Step 1 - Big Cylinder] Volume: {vol1:.4f}, Expected: {expected_vol1:.4f}")
        print(f"[Step 1 - Big Cylinder] Faces: {big_cyl.faces().size()} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Big Cylinder] zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f}")
        print(f"[Step 1 - Big Cylinder] {'PASS' if abs(bb1.zlen - big_height) < 0.01 and abs(bb1.xlen - 2*big_radius) < 0.01 else 'MISMATCH: big cylinder dimensions wrong'}")
    
        # --- Step 2: Small cylinder connected to center of big cylinder's base ---
        # Big cylinder base is at Z = -big_height/2
        # Small cylinder should extend downward from that base
        # So small cylinder center is at Z = -big_height/2 - small_height/2
        base_z = -big_height / 2.0                          # Z = -15
        small_center_z = base_z - small_height / 2.0        # Z = -15 - 25 = -40
    
        small_cyl = (
            cq.Workplane("XY")
            .workplane(offset=small_center_z)
            .cylinder(small_height, small_radius)
        )
    
        # --- Debug: Step 2 ---
        bb2 = small_cyl.val().BoundingBox()
        vol2 = small_cyl.val().Volume()
        expected_vol2 = math.pi * small_radius**2 * small_height
        print(f"\n[Step 2 - Small Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Small Cylinder] Expected BBox: x={2*small_radius:.2f}, y={2*small_radius:.2f}, z={small_height:.2f}")
        print(f"[Step 2 - Small Cylinder] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Small Cylinder] zmin={bb2.zmin:.2f} (expected {base_z - small_height:.2f}), zmax={bb2.zmax:.2f} (expected {base_z:.2f})")
        print(f"[Step 2 - Small Cylinder] {'PASS' if abs(bb2.zlen - small_height) < 0.01 and abs(bb2.xlen - 2*small_radius) < 0.01 else 'MISMATCH: small cylinder dimensions wrong'}")
    
        # --- Step 3: Union both cylinders ---
        result = big_cyl.union(small_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since they share only a face
        print(f"\n[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Expected BBox: x={2*big_radius:.2f}, y={2*big_radius:.2f}, z={big_height + small_height:.2f}")
        print(f"[Step 3 - Union] Volume: {vol3:.4f}, Expected ~{expected_vol3:.4f}")
        print(f"[Step 3 - Union] zmin={bb3.zmin:.2f} (expected {-(big_height/2 + small_height):.2f}), zmax={bb3.zmax:.2f} (expected {big_height/2:.2f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 2)")
        print(f"[Step 3 - Union] Planar faces: {result.faces('%Plane').size()} (expected 3: top of big, bottom of small, ring at junction)")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.zlen - (big_height + small_height)) < 0.01 else 'MISMATCH: total height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 2*big_radius) < TOL, \
            f"X extent: expected {2*big_radius:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ylen - 2*big_radius) < TOL, \
            f"Y extent: expected {2*big_radius:.2f}, got {bb.ylen:.2f}"
        assert abs(bb.zlen - (big_height + small_height)) < TOL, \
            f"Z extent: expected {big_height + small_height:.2f}, got {bb.zlen:.2f}"
    
        # Z position checks
        expected_zmin = -(big_height/2 + small_height)
        expected_zmax = big_height / 2
        assert abs(bb.zmin - expected_zmin) < TOL, \
            f"zmin: expected {expected_zmin:.2f}, got {bb.zmin:.2f}"
        assert abs(bb.zmax - expected_zmax) < TOL, \
            f"zmax: expected {expected_zmax:.2f}, got {bb.zmax:.2f}"
    
        # Volume check: sum of both cylinders (they share only a face, no volumetric overlap)
        vol_big   = math.pi * big_radius**2   * big_height
        vol_small = math.pi * small_radius**2 * small_height
        expected_total_vol = vol_big + vol_small
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical faces: 2 (one per cylinder)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Planar faces: top of big cylinder, bottom of small cylinder, annular ring at junction
        planar_faces = result.faces('%Plane').size()
        assert planar_faces == 3, \
            f"Planar faces: expected 3 (top, bottom, ring), got {planar_faces}"
    
        # Big cylinder is wider — check top face is at big_radius extent
        top_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_bb.xlen - 2*big_radius) < TOL, \
            f"Top face X extent: expected {2*big_radius:.2f}, got {top_bb.xlen:.2f}"
    
        # Small cylinder bottom face is at the very bottom
        bot_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_bb.xlen - 2*small_radius) < TOL, \
            f"Bottom face X extent: expected {2*small_radius:.2f}, got {bot_bb.xlen:.2f}"
    
        # Center of mass should be on the Z axis (X=0, Y=0)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00005161/gpt_generated.stl')
