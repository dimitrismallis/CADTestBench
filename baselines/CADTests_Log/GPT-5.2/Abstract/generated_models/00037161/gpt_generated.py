import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        side = 40.0          # square side length (X and Y)
        thickness = 5.0      # plate thickness (Z)
        cut_w = 8.0          # inner empty rectangle width (X)
        cut_h = 4.0          # inner empty rectangle height (Y)
    
        TOL = 1e-3
    
        # --- Step 1: Create square plate (square "3D square") ---
        result = cq.Workplane("XY").box(side, side, thickness, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Square plate] BoundingBox (x,y,z)=({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"[Step 1 - Square plate] Expected (x,y,z)=({side:.3f}, {side:.3f}, {thickness:.3f})")
        print(f"[Step 1 - Square plate] Volume={s1.Volume():.3f} Expected={side*side*thickness:.3f}")
        print(f"[Step 1 - Square plate] Faces={result.faces().size()} Expected=6")
        print(
            "[Step 1 - Square plate] "
            + ("PASS" if (abs(bb1.xlen-side) < TOL and abs(bb1.ylen-side) < TOL and abs(bb1.zlen-thickness) < TOL) else "MISMATCH: dimensions wrong")
        )
    
        # --- Step 2: Cut tiny centered rectangle through all (empty rectangle in center) ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(cut_w, cut_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = side * side * thickness - (cut_w * cut_h * thickness)
        print(f"[Step 2 - Center rectangular cutout] BoundingBox (x,y,z)=({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"[Step 2 - Center rectangular cutout] Expected extents unchanged (x,y,z)=({side:.3f}, {side:.3f}, {thickness:.3f})")
        print(f"[Step 2 - Center rectangular cutout] Volume={s2.Volume():.3f} Expected={expected_vol2:.3f}")
        print(f"[Step 2 - Center rectangular cutout] Faces={result.faces().size()} (should be > 6 due to cutout)")
        print(f"[Step 2 - Center rectangular cutout] Planar faces={result.faces('%Plane').size()} (should be >= 6)")
        print(f"[Step 2 - Center rectangular cutout] Cylindrical faces={result.faces('%Cylinder').size()} Expected=0")
        print(
            "[Step 2 - Center rectangular cutout] "
            + ("PASS" if (abs(bb2.xlen-side) < TOL and abs(bb2.ylen-side) < TOL and abs(bb2.zlen-thickness) < TOL) else "MISMATCH: overall dims changed")
        )
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - side) < TOL, f"Overall X: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # The cut should increase face count above a simple box (6)
        face_count = result.faces().size()
        assert face_count > 6, f"Face count: expected > 6 after cutout, got {face_count}"
    
        # No cylindrical faces expected (rectangular cutout)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Volume check (box minus rectangular prism cut)
        expected_vol = side * side * thickness - (cut_w * cut_h * thickness)
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Ensure there are interior vertical planar faces from the cutout:
        # For a through rectangular cut: we expect 4 interior vertical planar faces (one per side of rectangle).
        # We can at least assert there are more than the 4 outer vertical faces of the original box.
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 10, f"Planar faces: expected >= 10 (6 outer + 4 inner), got {planar_faces}"
    
        # Center of mass should remain at origin due to symmetry
        c = cq.Shape.centerOfMass(final)
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, f"Center of mass: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00037161/gpt_generated.stl')
