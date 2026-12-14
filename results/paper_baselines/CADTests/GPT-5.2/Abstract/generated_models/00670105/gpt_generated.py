import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        w = 60.0          # overall width (X)
        h_rect = 30.0     # height of rectangular lower part (Y)
        h_roof = 20.0     # additional height of roof apex above rectangle (Y)
        depth = 25.0      # prism extrusion height (Z)
    
        # --- Step 1: Create 2D pentagon profile ("house" shape) on XY plane ---
        # Coordinates (x, y):
        # bottom-left  (-w/2, 0)
        # bottom-right ( w/2, 0)
        # top-right    ( w/2, h_rect)
        # apex         ( 0,   h_rect + h_roof)
        # top-left     (-w/2, h_rect)
        profile = (
            cq.Workplane("XY")
            .moveTo(-w/2, 0)
            .lineTo(w/2, 0)
            .lineTo(w/2, h_rect)
            .lineTo(0, h_rect + h_roof)
            .lineTo(-w/2, h_rect)
            .close()
        )
    
        # --- Step 2: Extrude to create a pentagonal prism ---
        result = profile.extrude(depth)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: centered in X, starts at Y=0 (profile), extrudes from Z=0..depth
        assert abs(bb.xlen - w) < TOL, f"X size: expected {w}, got {bb.xlen}"
        assert abs(bb.ylen - (h_rect + h_roof)) < TOL, f"Y size: expected {h_rect + h_roof}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Z size: expected {depth}, got {bb.zlen}"
    
        assert abs(bb.xmin + w/2) < TOL and abs(bb.xmax - w/2) < TOL, (
            f"X extents: expected [{-w/2},{w/2}], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - (h_rect + h_roof)) < TOL, (
            f"Y extents: expected [0,{h_rect + h_roof}], got [{bb.ymin},{bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - depth) < TOL, (
            f"Z extents: expected [0,{depth}], got [{bb.zmin},{bb.zmax}]"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces: prism from a pentagon should have 7 faces (2 planar caps + 5 side faces)
        assert result.faces().size() == 7, f"Total faces: expected 7, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 7, f"Planar faces: expected 7, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Edges: pentagonal prism should have 15 edges (5 top + 5 bottom + 5 vertical)
        assert result.edges().size() == 15, f"Total edges: expected 15, got {result.edges().size()}"
        assert result.edges("|Z").size() == 5, f"Vertical edges: expected 5, got {result.edges('|Z').size()}"
    
        # Volume: base area * depth. Base area = rectangle + triangle roof
        base_area = w * h_rect + 0.5 * w * h_roof
        expected_vol = base_area * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Cross-section area check: top face area should equal base area
        top_face = result.faces(">Z").val()
        top_area = top_face.Area()
        assert abs(top_area - base_area) / base_area < 1e-6, (
            f"Top face area: expected {base_area:.6f}, got {top_area:.6f}"
        )
    
        # Center of mass checks: symmetric about X=0, and mid-height in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM.x: expected 0, got {com.x}"
        assert abs(com.z - depth/2) < TOL, f"COM.z: expected {depth/2}, got {com.z}"
        # y should be > h_rect/2 due to roof mass
        assert com.y > (h_rect / 2), f"COM.y: expected > {h_rect/2}, got {com.y}"
    
        # Containment sanity: points just inside and just outside the prism
        assert solid.isInside((0, 1, depth/2), tolerance=1e-6), "Containment: expected inside at (0,1,depth/2)"
        assert not solid.isInside((0, h_rect + h_roof + 1, depth/2), tolerance=1e-6), (
            "Containment: expected outside above apex"
        )
        assert not solid.isInside((w/2 + 1, 1, depth/2), tolerance=1e-6), (
            "Containment: expected outside beyond +X"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670105/gpt_generated.stl')
