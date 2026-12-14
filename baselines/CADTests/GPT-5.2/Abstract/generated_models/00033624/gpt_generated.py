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
        length = 120.0   # overall X
        width = 30.0     # overall Y
        thickness = 8.0  # overall Z
    
        hole_d = 6.0
        end_margin_x = 12.0          # distance from +X end to hole center
        hole_offset_y = 8.0          # +/- Y offset for the two holes
    
        # --- Step 1: Create a long rectangular plate and extrude ---
        result = cq.Workplane("XY").rect(length, width).extrude(thickness)
    
        # --- Step 2: Create two through holes near one end of the plate (+X end) ---
        x_hole = (length / 2.0) - end_margin_x
        pts = [(x_hole, hole_offset_y), (x_hole, -hole_offset_y)]
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z thickness: expected {thickness}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Expect two cylindrical faces from the two through-holes
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical faces (holes): expected 2, got {cyl_faces}"
    
        # Hole presence check using point containment:
        # - hole center at mid-thickness should NOT be inside solid (void)
        # - a point slightly outside the hole radius should be inside solid (material)
        z_mid = thickness / 2.0
        r_hole = hole_d / 2.0
        radial_eps = 0.6  # mm outside hole radius
        for (xh, yh) in pts:
            p_void = (xh, yh, z_mid)
            assert solid.isInside(p_void, tolerance=1e-6) is False, (
                f"Hole void at ({xh},{yh},{z_mid}): expected isInside=False, got True"
            )
    
            p_mat = (xh, yh + r_hole + radial_eps, z_mid)
            assert solid.isInside(p_mat, tolerance=1e-6) is True, (
                f"Material near hole at ({p_mat[0]},{p_mat[1]},{p_mat[2]}): expected isInside=True, got False"
            )
    
        # Volume check (plate minus 2 cylindrical holes)
        plate_vol = length * width * thickness
        hole_vol = 2.0 * (math.pi * (r_hole ** 2)) * thickness
        expected_vol = plate_vol - hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Center of mass checks: symmetry in Y, and Z should be mid-thickness
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - z_mid) < 1e-6, f"Center of mass Z: expected {z_mid}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00033624/gpt_generated.stl')
