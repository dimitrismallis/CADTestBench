import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        W = 20.0                     # rectangle width (Y)
        L = 5.0 * W                  # rectangle length (X) ~ 5x width
        T = 10.0                     # rectangle thickness (Z)
        r = W / 3.0                  # cylinder radius ~ 1/3 of width
        cyl_h = T                    # make cylinder same height as base
        eps = 0.2                    # "very close to the edge" inward overlap for robust union
    
        # --- Step 1: Base rectangular prism (extruded rectangle) ---
        # box is centered by default; dimensions: X=L, Y=W, Z=T
        base = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        exp_vol1 = L * W * T
        print(f"[Step 1 - Base] BB (x,y,z)=({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) expected=({L:.3f}, {W:.3f}, {T:.3f})")
        print(f"[Step 1 - Base] Volume={vol1:.3f} expected={exp_vol1:.3f}")
        print(f"[Step 1 - Base] Faces={base.faces().size()} expected=6")
        print(f"[Step 1 - Base] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-T)<1e-6) else 'MISMATCH'}")
    
        # --- Step 2: Cylinder placed on one side of the rectangle, very close to the edge ---
        # Place cylinder on +Y side: rectangle edge at y=+W/2.
        # Put cylinder center at y = W/2 - eps so it slightly overlaps and unions cleanly.
        cyl_center_y = (W / 2.0) - eps
        cyl = (
            cq.Workplane("XY")
            .center(0, cyl_center_y)
            .circle(r)
            .extrude(cyl_h, combine=False)
            .translate((0, 0, -T/2.0))  # align cylinder to span z=[-T/2, +T/2] like the base
        )
    
        # --- Debug: Step 2 ---
        bb2 = cyl.val().BoundingBox()
        vol2 = cyl.val().Volume()
        exp_vol2 = math.pi * (r ** 2) * cyl_h
        print(f"[Step 2 - Cylinder] r={r:.3f} (expected ~W/3={W/3.0:.3f}), h={cyl_h:.3f}")
        print(f"[Step 2 - Cylinder] Center Y={cyl_center_y:.3f} (edge at +{W/2.0:.3f}, eps={eps:.3f})")
        print(f"[Step 2 - Cylinder] BB (x,y,z)=({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) expected zlen~{T:.3f}")
        print(f"[Step 2 - Cylinder] Volume={vol2:.3f} expected={exp_vol2:.3f}")
        print(f"[Step 2 - Cylinder] Cylindrical faces={cyl.faces('%Cylinder').size()} expected>=1")
        print(f"[Step 2 - Cylinder] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.zlen-T)<1e-6 and cyl.faces('%Cylinder').size()>=1) else 'MISMATCH'}")
    
        # --- Step 3: Union cylinder with base ---
        result = base.union(cyl)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        print(f"[Step 3 - Union] BB (x,y,z)=({bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f})")
        print(f"[Step 3 - Union] Volume={vol3:.3f} (should be < base+cyl due to overlap, > base)")
        print(f"[Step 3 - Union] Faces={result.faces().size()} CylFaces={result.faces('%Cylinder').size()}")
        print(f"[Step 3 - Union] PASS/MISMATCH: "
              f"{'PASS' if (vol3 > vol1 and vol3 < (vol1 + vol2)) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # 1) Base proportions (length ~ 5x width)
        assert abs(L / W - 5.0) < 1e-9, f"Length/Width ratio: expected 5, got {L/W}"
    
        # 2) Overall Z size should remain exactly T (cylinder same height, aligned)
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - T) < TOL, f"Overall thickness Z: expected {T}, got {bb.zlen}"
    
        # 3) Overall X should remain L (cylinder centered at x=0 and radius smaller than L/2)
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
    
        # 4) Overall Y should extend beyond rectangle width due to cylinder protruding on +Y side
        # Expected ymax roughly (W/2 - eps) + r; ymin stays about -W/2.
        exp_ymax = (W / 2.0 - eps) + r
        exp_ymin = -W / 2.0
        assert abs(bb.ymin - exp_ymin) < 5e-3, f"Overall ymin: expected ~{exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < 5e-3, f"Overall ymax: expected ~{exp_ymax}, got {bb.ymax}"
        assert bb.ylen > W, f"Overall Y length: expected > {W} due to cylinder, got {bb.ylen}"
    
        # 5) Cylinder sizing: radius about 1/3 of width (within a loose 'approximately' tolerance)
        assert abs(r - (W/3.0)) / (W/3.0) < 0.02, f"Cylinder radius: expected ~{W/3.0}, got {r}"
    
        # 6) Ensure there is at least one cylindrical face in the final solid
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1, got {cyl_faces}"
    
        # 7) Volume sanity: union must be between base volume and sum of volumes
        assert vol3 > exp_vol1, f"Union volume: expected > base {exp_vol1}, got {vol3}"
        assert vol3 < (exp_vol1 + exp_vol2), f"Union volume: expected < base+cyl {exp_vol1+exp_vol2}, got {vol3}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009998/gpt_generated.stl')
