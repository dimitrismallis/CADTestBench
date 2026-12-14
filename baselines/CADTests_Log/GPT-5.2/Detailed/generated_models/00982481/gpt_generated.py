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
        # Parameters
        d1 = 0.681818
        r1 = d1 / 2.0
        h1 = 0.681818
    
        d2 = 1.5
        r2 = d2 / 2.0
        h2 = 0.252273
    
        # --- Step 1: Base cylinder (D=0.681818, H=0.681818), sitting on XY plane (z=0..h1) ---
        result = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        v1 = math.pi * (r1 ** 2) * h1
        print(f"[Step 1 - Base cylinder] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base cylinder] Expected BB: x~{d1:.6f}, y~{d1:.6f}, z~{h1:.6f}")
        print(f"[Step 1 - Base cylinder] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} (expected: 0..{h1:.6f})")
        print(f"[Step 1 - Base cylinder] Volume={s1.Volume():.9f}, expected~{v1:.9f}")
        print(f"[Step 1 - Base cylinder] Faces total={result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        step1_ok = (
            abs(bb1.xlen - d1) < 1e-3 and
            abs(bb1.ylen - d1) < 1e-3 and
            abs(bb1.zlen - h1) < 1e-3 and
            abs(bb1.zmin - 0.0) < 1e-3 and
            abs(bb1.zmax - h1) < 1e-3
        )
        print(f"[Step 1 - Base cylinder] {'PASS' if step1_ok else 'MISMATCH: base cylinder dimensions/placement wrong'}")
    
        # --- Step 2: Top larger cylinder segment (D=1.5, H=0.252273) on top face of base cylinder ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(h2)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        v2 = math.pi * (r2 ** 2) * h2
        expected_vol2 = v1 + v2
        print(f"[Step 2 - Add top segment] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Add top segment] Expected BB: x~{d2:.6f}, y~{d2:.6f}, z~{(h1+h2):.6f}")
        print(f"[Step 2 - Add top segment] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected: 0..{(h1+h2):.6f})")
        print(f"[Step 2 - Add top segment] Volume={s2.Volume():.9f}, expected~{expected_vol2:.9f}")
        print(f"[Step 2 - Add top segment] Faces total={result.faces().size()} (expected: 5 for two stacked cylinders with a step)")
        print(f"[Step 2 - Add top segment] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 2)")
        step2_ok = (
            abs(bb2.xlen - d2) < 1e-3 and
            abs(bb2.ylen - d2) < 1e-3 and
            abs(bb2.zlen - (h1 + h2)) < 1e-3 and
            abs(bb2.zmin - 0.0) < 1e-3 and
            abs(bb2.zmax - (h1 + h2)) < 1e-3
        )
        print(f"[Step 2 - Add top segment] {'PASS' if step2_ok else 'MISMATCH: overall dimensions/placement wrong'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - d2) < 1e-3, f"Overall X size: expected {d2}, got {bb.xlen}"
        assert abs(bb.ylen - d2) < 1e-3, f"Overall Y size: expected {d2}, got {bb.ylen}"
        assert abs(bb.zlen - (h1 + h2)) < 1e-3, f"Overall Z size: expected {h1+h2}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-3, f"Overall zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (h1 + h2)) < 1e-3, f"Overall zmax: expected {h1+h2}, got {bb.zmax}"
    
        # Face type counts
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (one per segment), got {cyl_faces}"
        assert plane_faces == 3, f"Planar faces: expected 3 (bottom, step ring, top), got {plane_faces}"
    
        # Total faces
        total_faces = result.faces().size()
        assert total_faces == 5, f"Total faces: expected 5, got {total_faces}"
    
        # Volume check (sum of the two cylinder volumes; they share only an interface face)
        expected_vol = v1 + v2
        got_vol = final.Volume()
        rel_err = abs(got_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {got_vol} (rel err {rel_err:.4f})"
    
        # Center of mass: should be centered in XY, and Z should match volume-weighted centroid
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Center of mass XY: expected ~(0,0), got ({com.x},{com.y})"
    
        z1 = h1 / 2.0
        z2 = h1 + h2 / 2.0
        expected_com_z = (v1 * z1 + v2 * z2) / (v1 + v2)
        assert abs(com.z - expected_com_z) < 1e-3, (
            f"Center of mass Z: expected ~{expected_com_z}, got {com.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00982481/gpt_generated.stl')
