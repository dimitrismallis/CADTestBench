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
        W = 20.0                 # rectangle width (Y)
        L = 5.0 * W              # rectangle length (X) -> exactly 5x
        H = 10.0                 # base thickness (Z)
    
        cyl_r = W / 3.0          # cylinder radius ~ 1/3 of width
        cyl_h = 12.0             # cylinder height above top face
        edge_margin = 0.5        # "very close to the edge" margin on +X side
    
        # Cylinder center X so that cylinder outer surface is edge_margin from +X edge
        cyl_cx = (L / 2.0) - cyl_r - edge_margin
        cyl_cy = 0.0
    
        # --- Step 1: Base extruded rectangle (rectangular prism) ---
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Cylinder on one side of the rectangle near the edge (union) ---
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cyl_cx, cyl_cy)
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: X/Y should remain base extents, Z should include cylinder height
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z length: expected {H + cyl_h}, got {bb.zlen}"
    
        # Placement sanity: cylinder should be close to +X edge (max X near L/2)
        expected_xmax = L / 2.0
        assert abs(bb.xmax - expected_xmax) < TOL, f"Max X: expected {expected_xmax}, got {bb.xmax}"
        # The cylinder outer surface should be edge_margin from +X edge (i.e., not exceeding it)
        expected_cyl_outer_x = cyl_cx + cyl_r
        assert abs(expected_xmax - expected_cyl_outer_x - edge_margin) < TOL, (
            f"Cylinder edge clearance: expected margin {edge_margin}, "
            f"got {expected_xmax - expected_cyl_outer_x}"
        )
    
        # Volume check (base + cylinder, no overlap except at interface plane -> volumes add)
        base_vol = L * W * H
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        expected_vol = base_vol + cyl_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Topology/type checks:
        # - exactly one cylindrical face (the curved surface of the added cylinder)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # - planar faces should be: base has 6, cylinder adds 1 top planar face
        #   (the cylinder's bottom face is fused to base top, so it should not remain as an external face)
        planar_faces = result.faces("%PLANE").size()
        assert planar_faces == 7, f"Planar faces: expected 7 (6 base + 1 cyl top), got {planar_faces}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009998/gpt_generated.stl')
