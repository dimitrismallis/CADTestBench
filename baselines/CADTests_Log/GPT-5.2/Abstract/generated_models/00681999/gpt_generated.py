import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        W = 90.0                 # rectangle width
        H = (2.0 / 3.0) * W      # rectangle height (~2/3 of width) -> 60
        S = (1.0 / 3.0) * W      # square side (~1/3 of width) -> 30
        T = 12.0                 # extrusion thickness
    
        # Square cutout placement:
        # top edge of square coincident with top edge center of rectangle
        # => square centered in X, and centered in Y at H/2 - S/2, so y_top = H/2 and y_bottom = 0
        y_sq_center = (H / 2.0) - (S / 2.0)
    
        # --- Step 1: Extrude the base rectangle into a plate ---
        plate = cq.Workplane("XY").rect(W, H).extrude(T)
    
        # --- Debug: Step 1 ---
        bb1 = plate.val().BoundingBox()
        vol1 = plate.val().Volume()
        expected_vol1 = W * H * T
        print(f"[Step 1 - Base plate] BB (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected≈({W:.2f},{H:.2f},{T:.2f})")
        print(f"[Step 1 - Base plate] Volume={vol1:.2f} expected≈{expected_vol1:.2f}")
        print(f"[Step 1 - Base plate] Faces={plate.faces().size()} expected=6")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb1.xlen-W)<1e-2 and abs(bb1.ylen-H)<1e-2 and abs(bb1.zlen-T)<1e-2 else 'MISMATCH: dimensions'}")
    
        # --- Step 2: Cut the square notch through the entire thickness ---
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, y_sq_center)
            .rect(S, S)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (W * H - S * S) * T
        planar_faces2 = result.faces("%Plane").size()
        cyl_faces2 = result.faces("%Cylinder").size()
        y_top = y_sq_center + S / 2.0
        y_bot = y_sq_center - S / 2.0
        print(f"[Step 2 - Cutout applied] BB (x,y,z)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected≈({W:.2f},{H:.2f},{T:.2f})")
        print(f"[Step 2 - Cutout applied] Volume={vol2:.2f} expected≈{expected_vol2:.2f}")
        print(f"[Step 2 - Cutout applied] Faces={result.faces().size()} (expected > 6 due to notch)")
        print(f"[Step 2 - Cutout applied] Planar faces={planar_faces2} (expected >= 10)")
        print(f"[Step 2 - Cutout applied] Cylindrical faces={cyl_faces2} expected=0")
        print(f"[Step 2 - Cutout applied] Square y-top={y_top:.2f} expected={H/2.0:.2f}; y-bottom={y_bot:.2f} expected={0.00:.2f}")
        print(f"[Step 2 - Cutout applied] "
              f"{'PASS' if abs(bb2.xlen-W)<1e-2 and abs(bb2.ylen-H)<1e-2 and abs(bb2.zlen-T)<1e-2 and abs(y_top-H/2.0)<1e-6 and abs(y_bot-0.0)<1e-6 else 'MISMATCH: placement/dims'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - W) < TOL, f"Overall X: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z: expected {T}, got {bb.zlen}"
    
        expected_vol = (W * H - S * S) * T
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Placement/shape checks via inside/outside tests
        # Point that lies inside the notch (at mid-thickness) must be outside the solid:
        assert not solid.isInside((0, y_sq_center, 0), tolerance=1e-6), (
            f"Cutout: expected point in notch to be outside solid at (0,{y_sq_center},0)"
        )
        # Point in material region should be inside:
        assert solid.isInside((0, -H/2 + 1.0, 0), tolerance=1e-6), (
            "Material: expected point near bottom center to be inside solid"
        )
    
        # No cylindrical faces expected for prismatic notch
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Expect additional planar faces due to the notch (outer 6 + 4 inner walls = 10)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 10, f"Planar faces: expected >=10, got {planar_faces}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681999/gpt_generated.stl')
