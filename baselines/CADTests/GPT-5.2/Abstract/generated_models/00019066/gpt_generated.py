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
        W = 20.0                 # base width (Y)
        L = 30.0                 # base length (X) -> 1.5 * W
        T = 2.0                  # thin plate thickness (Z)
    
        rod_xy = 2.0             # small rectangular rod cross-section size
        rod_h = 3.0 * L          # rod height = 3x rectangle length
    
        # --- Step 1: Base thin plate (rectangle extruded) ---
        result = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
    
        # --- Step 2: Small rectangular rod from a corner of the top face, pointing upward ---
        x_corner_center = L / 2.0 - rod_xy / 2.0
        y_corner_center = W / 2.0 - rod_xy / 2.0
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(x_corner_center, y_corner_center)
            .rect(rod_xy, rod_xy)
            .extrude(rod_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - L) < TOL, f"X size: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y size: expected {W}, got {bb.ylen}"
        expected_zlen = T + rod_h
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z size: expected {expected_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (T + rod_h)) < TOL, f"Z max: expected {T + rod_h}, got {bb.zmax}"
    
        # Aspect ratio requirement
        assert abs((L / W) - 1.5) < 1e-9, f"Aspect ratio L/W: expected 1.5, got {L/W}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (union with coincident interface only)
        expected_vol = (L * W * T) + (rod_xy * rod_xy * rod_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6 * expected_vol, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face type checks: prismatic => all planar
        plane_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        assert plane_faces == all_faces, f"Planar faces: expected all faces planar, got {plane_faces} planar of {all_faces}"
    
        # Horizontal faces: bottom of plate, remaining top of plate, and top of rod
        horiz_faces = result.faces("|Z").size()
        assert horiz_faces == 3, f"Horizontal faces (|Z): expected 3, got {horiz_faces}"
    
        # Exactly one face at global min Z and one face at global max Z
        assert result.faces("<Z").size() == 1, f"Faces at zmin (<Z): expected 1, got {result.faces('<Z').size()}"
        assert result.faces(">Z").size() == 1, f"Faces at zmax (>Z): expected 1, got {result.faces('>Z').size()}"
    
        # Total face count observed for this topology
        assert all_faces == 9, f"Face count: expected 9, got {all_faces}"
    
        # Rod presence/location via point containment
        test_pt_inside = (x_corner_center, y_corner_center, T + rod_h * 0.5)
        assert solid.isInside(test_pt_inside, tolerance=1e-6), (
            f"Rod presence: expected point {test_pt_inside} to be inside solid, but it was not"
        )
    
        test_pt_outside = (-x_corner_center, -y_corner_center, T + rod_h * 0.5)
        assert not solid.isInside(test_pt_outside, tolerance=1e-6), (
            f"Rod location: expected point {test_pt_outside} to be outside solid, but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00019066/gpt_generated.stl')
