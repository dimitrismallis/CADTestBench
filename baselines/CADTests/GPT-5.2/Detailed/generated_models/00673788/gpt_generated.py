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
        # --- Parameters (units as given) ---
        L = 1.5
        W = 1.5
        H = 0.09375
    
        tri_bottom_leg = 1.125   # along bottom edge from bottom-right corner toward left
        tri_right_leg = 1.3125   # along right edge from bottom-right corner upward
    
        # --- Step 1: Base square plate 1.5 x 1.5, extruded to 0.09375 ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Cut right triangle from bottom-right corner, through all ---
        # Coordinate system: plate centered at origin.
        # Bottom-right corner in XY is at (L/2, -W/2).
        br = (L / 2.0, -W / 2.0)
    
        # Triangle vertices (in XY plane coordinates):
        # A: bottom-right corner (right angle)
        # B: along bottom edge to the left by tri_bottom_leg
        # C: along right edge upward by tri_right_leg
        A = br
        B = (br[0] - tri_bottom_leg, br[1])
        C = (br[0], br[1] + tri_right_leg)
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents should remain the original plate size/thickness
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Face count should be deterministic here:
        # Base rectangular prism has 6 faces; cutting a through triangular prism removes portions of top/bottom/right/bottom faces
        # and adds 1 new slanted planar face => total should be 7 planar faces.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 7, f"Planar face count: expected 7, got {plane_faces}"
    
        # Volume check: base volume minus triangular prism volume
        base_vol = L * W * H
        tri_area = 0.5 * tri_bottom_leg * tri_right_leg
        expected_vol = base_vol - tri_area * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-5, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Point containment checks near the cut:
        # A point well inside the removed triangle region should be outside the solid.
        # Choose a point inside triangle in XY and mid-thickness in Z.
        test_inside_cut = (br[0] - 0.2, br[1] + 0.2, H / 2.0)
        assert not solid.isInside(test_inside_cut, tolerance=1e-9), (
            f"Containment: point {test_inside_cut} should be OUTSIDE (in cutout) but is inside"
        )
    
        # A point near the top-left corner should remain inside.
        test_inside_solid = (-L/2 + 0.05, W/2 - 0.05, H / 2.0)
        assert solid.isInside(test_inside_solid, tolerance=1e-9), (
            f"Containment: point {test_inside_solid} should be INSIDE but is outside"
        )
    
        # Confirm the bottom-right corner itself is removed (on boundary/void side); use a tiny offset inward.
        # Offset slightly into the triangle area (left and up) from the corner at mid Z.
        near_br_in_cut = (br[0] - 1e-3, br[1] + 1e-3, H / 2.0)
        assert not solid.isInside(near_br_in_cut, tolerance=1e-9), (
            f"Containment: point {near_br_in_cut} near bottom-right should be OUTSIDE due to cut, but is inside"
        )
    
        # Confirm a point just outside triangle but near right edge above the triangle height remains inside.
        # Above C by a small amount along +Y, still near right edge.
        near_right_above_cut = (br[0] - 1e-3, br[1] + tri_right_leg + 1e-3, H / 2.0)
        assert solid.isInside(near_right_above_cut, tolerance=1e-9), (
            f"Containment: point {near_right_above_cut} should be INSIDE (above cut on right edge), but is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00673788/gpt_generated.stl')
