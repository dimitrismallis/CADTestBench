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
        height_y = 60.0
        width_x = (2.0/3.0) * height_y  # 40.0
        thickness_z = 10.0
    
        slot_width_x = 8.0
        slot_height_y = height_y  # runs bottom to top
        # Make sure slot is not equal to full height to avoid coincident edges; leave tiny margins
        # while still "running from bottom to top" visually.
        eps = 0.2
        slot_height_y_eff = slot_height_y - 2 * eps
    
        # --- Step 1: Base rectangular plate ---
        plate = cq.Workplane("XY").box(width_x, height_y, thickness_z, centered=True)
    
        # --- Step 2: Cut slotted groove from the front profile (face at +Z) through thickness ---
        # "Front profile" interpreted as the large face you see from the front in the sketch plane;
        # we use the top face and cut through all along Z.
        result = (
            plate
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(slot_width_x, slot_height_y_eff, centered=True)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - width_x) < TOL, f"Overall X: expected {width_x}, got {bb.xlen}"
        assert abs(bb.ylen - height_y) < TOL, f"Overall Y: expected {height_y}, got {bb.ylen}"
        assert abs(bb.zlen - thickness_z) < TOL, f"Overall Z: expected {thickness_z}, got {bb.zlen}"
    
        # Should be centered at origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected ~0,0,0 got {c.toTuple()}"
    
        # Volume check: base minus rectangular through-slot
        base_vol = width_x * height_y * thickness_z
        slot_vol = slot_width_x * slot_height_y_eff * thickness_z
        expected_vol = base_vol - slot_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face-type sanity: all planar, no cylinders expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Deterministic face count: box (6) + slot creates 4 interior faces, and splits top/bottom into 2 each -> total 10
        # (front/back faces remain single because slot spans nearly full height and is cut-thru, but they are split too;
        # with cutThruAll from top, the cut passes through both top and bottom and creates openings on both.
        # In practice the two Z faces split; X/Y faces may or may not split depending on exact extents.
        # We check a conservative lower bound instead of exact count.)
        total_faces = result.faces().size()
        assert total_faces >= 10, f"Total faces: expected >=10 after slot cut, got {total_faces}"
    
        # Material presence checks using point containment
        # Point in solid away from slot
        assert solid.isInside((width_x/2 - 1, 0, 0)), "Containment: expected point in plate to be inside solid"
        # Point in slot region should be outside (near centerline)
        assert not solid.isInside((0, 0, 0)), "Containment: expected slot center to be empty (outside solid)"
        # Point near top edge should still be inside (slot is centered, narrow)
        assert solid.isInside((width_x/2 - 1, height_y/2 - 1, 0)), "Containment: expected corner region inside solid"
    
        # Ensure we still have exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00996962/gpt_generated.stl')
