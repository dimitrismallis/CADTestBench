import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 80.0   # base rectangle length in X
        W = 40.0   # base rectangle width  in Y
        T = 3.0    # slight extrusion thickness in Z
    
        # Hole: "1/8th the size" interpreted as 1/8 of AREA of the original rectangle
        hole_area = (L * W) / 8.0
        hole_aspect = 2.0  # horizontal: wider in X than Y
        hole_wx = math.sqrt(hole_area * hole_aspect)   # size in X
        hole_wy = hole_area / hole_wx                  # size in Y
    
        # Position: centered in X, near bottom edge in Y, but fully inside
        bottom_margin = 4.0  # distance from hole's lower edge to base's lower edge
        hole_center_y = -W/2 + bottom_margin + hole_wy/2
        hole_center_x = 0.0
    
        # --- Step 1: Base rectangle, slightly extruded ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * T
        print(f"[Step 1 - Base plate] BB (x,y,z)=({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base plate] Volume={s1.Volume():.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} expected=6")
        ok1 = (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - T) < 1e-6)
        print(f"[Step 1 - Base plate] {'PASS' if ok1 else 'MISMATCH: base dimensions incorrect'}")
    
        # --- Step 2: Cut rectangular hole (through all), near bottom, horizontal orientation ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(hole_center_x, hole_center_y)
            .rect(hole_wx, hole_wy)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_hole_vol = hole_wx * hole_wy * T
        expected_vol2 = expected_vol1 - expected_hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Rect hole] Hole size (wx,wy)=({hole_wx:.2f}, {hole_wy:.2f}); target area={hole_area:.2f}")
        print(f"[Step 2 - Rect hole] Hole center (x,y)=({hole_center_x:.2f}, {hole_center_y:.2f}) (near bottom: y close to {-W/2:.2f})")
        print(f"[Step 2 - Rect hole] BB (x,y,z)=({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Rect hole] Volume={s2.Volume():.2f} expected~={expected_vol2:.2f} (base - rectangular cut)")
        print(f"[Step 2 - Rect hole] Cylindrical faces={cyl_faces} expected=0 (rectangular cut)")
        ok2 = (abs(bb2.xlen - L) < 1e-6 and abs(bb2.ylen - W) < 1e-6 and abs(bb2.zlen - T) < 1e-6)
        print(f"[Step 2 - Rect hole] {'PASS' if ok2 else 'MISMATCH: overall BB changed unexpectedly'}")
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size unchanged by the cut
        assert abs(bb.xlen - L) < TOL, f"Overall X size: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y size: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z size: expected {T}, got {bb.zlen}"
    
        # Sanity checks on face types: should remain all planar (no cylinders)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check (rectangular prism minus rectangular prism cut)
        expected_vol = (L * W * T) - (hole_wx * hole_wy * T)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
    
        # Hole placement checks using bounding boxes + inside tests:
        # Ensure the hole centerline point is NOT inside solid at mid-thickness (it should be void)
        z_mid = 0.0  # model is centered in Z by default extrusion from sketch? (extrude from XY puts solid in +Z)
        # To avoid ambiguity, compute mid-z from bounding box:
        z_mid = (bb.zmin + bb.zmax) / 2.0
        assert not solid.isInside((0.0, hole_center_y, z_mid), tolerance=1e-6), (
            f"Hole void check failed: point at hole center should be outside solid, "
            f"but isInside returned True at (0, {hole_center_y:.3f}, {z_mid:.3f})"
        )
    
        # Ensure a point below the hole (still inside plate region) is inside solid
        y_inside_below_hole = -W/2 + 1.0
        # This point must not be within the hole; choose x far from center if needed
        x_safe = (hole_wx / 2.0) + 2.0
        # Clamp x_safe inside the plate
        x_safe = min(x_safe, L/2 - 1.0)
        assert solid.isInside((x_safe, y_inside_below_hole, z_mid), tolerance=1e-6), (
            f"Material check failed: expected point inside base to be solid at "
            f"({x_safe:.3f}, {y_inside_below_hole:.3f}, {z_mid:.3f})"
        )
    
        # Ensure hole is near bottom: its center should be in bottom half, and its lower edge should be close to -W/2
        hole_lower_edge_y = hole_center_y - hole_wy/2
        assert hole_center_y < 0, f"Hole center Y should be in bottom half (negative), got {hole_center_y}"
        assert abs(hole_lower_edge_y - (-W/2 + bottom_margin)) < 0.5, (
            f"Hole bottom margin: expected ~{bottom_margin} from bottom edge, "
            f"got {hole_lower_edge_y - (-W/2):.3f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521025/gpt_generated.stl')
