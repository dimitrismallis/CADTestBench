import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        R = 20.0                 # disk radius
        THK = 6.0                # disk thickness (extrude height)
        bolt_square = 24.0       # hole pattern is a square of this side length (center-to-center)
        hole_d = 4.0             # hole diameter (through)
    
        TOL = 1e-2
    
        # --- Step 1: Create a circle and extrude it into a disk ---
        result = cq.Workplane("XY").circle(R).extrude(THK)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_x = 2 * R
        expected_y = 2 * R
        expected_z = THK
        expected_vol1 = math.pi * (R ** 2) * THK
        print("[Step 1 - Disk] BoundingBox "
              f"x={bb1.xlen:.2f} (exp {expected_x:.2f}), "
              f"y={bb1.ylen:.2f} (exp {expected_y:.2f}), "
              f"z={bb1.zlen:.2f} (exp {expected_z:.2f})")
        print(f"[Step 1 - Disk] Volume={s1.Volume():.2f} (exp ~{expected_vol1:.2f})")
        print(f"[Step 1 - Disk] Faces total={result.faces().size()} (exp 3 for a cylinder)")
        print(f"[Step 1 - Disk] Cylindrical faces={result.faces('%Cylinder').size()} (exp 1)")
        print("[Step 1 - Disk] "
              f"{'PASS' if abs(bb1.xlen-expected_x) < TOL and abs(bb1.ylen-expected_y) < TOL and abs(bb1.zlen-expected_z) < TOL else 'MISMATCH: disk dimensions'}")
    
        # --- Step 2: Add 4 through-holes on a square pattern ---
        # Construction square defines the 4 hole centers.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(bolt_square, bolt_square, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        hole_r = hole_d / 2.0
        expected_hole_vol = 4.0 * math.pi * (hole_r ** 2) * THK
        expected_vol2 = expected_vol1 - expected_hole_vol
        print("[Step 2 - 4 Holes] BoundingBox "
              f"x={bb2.xlen:.2f} (exp {expected_x:.2f}), "
              f"y={bb2.ylen:.2f} (exp {expected_y:.2f}), "
              f"z={bb2.zlen:.2f} (exp {expected_z:.2f})")
        print(f"[Step 2 - 4 Holes] Volume={s2.Volume():.2f} (exp ~{expected_vol2:.2f})")
        # Each through-hole typically introduces 1 cylindrical face (the wall). 4 holes -> 4 + outer cylinder (1) = 5
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - 4 Holes] Cylindrical faces={cyl_faces} (exp 5: 1 outer + 4 holes)")
        print(f"[Step 2 - 4 Holes] Faces total={result.faces().size()} (info)")
        print("[Step 2 - 4 Holes] "
              f"{'PASS' if abs(bb2.xlen-expected_x) < TOL and abs(bb2.ylen-expected_y) < TOL and abs(bb2.zlen-expected_z) < TOL else 'MISMATCH: overall dims changed'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Sanity: should still be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole presence check via cylindrical faces count:
        # - 1 cylindrical face for the outer wall
        # - 4 cylindrical faces for the 4 through-holes
        expected_cyl_faces = 5
        assert result.faces("%Cylinder").size() == expected_cyl_faces, (
            f"Cylindrical faces: expected {expected_cyl_faces} (1 outer + 4 holes), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (allow small tolerance due to kernel numeric effects)
        expected_vol = expected_vol2
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Simple centering check: disk should be centered around origin in X/Y (symmetry)
        c = final.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY: expected near (0,0), got ({c.x}, {c.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00034243/gpt_generated.stl')
