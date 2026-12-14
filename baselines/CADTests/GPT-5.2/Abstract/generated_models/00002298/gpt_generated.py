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
        # Base plate (a rectangle, slightly extruded)
        L = 80.0   # overall length in X
        H = 40.0   # overall height in Y
        T = 6.0    # slight extrusion thickness in Z
    
        # Rectangular cut-out (on top face, cut through)
        cut_L = 30.0
        cut_H = 12.0
        # Positioned at midpoint of length (x=0), and slightly above midpoint of height (y > 0)
        cut_y_offset = 6.0  # slightly above the midpoint (midpoint is y=0)
    
        # --- Step 1: Base rectangle extruded slightly ---
        result = cq.Workplane("XY").rect(L, H).extrude(T)
    
        # --- Step 2: Rectangular cut-out, centered in X and offset +Y, cut through thickness ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0.0, cut_y_offset)
            .rect(cut_L, cut_H)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain the same (cut is internal)
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base prism minus cut prism
        base_vol = L * H * T
        cut_vol = cut_L * cut_H * T
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face type sanity: all faces planar for a rectangular pocket cut from a rectangular prism
        plane_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        assert plane_faces == all_faces, f"Planar faces: expected all faces planar ({all_faces}), got {plane_faces}"
    
        # We expect more than 6 faces due to the pocket cut (base prism has 6)
        assert all_faces > 6, f"Face count: expected > 6 due to cut-out, got {all_faces}"
    
        # Verify cut-out exists at intended XY location by casting a line from outside the solid downward.
        # In a non-cut region, the line hits top and bottom faces => 2 intersections.
        # In the cut-through region, it should hit only the bottom face (or fewer than 2),
        # because the material is removed all the way through.
        z_start = bb.zmax + 10.0  # start well above the part
    
        probe_in_cut = (0.0, cut_y_offset, z_start)
        hits_in_cut = solid.facesIntersectedByLine(
            point=probe_in_cut, axis=(0, 0, 1), direction="Opposite"
        )
        assert len(hits_in_cut) < 2, (
            f"Cut-through check at cut region: expected < 2 intersections, got {len(hits_in_cut)}"
        )
    
        # Point away from cut region: should be a full slab, thus 2 intersections
        safe_y = -H / 2 + 2.0
        probe_outside_cut = (0.0, safe_y, z_start)
        hits_outside = solid.facesIntersectedByLine(
            point=probe_outside_cut, axis=(0, 0, 1), direction="Opposite"
        )
        assert len(hits_outside) == 2, (
            f"Non-cut region intersection count: expected 2, got {len(hits_outside)}"
        )
    
        # Center of mass should remain on X=0 due to symmetry in X; Y should shift negative (cut removed at +Y)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected ~0 due to symmetry, got {com.x}"
        assert com.y < 0, f"COM Y: expected negative (cut removed at +Y), got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00002298/gpt_generated.stl')
