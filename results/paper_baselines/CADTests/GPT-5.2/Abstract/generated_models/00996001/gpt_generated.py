import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_w = 60.0                 # overall width of the "U" (X direction)
        outer_h = 40.0                 # overall height of the "U" (Y direction)
        top_thk = 5.0                  # thickness of the horizontal section (top bar)
        leg_w = 2.0 * top_thk          # each upright column width is twice top thickness
        extrude_len = 30.0             # extrusion distance (Z direction)
    
        hole_d = 6.0                   # small hole diameter
    
        # Derived inner opening dimensions (the void inside the U)
        inner_w = outer_w - 2.0 * leg_w
        inner_h = outer_h - top_thk
        if inner_w <= 0 or inner_h <= 0:
            raise ValueError("Invalid parameters: inner opening must be positive")
    
        TOL = 0.01
    
        # --- Step 1: Sketch a "U"-shaped profile: outer rectangle minus inner rectangle ---
        # Inner cut rectangle positioned so its TOP aligns with underside of the top bar.
        inner_center_y = (-outer_h / 2.0) + (inner_h / 2.0)
    
        u_sketch = (
            cq.Sketch()
            .rect(outer_w, outer_h)               # additive outer boundary (centered at origin)
            .push([(0.0, inner_center_y)])
            .rect(inner_w, inner_h, mode="s")     # subtract inner opening
        )
    
        u_profile = cq.Workplane("XY").placeSketch(u_sketch).extrude(extrude_len)
    
        # --- Step 2: Cut a small circular hole at center of the horizontal surface (top bar) ---
        top_bar_mid_y = outer_h / 2.0 - top_thk / 2.0
    
        # .hole(d) cuts until the next face: here the underside of the top bar => depth ~= top_thk
        result = (
            u_profile
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0.0, top_bar_mid_y)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_len) < TOL, f"Overall Z: expected {extrude_len}, got {bb.zlen}"
    
        # Volume check: (outer - inner) * extrusion - hole cylinder of depth ~= top_thk
        area_outer = outer_w * outer_h
        area_inner = inner_w * inner_h
        area_u = area_outer - area_inner
    
        hole_depth_expected = top_thk
        vol_expected = area_u * extrude_len - (math.pi * (hole_d / 2.0) ** 2 * hole_depth_expected)
        vol_actual = solid.Volume()
        assert abs(vol_actual - vol_expected) / vol_expected < 0.01, (
            f"Volume: expected ~{vol_expected:.3f}, got {vol_actual:.3f}"
        )
    
        # Center of mass expectations:
        # - symmetric about X=0
        # - Z at mid extrusion
        # - Y equals centroid of the 2D U profile (outer rect - inner rect), hole does not affect Y centroid (hole centered in X, at y=top_bar_mid_y)
        y_outer = 0.0
        y_inner = inner_center_y
        y_centroid_expected = (area_outer * y_outer - area_inner * y_inner) / area_u
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.z - extrude_len / 2.0) < 1e-6, f"Center of mass Z: expected {extrude_len/2.0}, got {com.z}"
        assert abs(com.y - y_centroid_expected) < 0.05, (
            f"Center of mass Y: expected ~{y_centroid_expected:.6f}, got {com.y}"
        )
    
        # Hole presence: exactly one cylindrical face (the hole wall)
        cyl_wp = result.faces("%Cylinder")
        cyl_faces = cyl_wp.size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (hole wall), got {cyl_faces}"
    
        cyl_face = cyl_wp.val()
        cyl_bb = cyl_face.BoundingBox()
        assert abs(cyl_bb.zlen - hole_depth_expected) < 0.05, (
            f"Hole depth (cyl face zlen): expected ~{hole_depth_expected}, got {cyl_bb.zlen}"
        )
    
        # Planar faces count: 7 side faces + 2 end faces = 9 planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 9, f"Planar faces: expected 9, got {plane_faces}"
    
        # Void containment sanity: point well inside inner opening at mid Z should be outside solid
        test_pt_void = (0.0, inner_center_y, extrude_len / 2.0)
        assert not solid.isInside(test_pt_void, tolerance=1e-6), (
            f"Void check: expected point {test_pt_void} to be outside solid, but it was inside"
        )
    
        # Solid containment sanity: point in top bar away from hole should be inside
        test_pt_solid = (outer_w * 0.35, top_bar_mid_y, extrude_len / 2.0)
        assert solid.isInside(test_pt_solid, tolerance=1e-6), (
            f"Solid check: expected point {test_pt_solid} to be inside solid, but it was outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00996001/gpt_generated.stl')
