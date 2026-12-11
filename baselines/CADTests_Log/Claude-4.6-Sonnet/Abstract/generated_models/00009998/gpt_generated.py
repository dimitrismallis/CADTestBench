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
        length = 100.0   # long dimension (X)
        width  = 20.0    # short dimension (Y)
        height = 10.0    # extrusion height (Z)
        cyl_radius = width / 3.0   # ≈ 6.667 mm
        cyl_height = height        # same height as base slab
    
        # "Place a cylinder on one side of the rectangle very close to the edge"
        # The cylinder is placed near the +X short edge, protruding slightly beyond it.
        # offset_from_edge: how far the cylinder center is from the +X face of the box
        offset_from_edge = 2.0  # cylinder center is 2mm inside the +X edge
        cyl_x = length / 2.0 - offset_from_edge   # 48 mm from center of box
        cyl_y = 0.0
    
        # The box is centered at origin: spans X=[-50,+50], Y=[-10,+10], Z=[-5,+5]
        # The cylinder must also be centered at Z=0 to match the box Z range.
        # We start the cylinder workplane at Z=-height/2 so extrude goes from -5 to +5.
    
        # --- Step 1: Extruded rectangle (base slab), centered at origin ---
        base = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = length * width * height
        print(f"[Step 1 - Base slab] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base slab] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base slab] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Base slab] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base slab] Z range: [{bb1.zmin:.2f}, {bb1.zmax:.2f}] (expected [-5, +5])")
        print(f"[Step 1 - Base slab] Length/Width ratio: {length/width:.2f} (expected ~5.0)")
        print(f"[Step 1 - Base slab] {'PASS' if abs(bb1.xlen - length) < 0.01 and abs(bb1.ylen - width) < 0.01 and abs(bb1.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create cylinder near the +X edge, protruding beyond it ---
        # Start workplane at Z = -height/2 so the cylinder spans Z=[-5, +5], matching the box.
        cylinder = (
            cq.Workplane(cq.Plane(origin=(cyl_x, cyl_y, -height / 2.0),
                                  xDir=(1, 0, 0),
                                  normal=(0, 0, 1)))
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = cylinder.val().BoundingBox()
        vol2 = cylinder.val().Volume()
        expected_vol2 = math.pi * cyl_radius**2 * cyl_height
        print(f"\n[Step 2 - Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cylinder] Expected diameter: {2*cyl_radius:.2f}, height: {cyl_height:.2f}")
        print(f"[Step 2 - Cylinder] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Cylinder] Z range: [{bb2.zmin:.2f}, {bb2.zmax:.2f}] (expected [-5, +5])")
        print(f"[Step 2 - Cylinder] Cylinder center X: {cyl_x:.3f}")
        print(f"[Step 2 - Cylinder] Cylinder protrudes beyond +X edge by: {cyl_radius - offset_from_edge:.3f} mm")
        print(f"[Step 2 - Cylinder] Cylinder radius / width = {cyl_radius/width:.3f} (expected ~0.333)")
        cyl_dim_ok = abs(bb2.xlen - 2*cyl_radius) < 0.01 and abs(bb2.ylen - 2*cyl_radius) < 0.01 and abs(bb2.zlen - cyl_height) < 0.01
        print(f"[Step 2 - Cylinder] {'PASS' if cyl_dim_ok else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 3: Union cylinder with base slab ---
        result = base.union(cylinder)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol2_actual = math.pi * cyl_radius**2 * cyl_height
        # Box: X=[-50, +50], Cylinder: X=[cyl_x-r, cyl_x+r] = [41.333, 54.667]
        # Union xmin=-50, xmax=54.667 => xlen=104.667
        expected_xlen = length / 2.0 + cyl_x + cyl_radius
        # Y: cylinder diameter=13.333 < width=20, so ylen stays 20
        # Z: both span [-5,+5], so zlen=10
        print(f"\n[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Expected: xlen={expected_xlen:.2f}, ylen={width:.2f}, zlen={height:.2f}")
        print(f"[Step 3 - Union] Z range: [{bb3.zmin:.2f}, {bb3.zmax:.2f}] (expected [-5, +5])")
        print(f"[Step 3 - Union] Volume: {vol3:.2f}")
        print(f"[Step 3 - Union] Sum of parts (upper bound): {expected_vol1 + expected_vol2_actual:.2f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        xlen_ok = abs(bb3.xlen - expected_xlen) < 0.5
        ylen_ok = abs(bb3.ylen - width) < 0.5
        zlen_ok = abs(bb3.zlen - height) < 0.5
        print(f"[Step 3 - Union] Dimension check: {'PASS' if xlen_ok and ylen_ok and zlen_ok else 'MISMATCH'}")
        print(f"[Step 3 - Union] Volume sanity: {'PASS' if vol3 < expected_vol1 + expected_vol2_actual and vol3 > expected_vol1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5  # mm tolerance
    
        bb = result.val().BoundingBox()
    
        # Y should match the base slab (cylinder diameter < width, so no Y expansion)
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen:.3f}"
    
        # Z should match the base slab height (both box and cylinder span same Z range)
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen:.3f}"
    
        # Z range should be centered: zmin=-5, zmax=+5
        assert abs(bb.zmin - (-height / 2.0)) < TOL, \
            f"Z min: expected {-height/2.0}, got {bb.zmin:.3f}"
        assert abs(bb.zmax - (height / 2.0)) < TOL, \
            f"Z max: expected {height/2.0}, got {bb.zmax:.3f}"
    
        # X should be larger than length (cylinder protrudes beyond +X edge)
        assert bb.xlen > length, \
            f"X should be > {length} due to cylinder protrusion, got {bb.xlen:.3f}"
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected ~{expected_xlen:.2f}, got {bb.xlen:.3f}"
    
        # Length/width ratio of base rectangle
        assert length / width >= 4.5, \
            f"Length/width ratio should be ~5, got {length/width:.2f}"
    
        # Cylinder radius ≈ 1/3 of width
        assert abs(cyl_radius - width / 3.0) < 0.01, \
            f"Cylinder radius should be ~width/3={width/3:.3f}, got {cyl_radius:.3f}"
    
        # Volume checks
        vol_final = result.val().Volume()
        expected_vol2_calc = math.pi * cyl_radius**2 * cyl_height
        assert vol_final > expected_vol1, \
            f"Union volume should exceed base volume: {vol_final:.2f} vs {expected_vol1:.2f}"
        assert vol_final < expected_vol1 + expected_vol2_calc + 1.0, \
            f"Union volume should be <= sum of parts: {vol_final:.2f} vs {expected_vol1 + expected_vol2_calc:.2f}"
    
        # Should have exactly 1 cylindrical face
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 1, \
            f"Expected 1 cylindrical face, got {cyl_faces}"
    
        # Single connected solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Point inside the protruding cylinder part (beyond +X edge of box)
        protrude_x = length / 2.0 + (cyl_radius - offset_from_edge) / 2.0
        test_point_cyl = (protrude_x, 0, 0)  # Z=0 is center of both shapes
        assert result.val().isInside(test_point_cyl), \
            f"Point {test_point_cyl} should be inside the solid (cylinder protrusion)"
    
        # Point inside the base slab
        base_point = (0, 0, 0)
        assert result.val().isInside(base_point), \
            f"Point {base_point} should be inside the solid (base slab)"
    
        # Point outside (beyond cylinder in +X)
        outside_point = (length / 2.0 + cyl_radius + 1.0, 0, 0)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be OUTSIDE the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009998/gpt_generated.stl')
