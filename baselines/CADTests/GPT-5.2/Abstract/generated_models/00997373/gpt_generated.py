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
        length_x = 80.0          # longer side
        width_y  = 40.0          # smaller side (holes aligned along this direction)
        thickness = 6.0          # "small amount" extrusion
    
        hole_d = 4.0
        hole_r = hole_d / 2.0
    
        # Holes aligned along Y (the smaller side), shifted toward +X side
        x_offset = +25.0         # toward one side of the object (right side)
        y_spacing = 12.0
        hole_ys = [-y_spacing, 0.0, +y_spacing]
        hole_pts = [(x_offset, y) for y in hole_ys]
    
        # --- Step 1: Base rectangle sketch and extrusion ---
        result = cq.Workplane("XY").rect(length_x, width_y).extrude(thickness)
    
        # --- Step 2: Locate hole centers on the top face, aligned with smaller side (Y) ---
        # --- Step 3: Cut three through-holes ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length_x) < TOL, f"Overall X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y width: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z thickness: expected {thickness}, got {bb.zlen}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base box minus 3 cylindrical through-holes
        expected_vol = (length_x * width_y * thickness) - (3.0 * math.pi * (hole_r ** 2) * thickness)
        actual_vol = solid.Volume()
        # Keep a modest tolerance due to kernel tolerances
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Hole evidence: 3 cylindrical faces for the three through holes
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (three holes), got {cyl_faces}"
    
        # There should be exactly 2 planar faces parallel to XY (top and bottom)
        # (Side faces are perpendicular to Z, so not parallel to Z.)
        xy_planar_faces = result.faces("|Z").size()
        assert xy_planar_faces == 2, f"Faces parallel to XY (|Z): expected 2 (top & bottom), got {xy_planar_faces}"
    
        # Check holes are toward +X side by inspecting their cylindrical face centers
        cyl_centers = [f.CenterOfBoundBox() for f in result.faces("%Cylinder").vals()]
        assert len(cyl_centers) == 3, f"Cylinder center count: expected 3, got {len(cyl_centers)}"
    
        # All hole cylinder centers should be close to the given x_offset and within part bounds
        for i, c in enumerate(cyl_centers):
            assert abs(c.x - x_offset) < 0.2, f"Hole {i} X center: expected ~{x_offset}, got {c.x}"
            assert (bb.xmin + hole_r - 1e-6) <= c.x <= (bb.xmax - hole_r + 1e-6), (
                f"Hole {i} X center within bounds: expected within [{bb.xmin + hole_r}, {bb.xmax - hole_r}], got {c.x}"
            )
    
        # Ensure holes are aligned along the smaller side (Y) with expected spacing (order-independent)
        ys = sorted([round(c.y, 3) for c in cyl_centers])
        expected_ys = sorted([round(y, 3) for y in hole_ys])
        assert ys == expected_ys, f"Hole Y centers: expected {expected_ys}, got {ys}"
    
        # The part should remain centered in XY overall (base sketch centered), despite holes
        # (Holes shift center-of-mass slightly toward +X, so use CenterOfBoundBox for symmetry of outer box)
        outer_center = solid.CenterOfBoundBox()
        assert abs(outer_center.x - 0.0) < TOL, f"Outer BB center X: expected 0, got {outer_center.x}"
        assert abs(outer_center.y - 0.0) < TOL, f"Outer BB center Y: expected 0, got {outer_center.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997373/gpt_generated.stl')
