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
        # --- Parameters ---
        plate_w = 60.0
        plate_h = 60.0
        plate_t = 8.0
    
        big_hole_d = 30.0
        small_hole_d = 10.0
        small_offset_x = 22.0  # center-to-center from origin, left/right
    
        # --- Step 1: Base rectangle plate, extruded ---
        result = cq.Workplane("XY").rect(plate_w, plate_h).extrude(plate_t)
    
        # --- Step 2: Large center circular cut (empty circle) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(big_hole_d)
    
        # --- Step 3: Two small circular cuts left and right of the large hole ---
        result = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([(-small_offset_x, 0.0), (small_offset_x, 0.0)])
            .hole(small_hole_d)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - plate_w) < TOL, f"Overall X: expected {plate_w}, got {bb.xlen}"
        assert abs(bb.ylen - plate_h) < TOL, f"Overall Y: expected {plate_h}, got {bb.ylen}"
        assert abs(bb.zlen - plate_t) < TOL, f"Overall Z: expected {plate_t}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole face count: 3 cylindrical faces (one per through-hole)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (3 through-holes), got {cyl_faces}"
    
        # Planar faces: top and bottom plus 4 outer sides = 6
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar faces: expected 6 (2 caps + 4 sides), got {plane_faces}"
    
        # Volume check: plate minus 3 cylindrical holes
        plate_vol = plate_w * plate_h * plate_t
        big_vol = math.pi * (big_hole_d / 2.0) ** 2 * plate_t
        small_vol = 2.0 * math.pi * (small_hole_d / 2.0) ** 2 * plate_t
        expected_vol = plate_vol - big_vol - small_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Center of mass should remain at (0,0,plate_t/2) due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - plate_t / 2.0) < TOL, f"Center of mass Z: expected {plate_t/2.0}, got {com.z}"
    
        # Robust hole verification using point containment sampling
        big_r = big_hole_d / 2.0
        small_r = small_hole_d / 2.0
    
        # z samples well away from the faces to avoid boundary tolerances
        z_samples = [plate_t * 0.2, plate_t * 0.5, plate_t * 0.8]
    
        # For each hole: pick a point inside the void (must be outside solid)
        # and a point just outside its radius (must be inside solid), choosing +Y
        # direction to avoid accidentally landing in another hole along X.
        hole_specs = [
            ((0.0, 0.0), big_r, "big"),
            ((-small_offset_x, 0.0), small_r, "small_left"),
            ((small_offset_x, 0.0), small_r, "small_right"),
        ]
    
        for (cx, cy), r, label in hole_specs:
            # point well inside the hole radius
            p_void_xy = (cx, cy + 0.3 * r)
            for z in z_samples:
                p_void = (p_void_xy[0], p_void_xy[1], z)
                assert not solid.isInside(p_void, tolerance=1e-6), (
                    f"Hole void check ({label}): expected point {p_void} to be outside solid (in hole), but it was inside"
                )
    
            # point just outside the hole radius (material), still inside plate boundary
            p_mat_xy = (cx, cy + 1.15 * r)
            assert abs(p_mat_xy[0]) <= plate_w / 2.0 - 0.5, (
                f"Test point X for ({label}) not safely within plate: x={p_mat_xy[0]}"
            )
            assert abs(p_mat_xy[1]) <= plate_h / 2.0 - 0.5, (
                f"Test point Y for ({label}) not safely within plate: y={p_mat_xy[1]}"
            )
            p_mat = (p_mat_xy[0], p_mat_xy[1], plate_t * 0.5)
            assert solid.isInside(p_mat, tolerance=1e-6), (
                f"Hole boundary/material check ({label}): expected point {p_mat} to be inside solid, but it was not"
            )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00034239/gpt_generated.stl')
