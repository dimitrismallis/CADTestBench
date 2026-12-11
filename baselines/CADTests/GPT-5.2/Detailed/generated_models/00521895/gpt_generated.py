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
        L = 1.0
        W = 0.75
        H = 0.75
    
        cyl_od = 0.5
        wall = 0.05  # chosen since inner diameter not specified
        cyl_id = cyl_od - 2 * wall
        assert cyl_id > 0, "Chosen wall thickness makes inner diameter non-positive"
    
        ro = cyl_od / 2
        ri = cyl_id / 2
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut outer cylinder through all (circular through-hole) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(ro).cutThruAll()
    
        # --- Step 3: Add inner cylinder back (net removed volume is an annulus) ---
        inner_cyl = (
            cq.Workplane("XY")
            .circle(ri)
            .extrude(H, combine=False)
            .translate((0, 0, -H / 2))  # align with base centered about Z=0
        )
        result = result.union(inner_cyl)
    
        # --- Final object verification ---
        TOL = 0.01
        shape = result.val()
        bb = shape.BoundingBox()
    
        # Bounding box should remain the base prism extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # After removing an annulus, the central core becomes a separate solid from the outer block
        nsol = result.solids().size()
        assert nsol == 2, f"Solids: expected 2 (outer block + central core), got {nsol}"
    
        # Volume of the combined shape = box - (annulus area)*H
        box_vol = L * W * H
        annulus_area = math.pi * (ro**2 - ri**2)
        expected_vol = box_vol - annulus_area * H
        actual_vol = shape.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Cylindrical faces: expect 2 cylindrical faces (outer wall at ro in block, and outer wall of core at ri)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Symmetry: center of mass should remain near origin
        com = cq.Shape.centerOfMass(shape)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected ~(0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        # Containment checks:
        # - center is solid (core exists)
        assert shape.isInside((0, 0, 0), tolerance=1e-6), (
            "Containment: expected center point to be solid (core present)"
        )
        # - point in removed annulus should be void
        ring_mid_r = (ri + ro) / 2
        assert not shape.isInside((ring_mid_r, 0, 0), tolerance=1e-6), (
            "Containment: expected point in annular removed region to be void"
        )
        # - point outside the prism should be outside
        assert not shape.isInside((L, 0, 0), tolerance=1e-6), (
            "Containment: expected far outside point to be outside shape"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521895/gpt_generated.stl')
