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
        base_side = 40.0          # mm
        top_side = 30.0           # mm (slightly smaller, centered)
        h = 2.0                   # mm extrusion height for each tier
    
        assert top_side < base_side
    
        # --- Step 1: Base square sketch and marginal extrude ---
        result = cq.Workplane("XY").rect(base_side, base_side).extrude(h)
    
        # --- Step 2: Smaller centered square on top face, extrude same amount ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").rect(top_side, top_side).extrude(h)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size: X/Y equal base square, Z equals 2*h
        assert abs(bb.xlen - base_side) < TOL, f"X size: expected {base_side}, got {bb.xlen}"
        assert abs(bb.ylen - base_side) < TOL, f"Y size: expected {base_side}, got {bb.ylen}"
        assert abs(bb.zlen - (2 * h)) < TOL, f"Z size: expected {2*h}, got {bb.zlen}"
    
        # Centered about origin in X/Y and base at -h? Actually first box extrude from XY goes +Z from 0
        # So zmin=0, zmax=2h, and x/y symmetric around 0.
        assert abs(bb.xmin + base_side / 2) < TOL and abs(bb.xmax - base_side / 2) < TOL, \
            f"X extents: expected [{-base_side/2},{base_side/2}], got [{bb.xmin},{bb.xmax}]"
        assert abs(bb.ymin + base_side / 2) < TOL and abs(bb.ymax - base_side / 2) < TOL, \
            f"Y extents: expected [{-base_side/2},{base_side/2}], got [{bb.ymin},{bb.ymax}]"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - (2 * h)) < TOL, \
            f"Z extents: expected [0,{2*h}], got [{bb.zmin},{bb.zmax}]"
    
        # Volume = base prism + top prism
        expected_vol = (base_side ** 2) * h + (top_side ** 2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, \
            f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Deterministic planar face count for a rectangular stepped extrusion:
        # bottom (1) + 4 base sides (4) + top (1) + 4 upper sides (4) + 1 horizontal "shoulder" ring face = 11 planar faces total
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 11, f"Planar face count: expected 11, got {planar_faces}"
    
        # Top face should be the smaller square: check area of topmost planar face
        top_face = result.faces(">Z").val()
        expected_top_area = top_side ** 2
        actual_top_area = top_face.Area()
        assert abs(actual_top_area - expected_top_area) < 1e-6, \
            f"Top face area: expected {expected_top_area}, got {actual_top_area}"
    
        # There should be exactly 1 solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Center of mass should be on Z axis (x=y=0) due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"Center of mass XY: expected (0,0), got ({com.x},{com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00676218/gpt_generated.stl')
