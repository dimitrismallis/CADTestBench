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
        base = 1.04094
        height = 0.465517
        extrude_h = 0.75
    
        # --- Step 1: Create right-triangle profile on XY plane ---
        # Vertices: (0,0) -> (base,0) -> (0,height)
        tri = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Step 2: Extrude to form a 3D triangular prism ---
        result = tri.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should match legs and extrude height
        assert abs(bb.xlen - base) < TOL, f"Overall X (base): expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y (height): expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Overall Z (extrude): expected {extrude_h}, got {bb.zlen}"
    
        # Placement: triangle at x>=0,y>=0 and extruded from z=0..extrude_h
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.ymin - 0.0) < TOL, (
            f"Min corner: expected (xmin,ymin)=(0,0), got ({bb.xmin},{bb.ymin})"
        )
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.xmax - base) < TOL and abs(bb.ymax - height) < TOL, (
            f"Max corner: expected (xmax,ymax)=({base},{height}), got ({bb.xmax},{bb.ymax})"
        )
        assert abs(bb.zmax - extrude_h) < TOL, f"Z max: expected {extrude_h}, got {bb.zmax}"
    
        # Solid count: exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology: triangular prism has 5 faces (2 triangular + 3 rectangular)
        assert result.faces().size() == 5, f"Faces: expected 5, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume: area(triangle) * extrusion
        tri_area = 0.5 * base * height
        expected_vol = tri_area * extrude_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-3 * expected_vol + 1e-9, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass for a right triangle prism:
        # (base/3, height/3, extrude_h/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - base/3) < 5e-4, f"COM.x: expected {base/3}, got {com.x}"
        assert abs(com.y - height/3) < 5e-4, f"COM.y: expected {height/3}, got {com.y}"
        assert abs(com.z - extrude_h/2) < 5e-4, f"COM.z: expected {extrude_h/2}, got {com.z}"
    
        # Containment checks: points inside and outside
        assert solid.isInside((base*0.1, height*0.1, extrude_h*0.5), tolerance=1e-7), (
            "Containment: expected interior point to be inside"
        )
        assert not solid.isInside((base*0.9, height*0.9, extrude_h*0.5), tolerance=1e-7), (
            "Containment: expected point above hypotenuse to be outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00006136/gpt_generated.stl')
