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
        L = 200.0   # overall length (X) - "very long"
        W = 40.0    # overall width (Y)
        T = 6.0     # small extrusion thickness (Z)
    
        # Cutout: about 1/4 of original length
        cut_L = L / 4.0          # 50.0
        cut_W = W * 0.45         # modest width so it's clearly a notch
        # Place towards bottom-right of the part ( +X , -Y )
        margin_x = 10.0
        margin_y = 6.0
        cut_cx = (L / 2.0) - margin_x - (cut_L / 2.0)
        cut_cy = (-W / 2.0) + margin_y + (cut_W / 2.0)
    
        # --- Step 1: Very long rectangle sketch, slightly extruded ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Step 2: Small rectangular cutout towards bottom-right, ~1/4 length ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_cx, cut_cy)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions should remain the same in X,Y,Z
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check (base minus cutout)
        base_vol = L * W * T
        cut_vol = cut_L * cut_W * T
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # No cylindrical faces expected (only planar faces)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # There should be more than the 6 faces of a plain box due to the cutout creating interior faces
        face_count = result.faces().size()
        assert face_count > 6, f"Face count: expected > 6 due to cutout, got {face_count}"
    
        # Check that material is removed in the intended quadrant (+X, -Y) by testing a point inside the cutout prism
        # Pick a point safely inside the cutout footprint, mid-thickness.
        probe_x = cut_cx
        probe_y = cut_cy
        probe_z = T / 2.0
        inside_after = solid.isInside((probe_x, probe_y, probe_z), tolerance=1e-6)
        assert inside_after is False, (
            f"Cutout presence: expected point ({probe_x:.2f},{probe_y:.2f},{probe_z:.2f}) to be outside solid due to cut, "
            f"but isInside returned {inside_after}"
        )
    
        # And confirm that a nearby point outside the cutout area is still solid (same +X region but shifted in +Y)
        safe_y = min(W/2 - 1.0, cut_cy + cut_W/2 + 2.0)
        safe_pt = (cut_cx, safe_y, probe_z)
        inside_safe = solid.isInside(safe_pt, tolerance=1e-6)
        assert inside_safe is True, (
            f"Neighbor material: expected point {safe_pt} to be inside solid, but isInside returned {inside_safe}"
        )
    
        # Confirm cutout length is about 1/4 overall length (exact in this param set)
        assert abs(cut_L - L/4.0) < TOL, f"Cutout length ratio: expected cut_L=L/4={L/4.0}, got {cut_L}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997068/gpt_generated.stl')
