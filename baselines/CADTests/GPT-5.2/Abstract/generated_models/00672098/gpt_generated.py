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
        outer_w = 60.0   # overall X
        outer_h = 40.0   # overall Y
        wall = 8.0       # U wall thickness
        depth = 6.0      # extrusion thickness in Z (small amount)
    
        inner_w = outer_w - 2 * wall
        inner_h = outer_h - 2 * wall
        top_strip_h = wall  # remove this much at +Y to open the U
    
        # --- Step 1: Build a 2D U-shaped face using Sketch booleans ---
        u_sketch = (
            cq.Sketch()
            .rect(outer_w, outer_h)                 # outer boundary
            .rect(inner_w, inner_h, mode="s")       # subtract inner cavity
            .push([(0.0, outer_h / 2.0 - top_strip_h / 2.0)])
            .rect(inner_w, top_strip_h, mode="s")   # subtract top opening strip
        )
    
        # --- Step 2: Extrude to a small thickness ---
        result = cq.Workplane("XY").placeSketch(u_sketch).extrude(depth)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z: expected {depth}, got {bb.zlen}"
    
        # Volume: outer prism - inner cut prism - top strip cut prism
        outer_vol = outer_w * outer_h * depth
        inner_cut_vol = inner_w * inner_h * depth
        top_strip_vol = inner_w * top_strip_h * depth
        expected_vol = outer_vol - inner_cut_vol - top_strip_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # All faces should be planar for a straight extrusion
        plane_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        assert plane_faces == all_faces, (
            f"Face types: expected all planar, got planes={plane_faces} total={all_faces}"
        )
    
        # Exactly two Z-parallel faces (top and bottom caps)
        z_parallel_faces = result.faces("|Z").size()
        assert z_parallel_faces == 2, f"Z-parallel faces (caps): expected 2, got {z_parallel_faces}"
    
        # Side faces should be perpendicular to Z (i.e., vertical faces)
        side_faces = all_faces - z_parallel_faces
        z_perp_faces = result.faces("#Z").size()
        assert z_perp_faces == side_faces, (
            f"Vertical side faces: expected {side_faces} (#Z), got {z_perp_faces}"
        )
    
        # Symmetry about X=0 plane (opening centered)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
    
        # Containment checks: cavity point should be outside, leg point should be inside
        cavity_point = (0.0, 0.0, depth / 2.0)
        assert not solid.isInside(cavity_point, tolerance=1e-6), (
            f"Cavity containment: expected point {cavity_point} to be outside solid, but it is inside"
        )
    
        leg_point = (-outer_w / 2.0 + wall / 2.0, 0.0, depth / 2.0)
        assert solid.isInside(leg_point, tolerance=1e-6), (
            f"Leg containment: expected point {leg_point} to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672098/gpt_generated.stl')
