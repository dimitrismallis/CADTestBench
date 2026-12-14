import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given by prompt) ---
        short_edge = 0.051687   # rectangle shorter dimension AND trapezium base length
        long_edge = 0.120604    # rectangle longer dimension
        height = 0.75           # extrusion height
    
        # Trapezium geometry (only base length specified by prompt; choose reasonable values)
        trap_height = 0.03
        trap_top = 0.03  # < short_edge for an isosceles trapezium
    
        assert trap_top < short_edge, "Trapezium top width must be smaller than base to be a trapezium."
    
        # --- Step 1: Define the combined 2D outline (single closed wire) ---
        # Rectangle spans:
        #   x in [-short_edge/2, +short_edge/2]
        #   y in [-long_edge/2, +long_edge/2]
        #
        # Attach trapezium to rectangle's +Y short edge (the edge at y = +long_edge/2)
        y0 = -long_edge / 2.0
        y1 = +long_edge / 2.0
        y2 = y1 + trap_height
    
        xL = -short_edge / 2.0
        xR = +short_edge / 2.0
        xTL = -trap_top / 2.0
        xTR = +trap_top / 2.0
    
        # Walk around the outer perimeter (6 edges):
        # bottom-left -> bottom-right -> top-right of rectangle ->
        # top-right of trapezium -> top-left of trapezium -> top-left of rectangle -> back
        profile = (
            cq.Workplane("XY")
            .moveTo(xL, y0)
            .lineTo(xR, y0)
            .lineTo(xR, y1)
            .lineTo(xTR, y2)
            .lineTo(xTL, y2)
            .lineTo(xL, y1)
            .close()
        )
    
        # --- Step 2: Extrude to create the 3D solid ---
        result = profile.extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-8
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions
        exp_x = short_edge
        exp_y = long_edge + trap_height
        exp_z = height
    
        assert abs(bb.xlen - exp_x) < TOL, f"BB X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BB Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BB Z length: expected {exp_z}, got {bb.zlen}"
    
        # Extrude should start at Z=0 and end at Z=height
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"BB zmax: expected {height}, got {bb.zmax}"
    
        # Expected volume = (area of rectangle + area of trapezium) * height
        rect_area = short_edge * long_edge
        trap_area = trap_height * (short_edge + trap_top) / 2.0
        exp_vol = (rect_area + trap_area) * height
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-8, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology for extruded 6-edge polygon: 2 caps + 6 side faces = 8 planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 8, f"Planar faces: expected 8, got {planar_faces}"
    
        # No cylindrical faces (no holes/fillets)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Symmetry about X=0 -> center of mass x ~ 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-10, f"Center of mass x: expected ~0, got {com.x}"
    
        # Bounding box should also be centered in X
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax) / 2.0}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670457/gpt_generated.stl')
