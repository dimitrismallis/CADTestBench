import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.5
        W = 0.52105
        H = 0.15789
    
        # Given semicircle diameter
        D_semi = 1.701232
        R_semi = D_semi / 2.0
    
        TOL = 1e-3
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        base = result.val()
        bb1 = base.BoundingBox()
        vol1 = base.Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base prism]")
        print(f"  BoundingBox (x,y,z): ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume: {vol1:.9f} expected {exp_vol1:.9f}")
        print(f"  Faces: {result.faces().size()} expected 6")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL) else 'MISMATCH'}")
    
        # --- Step 2: Create an explicit semicircle-profile cutter solid on the +Y long face ---
        # Workplane on +Y face is an XZ plane. We'll build a semicircle in that plane and extrude it inward (-Y)
        # to create a cutter solid, then subtract.
        wp = result.faces(">Y").workplane(centerOption="CenterOfMass")
    
        # Make a closed semicircle wire: chord on local X axis (z=0), arc bulges toward +local Y (global +Z)
        cutter_solid = (
            wp
            .moveTo(-R_semi, 0)
            .threePointArc((0, R_semi), (R_semi, 0))
            .lineTo(-R_semi, 0)
            .close()
            # Extrude inward into the prism; from +Y face, inward is along -workplane normal, i.e. negative distance
            .extrude(-(W + 0.1), combine=False)
        )
    
        # --- Debug: Step 2 ---
        cs = cutter_solid.val()
        cbb = cs.BoundingBox()
        print("[Step 2 - Cutter solid]")
        print(f"  Cutter BB (x,y,z): ({cbb.xlen:.6f}, {cbb.ylen:.6f}, {cbb.zlen:.6f}) (should span ~diameter in X and Z, and ~W in Y)")
        print(f"  Cutter volume: {cs.Volume():.9f}")
        print(f"  Cutter faces: {cutter_solid.faces().size()}")
        print(f"  Cutter cylindrical faces: {cutter_solid.faces('%Cylinder').size()} (expect >=1 if arc created a cylindrical surface on extrude)")
        print(f"  PASS/MISMATCH: {'PASS' if cs.Volume() > 0 else 'MISMATCH'}")
    
        # --- Step 3: Subtract cutter from base prism ---
        result = result.cut(cutter_solid)
    
        # --- Debug: Step 3 ---
        final = result.val()
        bb3 = final.BoundingBox()
        vol3 = final.Volume()
        print("[Step 3 - After cut]")
        print(f"  BoundingBox (x,y,z): ({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected unchanged ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume: {vol3:.9f} (should be < {vol1:.9f})")
        print(f"  Faces: {result.faces().size()} (should be > 6)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expect >=1)")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(bb3.xlen-L)<TOL and abs(bb3.ylen-W)<TOL and abs(bb3.zlen-H)<TOL and vol3 < vol1) else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = final.BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert final.Volume() < exp_vol1, f"Volume: expected less than base {exp_vol1}, got {final.Volume()}"
    
        cyl_cnt = result.faces("%Cylinder").size()
        assert cyl_cnt >= 1, f"Cylindrical faces: expected >=1 from semicircle cut, got {cyl_cnt}"
    
        # Cut is centered in X (profile centered on face) => COM x near 0
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 5e-3, f"Center of mass X: expected ~0 (centered cut), got {com.x}"
    
        # Probe from outside +Y inward should intersect multiple faces due to notch
        probe_point = (0, (W / 2.0) + 1e-2, 0)
        hit_faces = final.facesIntersectedByLine(probe_point, (0, -1, 0))
        assert len(hit_faces) >= 2, f"Probe from +Y should intersect multiple faces due to notch; got {len(hit_faces)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00006892/gpt_generated.stl')
