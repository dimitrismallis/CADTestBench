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
        # --- Parameters (mm) ---
        W = 90.0                 # rectangle width
        H = (2.0 / 3.0) * W      # rectangle height ~ 2/3 width
        S = (1.0 / 3.0) * W      # square cutout side ~ 1/3 of rectangle width
        T = 12.0                 # extrusion thickness
    
        # --- Step 1: Compute cutout placement in the 2D sketch ---
        cutout_cy = H / 2.0 - S / 2.0
    
        # --- Step 2: Create 2D profile (outer rectangle with inner square hole wire) ---
        profile = (
            cq.Workplane("XY")
            .rect(W, H)                 # outer wire
            .moveTo(0, cutout_cy)       # square center
            .rect(S, S)                 # inner wire (hole)
        )
    
        # --- Step 3: Extrude to 3D ---
        result = profile.extrude(T)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - W) < TOL, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z length: expected {T}, got {bb.zlen}"
    
        # Bounding-box center: should be centered in X/Y, and from z=0..T so center z=T/2
        bb_cx = (bb.xmin + bb.xmax) / 2.0
        bb_cy = (bb.ymin + bb.ymax) / 2.0
        bb_cz = (bb.zmin + bb.zmax) / 2.0
        assert abs(bb_cx - 0.0) < TOL, f"BB center X: expected 0, got {bb_cx}"
        assert abs(bb_cy - 0.0) < TOL, f"BB center Y: expected 0, got {bb_cy}"
        assert abs(bb_cz - T/2.0) < TOL, f"BB center Z: expected {T/2.0}, got {bb_cz}"
    
        # Volume = (rect area - square area) * thickness
        expected_vol = (W * H - S * S) * T
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face type/count sanity:
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Vertical planar faces: 4 outer + 4 inner (cutout)
        vertical_planar_faces = result.faces("#Z").faces("%Plane").size()
        assert vertical_planar_faces == 8, (
            f"Vertical planar face count: expected 8 (4 outer + 4 inner), got {vertical_planar_faces}"
        )
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Center of mass expectations:
        # - symmetry in X => COM x ~ 0
        # - cutout near top removes material at +Y => COM y should be negative
        # - extrusion from z=0..T => COM z ~ T/2
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert com.y < -TOL, f"Center of mass Y: expected negative (cutout near +Y), got {com.y}"
        assert abs(com.z - T/2.0) < TOL, f"Center of mass Z: expected {T/2.0}, got {com.z}"
    
        # Cutout presence/placement via containment tests at mid-thickness
        zmid = T / 2.0
        pt_in_cutout = (0.0, cutout_cy, zmid)
        assert not solid.isInside(pt_in_cutout, tolerance=1e-6), (
            f"Cutout containment: expected point {pt_in_cutout} to be outside (void), but it is inside"
        )
    
        # Point in material below the cutout should be inside
        pt_in_material = (0.0, -H / 4.0, zmid)
        assert solid.isInside(pt_in_material, tolerance=1e-6), (
            f"Material containment: expected point {pt_in_material} to be inside, but it is outside"
        )
    
        # Near rectangle top center should be void because cutout top edge coincides with rectangle top edge
        pt_near_top_void = (0.0, H / 2.0 - 0.1, zmid)
        assert not solid.isInside(pt_near_top_void, tolerance=1e-6), (
            f"Cutout top alignment: expected point {pt_near_top_void} to be in cutout void, but it is inside material"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681999/gpt_generated.stl')
