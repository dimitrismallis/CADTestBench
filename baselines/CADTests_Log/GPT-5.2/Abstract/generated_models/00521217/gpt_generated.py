import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        D1 = 100.0           # large cylinder diameter
        H1 = 20.0            # large cylinder height
        R1 = D1 / 2.0
    
        D2 = D1 / 2.0        # half the diameter
        H2 = 5.0 * H1        # five times the length
        R2 = D2 / 2.0
    
        TOL = 1e-2
    
        # --- Step 1: Large cylinder (extruded upward from XY plane) ---
        result = cq.Workplane("XY").circle(R1).extrude(H1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (R1**2) * H1
        print("[Step 1 - Large cylinder] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} "
              f"(expected: {D1:.2f}, {D1:.2f}, {H1:.2f})")
        print(f"[Step 1 - Large cylinder] zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f} (expected: 0.00, {H1:.2f})")
        print(f"[Step 1 - Large cylinder] Volume={s1.Volume():.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Large cylinder] Faces total={result.faces().size()} (expected: 3)")
        print(f"[Step 1 - Large cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        ok1 = (
            abs(bb1.xlen - D1) < TOL and abs(bb1.ylen - D1) < TOL and abs(bb1.zlen - H1) < TOL
            and abs(bb1.zmin - 0.0) < TOL and abs(bb1.zmax - H1) < TOL
        )
        print(f"[Step 1 - Large cylinder] {'PASS' if ok1 else 'MISMATCH: dimensions/placement off'}")
    
        # --- Step 2: Smaller, longer cylinder on the bottom ---
        # Important: Extrude distance is along the workplane normal.
        # On the bottom face, the normal points in -Z, so we extrude +H2 (not -H2) to go downward.
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(R2)
            .extrude(H2)  # goes in -Z direction because bottom face normal is -Z
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 + (math.pi * (R2**2) * H2)  # union (touching at a face => no overlap volume)
        print("[Step 2 - Add bottom cylinder] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} "
              f"(expected: {D1:.2f}, {D1:.2f}, {H1+H2:.2f})")
        print(f"[Step 2 - Add bottom cylinder] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f} (expected: {-H2:.2f}, {H1:.2f})")
        print(f"[Step 2 - Add bottom cylinder] Volume={s2.Volume():.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Add bottom cylinder] Solids={result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Add bottom cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 2)")
        ok2 = (
            abs(bb2.xlen - D1) < TOL and abs(bb2.ylen - D1) < TOL and abs(bb2.zlen - (H1 + H2)) < TOL
            and abs(bb2.zmin - (-H2)) < TOL and abs(bb2.zmax - H1) < TOL
        )
        print(f"[Step 2 - Add bottom cylinder] {'PASS' if ok2 else 'MISMATCH: union or dimensions/placement off'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - D1) < TOL, f"Overall X length: expected {D1}, got {bb.xlen}"
        assert abs(bb.ylen - D1) < TOL, f"Overall Y length: expected {D1}, got {bb.ylen}"
        assert abs(bb.zlen - (H1 + H2)) < TOL, f"Overall Z length: expected {H1+H2}, got {bb.zlen}"
        assert abs(bb.zmin - (-H2)) < TOL, f"Overall zmin: expected {-H2}, got {bb.zmin}"
        assert abs(bb.zmax - (H1)) < TOL, f"Overall zmax: expected {H1}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid after fusion, got {result.solids().size()}"
    
        # Volume check
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol2) / expected_vol2
        assert rel_err < 1e-4, f"Volume: expected {expected_vol2}, got {actual_vol} (rel err {rel_err})"
    
        # Feature checks: two cylindrical side faces (one for each cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two cylinders), got {cyl_faces}"
    
        # Topmost and bottommost planar faces should each be unique
        assert result.faces(">Z").size() == 1, f"Topmost face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottommost face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521217/gpt_generated.stl')
