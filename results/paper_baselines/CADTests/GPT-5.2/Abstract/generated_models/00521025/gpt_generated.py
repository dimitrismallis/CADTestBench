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
        base_w = 80.0   # X length
        base_h = 40.0   # Y width/height in sketch
        thickness = 4.0 # slight extrusion
    
        # Hole is 1/8th the size (area) of the original rectangle.
        # Choose dimensions that satisfy (w_hole * h_hole) = (base_w * base_h)/8.
        # A simple proportional choice: w_hole = base_w/2, h_hole = base_h/4 -> area = base_w*base_h/8.
        hole_w = base_w / 2.0  # horizontal
        hole_h = base_h / 4.0
    
        # Position the hole "close to the bottom" (near -Y edge), centered in X.
        # Base extends from y=-base_h/2 .. +base_h/2, so bottom edge is -base_h/2.
        bottom_margin = 4.0
        hole_center_y = -base_h / 2.0 + bottom_margin + hole_h / 2.0  # keep it inside the plate
    
        # --- Step 1: Create the base rectangle ---
        result = cq.Workplane("XY").rect(base_w, base_h).extrude(thickness)
    
        # --- Step 2: Cut the rectangular hole (through all) near bottom, horizontal ---
        result = (
            result
            .faces(">Z").workplane()
            .center(0, hole_center_y)
            .rect(hole_w, hole_h)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - base_w) < TOL, f"Overall X: expected {base_w}, got {bb.xlen}"
        assert abs(bb.ylen - base_h) < TOL, f"Overall Y: expected {base_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (base minus rectangular prismatic hole)
        expected_vol = (base_w * base_h * thickness) - (hole_w * hole_h * thickness)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Planar faces: for a box with a rectangular through-hole, expect 10 planar faces
        # (top: 2 faces (outer ring + hole top), bottom: 2, sides: 4 outer, plus 2 interior hole walls parallel to X and 2 parallel to Y -> those are planar too)
        # Total = 2(top/bot outer)?? Let's count robustly by expectation for rectangular through-cut:
        # Outer box has 6 planar faces. Through-hole adds 4 planar faces (hole walls). Total 10.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10, got {plane_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Center of mass should remain on X=0 due to symmetry in X
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"COM x symmetry: expected ~0, got {com.x}"
    
        # Verify the hole exists by checking a vertical line through hole center does NOT intersect the solid
        # (it should pass entirely through empty space).
        axis = (0, 0, 1)
        faces_hit_in_hole = solid.facesIntersectedByLine((0, hole_center_y, thickness / 2.0), axis, tol=1e-4)
        assert len(faces_hit_in_hole) == 0, (
            f"Line through hole center: expected 0 intersected faces (empty hole), got {len(faces_hit_in_hole)}"
        )
    
        # Verify material exists above the hole: pick a point at same X, but at Y=0 (center of plate),
        # which should intersect top & bottom faces -> 2 intersections
        faces_hit_solid = solid.facesIntersectedByLine((0, 0.0, thickness / 2.0), axis, tol=1e-4)
        assert len(faces_hit_solid) == 2, (
            f"Line through solid region: expected 2 intersected faces (top+bottom), got {len(faces_hit_solid)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521025/gpt_generated.stl')
