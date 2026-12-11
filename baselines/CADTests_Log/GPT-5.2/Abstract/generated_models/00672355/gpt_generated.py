import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        cyl_d = 50.0
        cyl_r = cyl_d / 2.0
        cyl_h = 30.0
    
        rect_w = 0.8 * cyl_d              # 4/5 of diameter
        rect_h = 0.1 * rect_w             # 1/10 of rectangle width
        boss_h = 0.5 * cyl_h              # half cylinder height
    
        TOL = 1e-2
    
        # --- Step 1: Base cylinder (circle -> extrude) ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (cyl_r ** 2) * cyl_h
        print("[Step 1 - Cylinder] BoundingBox "
              f"x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} "
              f"(expected ~{cyl_d:.2f}, {cyl_d:.2f}, {cyl_h:.2f})")
        print(f"[Step 1 - Cylinder] Volume={s1.Volume():.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Cylinder] Faces={result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        print("[Step 1 - Cylinder] " + (
            "PASS" if (abs(bb1.xlen - cyl_d) < TOL and abs(bb1.ylen - cyl_d) < TOL and abs(bb1.zlen - cyl_h) < TOL)
            else "MISMATCH: cylinder overall dimensions"
        ))
    
        # --- Step 2: Rectangle on top face (centered) and extrude upward to form boss ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(rect_w, rect_h, centered=True)
            .extrude(boss_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        # expected volume = cylinder + rectangular prism boss (no overlap beyond shared face; boss adds full prism volume)
        expected_vol2 = expected_vol1 + (rect_w * rect_h * boss_h)
    
        print("[Step 2 - Top boss] BoundingBox "
              f"x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} "
              f"(expected ~{cyl_d:.2f}, {cyl_d:.2f}, {cyl_h + boss_h:.2f})")
        print(f"[Step 2 - Top boss] Volume={s2.Volume():.2f} (expected {expected_vol2:.2f})")
        print(f"[Step 2 - Top boss] Faces={result.faces().size()} (expected: 3 + 5 = 8 for added rectangular prism)")
        print(f"[Step 2 - Top boss] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 2 - Top boss] Planar faces={result.faces('%Plane').size()} (expected: 7)")
        print("[Step 2 - Top boss] " + (
            "PASS" if (abs(bb2.xlen - cyl_d) < TOL and abs(bb2.ylen - cyl_d) < TOL and abs(bb2.zlen - (cyl_h + boss_h)) < TOL)
            else "MISMATCH: final overall dimensions"
        ))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Dimensions
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X size: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y size: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - (cyl_h + boss_h)) < TOL, f"Overall Z size: expected {cyl_h + boss_h}, got {bb.zlen}"
    
        # Placement (should be centered around origin in X/Y; bottom at z=0 because of extrude from XY)
        assert abs(bb.xmin + cyl_r) < 5*TOL and abs(bb.xmax - cyl_r) < 5*TOL, (
            f"X extents: expected ~[-{cyl_r}, +{cyl_r}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + cyl_r) < 5*TOL and abs(bb.ymax - cyl_r) < 5*TOL, (
            f"Y extents: expected ~[-{cyl_r}, +{cyl_r}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < 5*TOL, f"Z min: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - (cyl_h + boss_h)) < 5*TOL, f"Z max: expected {cyl_h + boss_h}, got {bb.zmax}"
    
        # Face type counts (deterministic for this simple union without fillets)
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert cyl_faces == 1, f"Cylindrical face count: expected 1, got {cyl_faces}"
        assert plane_faces == 7, f"Planar face count: expected 7, got {plane_faces}"
        assert total_faces == 8, f"Total face count: expected 8, got {total_faces}"
    
        # Volume check
        expected_total_vol = expected_vol2
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 1e-3, (
            f"Volume: expected {expected_total_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.6f})"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672355/gpt_generated.stl')
