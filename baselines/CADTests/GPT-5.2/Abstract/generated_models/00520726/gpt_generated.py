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
        side = 14.0                    # square side length
        height = 27.0                  # "almost twice" the side (2*14=28)
        wall = 1.6                     # wall thickness for hollowing
        floor = 1.6                    # thickness left at the top ("ceiling" when hollowed from bottom)
    
        stud_d = 8.0                   # reasonable LEGO-like stud diameter
        stud_h = height / 7.0          # about 1/7th of the square extrusion height
    
        # --- Step 1: Extrude a square to form an elongated square prism (base sits on Z=0) ---
        outer = cq.Workplane("XY").box(side, side, height, centered=(True, True, False))
    
        # --- Step 2: Hollow out from the bottom while keeping the top intact ---
        # Create an inner prism (cavity tool) that starts at Z=0 and rises up to (height - floor)
        inner_side = side - 2 * wall
        cavity_depth = height - floor
        cavity_tool = cq.Workplane("XY").box(inner_side, inner_side, cavity_depth, centered=(True, True, False))
    
        result = outer.cut(cavity_tool)
    
        # --- Step 3: Add a circular stud on top ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(stud_d / 2.0)
            .extrude(stud_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box:
        assert abs(bb.xlen - side) < TOL, f"Overall X: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - (height + stud_h)) < TOL, f"Overall Z: expected {height + stud_h}, got {bb.zlen}"
    
        # Placement/centering:
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
    
        # One solid:
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: stud outer wall + inner cylindrical face does not exist (cavity is rectangular)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (stud outer wall), got {cyl_faces}"
    
        # Cavity existence: a point within cavity region should be void; a point in the top "ceiling" should be solid.
        p_void = cq.Vector(0.0, 0.0, 0.5)                 # within the cut-out region
        p_solid_ceiling = cq.Vector(0.0, 0.0, height - 0.2)  # within the remaining top thickness
        assert not solid.isInside(p_void, tolerance=1e-6), (
            f"Cavity check: expected point {tuple(p_void.toTuple())} to be outside (void), but it is inside"
        )
        assert solid.isInside(p_solid_ceiling, tolerance=1e-6), (
            f"Ceiling check: expected point {tuple(p_solid_ceiling.toTuple())} to be inside solid, but it is outside"
        )
    
        # Volume check (outer prism - inner cavity + stud cylinder)
        outer_vol = side * side * height
        inner_vol = inner_side * inner_side * cavity_depth
        stud_vol = math.pi * (stud_d / 2.0) ** 2 * stud_h
        expected_vol = outer_vol - inner_vol + stud_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
        )
    
        # Planar faces sanity: should be > 6 due to hollowing (inner walls etc.)
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces >= 11, f"Planar faces: expected >= 11 due to inner cavity + outer faces, got {plane_faces}"
    
        # Stud height check via top Z max (already in bbox), and ensure stud adds a circular top edge
        circ_edges = result.edges("%CIRCLE").size()
        assert circ_edges >= 1, f"Circular edges: expected >= 1 from stud, got {circ_edges}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520726/gpt_generated.stl')
