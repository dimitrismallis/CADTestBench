import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base = 60.0      # triangle leg along +X
        height = 40.0    # triangle leg along +Y
        thickness = 10.0 # extrusion along +Z
    
        # --- Step 1: Create the right-triangle 2D profile on XY ---
        tri = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Step 2: Extrude the profile to create a 3D solid ---
        result = tri.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: triangle spans x=[0,base], y=[0,height], z=[0,thickness]
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.xmax - base) < TOL, (
            f"X extents: expected [0,{base}], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - height) < TOL, (
            f"Y extents: expected [0,{height}], got [{bb.ymin},{bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - thickness) < TOL, (
            f"Z extents: expected [0,{thickness}], got [{bb.zmin},{bb.zmax}]"
        )
    
        assert abs(bb.xlen - base) < TOL, f"Overall X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: (1/2 * base * height) * thickness
        expected_vol = 0.5 * base * height * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology: a triangular prism has 5 faces (2 triangular + 3 rectangular), all planar
        planar_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        assert all_faces == 5, f"Face count: expected 5, got {all_faces}"
        assert planar_faces == 5, f"Planar face count: expected 5, got {planar_faces}"
    
        # Center of mass for right triangular prism with right angle at origin:
        # centroid in XY at (base/3, height/3) and in Z at thickness/2
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - base / 3.0) < 0.05, f"COM.x: expected {base/3.0}, got {com.x}"
        assert abs(com.y - height / 3.0) < 0.05, f"COM.y: expected {height/3.0}, got {com.y}"
        assert abs(com.z - thickness / 2.0) < 0.05, f"COM.z: expected {thickness/2.0}, got {com.z}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00006136/gpt_generated.stl')
