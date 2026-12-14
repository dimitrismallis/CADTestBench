import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R1 = 20.0          # base radius
        H1 = 20.0          # base height
        R2 = R1 / 2.0      # top radius
        H2 = 10.0          # top height (smaller than base)
        TOL = 1e-3
    
        # --- Step 1: Base cylinder (circle sketch -> extrude) ---
        result = cq.Workplane("XY").circle(R1).extrude(H1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = math.pi * (R1 ** 2) * H1
        print("[Step 1 - Base cylinder]")
        print(f"  BoundingBox (x,y,z): {bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} (expected: {2*R1:.3f}, {2*R1:.3f}, {H1:.3f})")
        print(f"  zmin={bb1.zmin:.3f}, zmax={bb1.zmax:.3f} (expected: 0.000 to {H1:.3f})")
        print(f"  Volume: {vol1:.3f} (expected: {expected_vol1:.3f})")
        print(f"  Faces: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        ok1 = (abs(bb1.xlen - 2*R1) < 1e-2 and abs(bb1.ylen - 2*R1) < 1e-2 and abs(bb1.zlen - H1) < 1e-2)
        print(f"  {'PASS' if ok1 else 'MISMATCH: base cylinder dimensions wrong'}")
    
        # --- Step 2: Top cylinder (smaller concentric circle on top face -> extrude) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(R2).extrude(H2)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = expected_vol1 + (math.pi * (R2 ** 2) * H2)
        print("[Step 2 - Add top cylinder]")
        print(f"  BoundingBox (x,y,z): {bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} (expected: {2*R1:.3f}, {2*R1:.3f}, {H1+H2:.3f})")
        print(f"  zmin={bb2.zmin:.3f}, zmax={bb2.zmax:.3f} (expected: 0.000 to {H1+H2:.3f})")
        print(f"  Volume: {vol2:.3f} (expected: {expected_vol2:.3f})")
        print(f"  Faces: {result.faces().size()} (expected: 5 for a 2-tier stepped cylinder)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        ok2 = (abs(bb2.xlen - 2*R1) < 1e-2 and abs(bb2.ylen - 2*R1) < 1e-2 and abs(bb2.zlen - (H1+H2)) < 1e-2)
        print(f"  {'PASS' if ok2 else 'MISMATCH: overall dimensions wrong after adding top tier'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - 2 * R1) < 1e-2, f"Overall X size: expected {2*R1}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R1) < 1e-2, f"Overall Y size: expected {2*R1}, got {bb.ylen}"
        assert abs(bb.zlen - (H1 + H2)) < 1e-2, f"Overall Z size: expected {H1+H2}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-2, f"Overall zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (H1 + H2)) < 1e-2, f"Overall zmax: expected {H1+H2}, got {bb.zmax}"
    
        # Face type sanity checks
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical face count: expected 2 (outer + upper), got {cyl_faces}"
        assert plane_faces == 3, f"Planar face count: expected 3 (bottom + step annulus + top), got {plane_faces}"
        assert result.faces().size() == 5, f"Total face count: expected 5, got {result.faces().size()}"
    
        # Volume check (allow small kernel tolerance)
        V1 = math.pi * (R1 ** 2) * H1
        V2 = math.pi * (R2 ** 2) * H2
        expected_vol = V1 + V2
        actual_vol = final_solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # Centering check in X/Y: should be centered at x=y=0
        c = final_solid.Center()  # centroid (center of mass)
        assert abs(c.x) < TOL, f"Centroid.x: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Centroid.y: expected ~0, got {c.y}"
    
        # Centroid Z for a two-tier stack: volume-weighted average of each tier's centroid
        z1 = H1 / 2.0                   # centroid of base cylinder
        z2 = H1 + H2 / 2.0              # centroid of top cylinder
        expected_cz = (V1 * z1 + V2 * z2) / (V1 + V2)
        assert abs(c.z - expected_cz) < 1e-2, f"Centroid.z: expected {expected_cz}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00995843/gpt_generated.stl')
