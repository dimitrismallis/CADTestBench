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
        # Parameters (units as given by prompt)
        base = 0.20312
        height = 0.20312
        extrude_h = 0.75
        rot_deg = -90.0
    
        # --- Step 1: Create 2D right triangle profile on XY plane ---
        tri = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Triangle profile] Stack size:", tri.size())
        print("[Step 1 - Triangle profile] Items on stack:", len(tri.vals()))
        print("[Step 1 - Triangle profile] Faces selected (should be 0 before extrude):", tri.faces().size())
        print("[Step 1 - Triangle profile] Solids selected (should be 0 before extrude):", tri.solids().size())
        if tri.size() > 0:
            bb1 = tri.val().BoundingBox()
            print(f"[Step 1 - Triangle profile] BoundingBox: xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
            print(f"[Step 1 - Triangle profile] Expected (wire-like): xlen~{base:.6f}, ylen~{height:.6f}, zlen~0")
            print("[Step 1 - Triangle profile] PASS/MISMATCH:",
                  "PASS" if (abs(bb1.xlen - base) < 1e-4 and abs(bb1.ylen - height) < 1e-4) else "MISMATCH: profile extents unexpected")
        else:
            print("[Step 1 - Triangle profile] MISMATCH: no geometry on stack")
    
        # --- Step 2: Extrude profile to create triangular prism ---
        prism = tri.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        s2 = prism.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_area = 0.5 * base * height
        expected_vol2 = expected_area * extrude_h
        print(f"[Step 2 - Extrude prism] BoundingBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude prism] Expected BB: xlen~{base:.6f}, ylen~{height:.6f}, zlen~{extrude_h:.6f}")
        print(f"[Step 2 - Extrude prism] Volume: {vol2:.9f}, Expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Extrude prism] Faces: {prism.faces().size()} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude prism] Planar faces: {prism.faces('%Plane').size()} (expected: 5)")
        print("[Step 2 - Extrude prism] PASS/MISMATCH:",
              "PASS" if (abs(bb2.xlen - base) < 1e-4 and abs(bb2.ylen - height) < 1e-4 and abs(bb2.zlen - extrude_h) < 1e-4) else "MISMATCH: extrude dimensions off")
    
        # --- Step 3: Rotate by -90 degrees about global Y-axis ---
        result = prism.rotate((0, 0, 0), (0, 1, 0), rot_deg)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        expected_xlen3 = extrude_h
        expected_ylen3 = height
        expected_zlen3 = base
        print(f"[Step 3 - Rotate -90deg about Y] BoundingBox: xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        print(f"[Step 3 - Rotate -90deg about Y] Expected BB: xlen~{expected_xlen3:.6f}, ylen~{expected_ylen3:.6f}, zlen~{expected_zlen3:.6f}")
        print(f"[Step 3 - Rotate -90deg about Y] Volume: {vol3:.9f}, Expected (unchanged): {expected_vol2:.9f}")
        print(f"[Step 3 - Rotate -90deg about Y] Faces: {result.faces().size()} (expected still: 5)")
        print("[Step 3 - Rotate -90deg about Y] PASS/MISMATCH:",
              "PASS" if (abs(bb3.xlen - expected_xlen3) < 1e-4 and abs(bb3.ylen - expected_ylen3) < 1e-4 and abs(bb3.zlen - expected_zlen3) < 1e-4) else "MISMATCH: rotated dimensions off")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert result.faces().size() == 5, f"Expected 5 faces (triangular prism), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Expected 5 planar faces, got {result.faces('%Plane').size()}"
    
        assert abs(bb.xlen - expected_xlen3) < 1e-4, f"X length: expected {expected_xlen3}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen3) < 1e-4, f"Y length: expected {expected_ylen3}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen3) < 1e-4, f"Z length: expected {expected_zlen3}, got {bb.zlen}"
    
        assert abs(vol - expected_vol2) <= max(1e-9, 1e-6 * expected_vol2), f"Volume: expected {expected_vol2}, got {vol}"
    
        # Centroid check.
        # Original centroid: (base/3, height/3, extrude_h/2).
        # Rotation about +Y by -90° (right-hand rule) maps +Z toward -X and +X toward +Z:
        # (x, z) -> ( -z, x )
        expected_cx = -(extrude_h / 2.0)
        expected_cy = height / 3.0
        expected_cz = base / 3.0
    
        c = final_solid.Center()
        print(f"[Final - Centroid] Center: x={c.x:.9f}, y={c.y:.9f}, z={c.z:.9f}")
        print(f"[Final - Centroid] Expected: x={expected_cx:.9f}, y={expected_cy:.9f}, z={expected_cz:.9f}")
    
        TOL_C = 1e-6
        assert abs(c.x - expected_cx) < TOL_C, f"Center X: expected {expected_cx}, got {c.x}"
        assert abs(c.y - expected_cy) < TOL_C, f"Center Y: expected {expected_cy}, got {c.y}"
        assert abs(c.z - expected_cz) < TOL_C, f"Center Z: expected {expected_cz}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00001977/gpt_generated.stl')
