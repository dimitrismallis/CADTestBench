import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_size = 80.0      # outer square side length
        frame_width = 10.0     # ring/frame wall thickness (in XY)
        thickness = 6.0        # Z thickness
    
        inner_size = outer_size - 2.0 * frame_width
        assert inner_size > 0, "inner_size must be positive; reduce frame_width or increase outer_size"
    
        TOL = 1e-2
    
        # --- Step 1: Outer square plate (box) ---
        result = cq.Workplane("XY").box(outer_size, outer_size, thickness, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = outer_size * outer_size * thickness
        print("[Step 1 - Outer plate] BoundingBox "
              f"x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected {outer_size:.2f}, {outer_size:.2f}, {thickness:.2f})")
        print(f"[Step 1 - Outer plate] Volume={vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Outer plate] Faces={result.faces().size()} (expected 6)")
        print("[Step 1 - Outer plate] "
              f"{'PASS' if (abs(bb1.xlen-outer_size)<TOL and abs(bb1.ylen-outer_size)<TOL and abs(bb1.zlen-thickness)<TOL) else 'MISMATCH: dimensions'}")
    
        # --- Step 2: Cut inner square opening through all (frame creation) ---
        # Make a rectangular cut profile on the top face and cut through all thickness.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = (outer_size * outer_size - inner_size * inner_size) * thickness
        cyl_faces = result.faces("%CYLINDER").size()
        plane_faces = result.faces("%PLANE").size()
        print("[Step 2 - Inner cut] BoundingBox "
              f"x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected unchanged: {outer_size:.2f}, {outer_size:.2f}, {thickness:.2f})")
        print(f"[Step 2 - Inner cut] Volume={vol2:.2f} (expected {expected_vol2:.2f})")
        print(f"[Step 2 - Inner cut] Faces total={result.faces().size()} | planar={plane_faces} | cylindrical={cyl_faces} (expected cyl=0)")
        print("[Step 2 - Inner cut] "
              f"{'PASS' if (abs(bb2.xlen-outer_size)<TOL and abs(bb2.ylen-outer_size)<TOL and abs(bb2.zlen-thickness)<TOL) else 'MISMATCH: outer dimensions changed'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_size) < TOL, f"Overall X: expected {outer_size}, got {bb.xlen}"
        assert abs(bb.ylen - outer_size) < TOL, f"Overall Y: expected {outer_size}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z(thickness): expected {thickness}, got {bb.zlen}"
    
        # Centering: should be centered at origin in XY, symmetric in Z about 0
        c = final.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected ~ (0,0,0), got ({c.x},{c.y},{c.z})"
    
        # Ensure it's a single solid frame
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # No cylindrical faces expected (square opening)
        assert result.faces("%CYLINDER").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%CYLINDER').size()}"
    
        # Volume check (outer prism minus inner prism)
        expected_vol = (outer_size * outer_size - inner_size * inner_size) * thickness
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Sanity: points inside the void should be outside the solid
        # Point at center should be in the hole, so NOT inside solid.
        assert not final.isInside((0, 0, 0), tolerance=1e-6), "Expected center point to be in the cutout (not inside solid)."
        # Point within frame wall should be inside solid (e.g. near +X edge but not at boundary)
        test_pt = (outer_size / 2 - frame_width / 2, 0, 0)
        assert final.isInside(test_pt, tolerance=1e-6), f"Expected point {test_pt} to be inside the frame wall."
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00038614/gpt_generated.stl')
