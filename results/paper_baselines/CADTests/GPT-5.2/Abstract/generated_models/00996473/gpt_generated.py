import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 120.0   # long rectangle
        width = 30.0
        thickness = 6.0  # small extrude
    
        hole_d = 5.0
        hole_r = hole_d / 2.0
    
        # Triangular hole pattern (3 points), in the top workplane coordinates
        hole_pts = [(-20.0, -6.0), (20.0, -6.0), (0.0, 10.0)]
    
        # --- Step 1: Sketch long rectangle on XY and extrude to make a plate ---
        result = cq.Workplane("XY").rect(length, width).extrude(thickness)
    
        # --- Step 2: On the top face, create three holes in a triangular formation ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y length: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z thickness: expected {thickness}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Through-holes: one cylindrical face per hole
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 3, f"Cylindrical face count: expected 3 (one per hole), got {cyl_face_count}"
    
        # Volume check: box minus 3 through-holes
        base_vol = length * width * thickness
        hole_vol = 3 * (math.pi * (hole_r ** 2)) * thickness
        expected_vol = base_vol - hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Hole void/material presence checks:
        # - At each hole center, the point should NOT be inside the solid.
        # - Slightly offset (outside hole radius) should be inside the solid.
        # Also verify top/bottom face intersections for that offset line.
        z_mid = thickness / 2.0
        probe_offset = hole_r + 1.0  # safely outside the hole, still on the plate
        for (x, y) in hole_pts:
            inside_at_center = solid.isInside((x, y, z_mid), tolerance=1e-6)
            assert inside_at_center is False, (
                f"isInside at hole center {(x,y)}: expected False (void), got {inside_at_center}"
            )
    
            # Offset in +X direction for a point expected to be within material
            px, py = x + probe_offset, y
            inside_in_material = solid.isInside((px, py, z_mid), tolerance=1e-6)
            assert inside_in_material is True, (
                f"isInside near hole {(x,y)} at {(px,py)}: expected True (material), got {inside_in_material}"
            )
    
            # A vertical line through material should intersect exactly two faces (top and bottom)
            faces_hit = solid.facesIntersectedByLine((px, py, z_mid), (0, 0, 1))
            assert len(faces_hit) == 2, (
                f"facesIntersectedByLine through material near hole {(x,y)}: expected 2 faces, got {len(faces_hit)}"
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00996473/gpt_generated.stl')
