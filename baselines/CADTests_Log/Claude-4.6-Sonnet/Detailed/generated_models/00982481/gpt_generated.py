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
        base_height   = 0.681818
        base_diameter = 0.681818
        base_radius   = base_diameter / 2.0   # 0.340909
    
        cap_height    = 0.252273
        cap_diameter  = 1.5
        cap_radius    = cap_diameter / 2.0    # 0.75
    
        # --- Step 1: Base cylinder (height=0.681818, diameter=0.681818) ---
        # centered=False in Z so it sits on XY plane (z=0 to z=base_height)
        base = (
            cq.Workplane("XY")
            .cylinder(base_height, base_radius, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = math.pi * base_radius**2 * base_height
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={base_diameter:.6f}, y={base_diameter:.6f}, z={base_height:.6f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Base Cylinder] Faces: {base.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb1.zlen - base_height) < 0.001 and abs(bb1.xlen - base_diameter) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Top cap cylinder (diameter=1.5, height=0.252273) ---
        # Place it at z = base_height (top of base cylinder), extending upward
        cap = (
            cq.Workplane("XY")
            .workplane(offset=base_height)
            .cylinder(cap_height, cap_radius, centered=(True, True, False))
        )
    
        # --- Debug: Step 2 ---
        bb2 = cap.val().BoundingBox()
        vol2 = cap.val().Volume()
        expected_vol2 = math.pi * cap_radius**2 * cap_height
        print(f"[Step 2 - Cap Cylinder] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cap Cylinder] Expected BBox: x={cap_diameter:.6f}, y={cap_diameter:.6f}, z={cap_height:.6f}")
        print(f"[Step 2 - Cap Cylinder] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Cap Cylinder] Faces: {cap.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 2 - Cap Cylinder] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - Cap Cylinder] {'PASS' if abs(bb2.zlen - cap_height) < 0.001 and abs(bb2.xlen - cap_diameter) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Union base + cap ---
        result = base.union(cap)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        total_height = base_height + cap_height
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since they share only a face
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Union] Expected BBox: x={cap_diameter:.6f}, y={cap_diameter:.6f}, z={total_height:.6f}")
        print(f"[Step 3 - Union] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print(f"[Step 3 - Union] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.zlen - total_height) < 0.001 and abs(bb3.xlen - cap_diameter) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.005
        total_height = base_height + cap_height
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - cap_diameter) < TOL, \
            f"Overall X: expected {cap_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - cap_diameter) < TOL, \
            f"Overall Y: expected {cap_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - total_height) < TOL, \
            f"Overall Z: expected {total_height}, got {bb.zlen}"
    
        # Z extents: base starts at 0, cap ends at total_height
        assert abs(bb.zmin) < TOL, \
            f"zmin: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - total_height) < TOL, \
            f"zmax: expected {total_height}, got {bb.zmax}"
    
        # Volume check
        vol = result.val().Volume()
        expected_vol = math.pi * base_radius**2 * base_height + math.pi * cap_radius**2 * cap_height
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.4f}, got {vol:.4f}"
    
        # Cylindrical faces: 2 (one for base, one for cap)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # The base cylinder should be narrower than the cap
        assert base_diameter < cap_diameter, \
            f"Base diameter {base_diameter} should be less than cap diameter {cap_diameter}"
    
        # Check that a point inside the base cylinder is inside the solid
        base_interior = (0.0, 0.0, base_height / 2.0)
        assert result.val().isInside(base_interior), \
            f"Point {base_interior} should be inside the solid"
    
        # Check that a point inside the cap is inside the solid
        cap_interior = (0.0, 0.0, base_height + cap_height / 2.0)
        assert result.val().isInside(cap_interior), \
            f"Point {cap_interior} should be inside the solid"
    
        # Check that a point outside the base but inside the cap's XY extent is NOT in the base region
        # (i.e., at z = base_height/2, x = 0.6 is outside base radius 0.340909 but inside cap radius 0.75)
        outside_base = (0.6, 0.0, base_height / 2.0)
        assert not result.val().isInside(outside_base), \
            f"Point {outside_base} should be OUTSIDE the solid (outside base cylinder)"
    
        # Check that same x=0.6 IS inside the cap region
        inside_cap = (0.6, 0.0, base_height + cap_height / 2.0)
        assert result.val().isInside(inside_cap), \
            f"Point {inside_cap} should be inside the cap cylinder"
    
        print("[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00982481/gpt_generated.stl')
