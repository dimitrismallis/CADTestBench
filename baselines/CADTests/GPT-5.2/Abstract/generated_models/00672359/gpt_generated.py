import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 20.0          # square side length (mm)
        thickness = 2.0      # small extrusion amount (mm)
        s = side
    
        # --- Step 1: Create the 2D profile (square + attached right triangle) as one outer polygon ---
        pts = [
            (-s/2, -s/2),     # A
            ( s/2, -s/2),     # B
            ( s/2,  s/2),     # C
            (-s/2,  s/2 + s), # E (triangle apex above top-left)
            (-s/2,  s/2),     # D
        ]
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude by a small amount ---
        result = profile.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - s) < TOL, f"Overall X size: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - (2 * s)) < TOL, f"Overall Y size: expected {2*s}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z size: expected {thickness}, got {bb.zlen}"
    
        # Extents
        assert abs(bb.xmin - (-s/2)) < TOL and abs(bb.xmax - (s/2)) < TOL, (
            f"X extents: expected [{-s/2},{s/2}], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin - (-s/2)) < TOL and abs(bb.ymax - (s/2 + s)) < TOL, (
            f"Y extents: expected [{-s/2},{s/2 + s}], got [{bb.ymin},{bb.ymax}]"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: (square + right triangle) * thickness
        expected_vol = (s * s + 0.5 * s * s) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Faces: collinear left boundary merges two side faces -> 6 total
        total_faces = result.faces().size()
        assert total_faces == 6, f"Total faces: expected 6, got {total_faces}"
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar faces: expected 6 (all planar), got {planar_faces}"
    
        # Top/bottom faces
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Side faces perpendicular to Z
        side_faces = result.faces("#Z").size()
        assert side_faces == 4, f"Side faces (#Z): expected 4, got {side_faces}"
    
        # Center of mass sanity: should lie within the bounding box, and mid-thickness in Z
        com = cq.Shape.centerOfMass(solid)
        assert (bb.xmin - TOL) <= com.x <= (bb.xmax + TOL), (
            f"COM X within bbox: expected in [{bb.xmin},{bb.xmax}], got {com.x}"
        )
        assert (bb.ymin - TOL) <= com.y <= (bb.ymax + TOL), (
            f"COM Y within bbox: expected in [{bb.ymin},{bb.ymax}], got {com.y}"
        )
        assert abs(com.z - (bb.zmin + thickness/2)) < TOL, (
            f"COM Z: expected {bb.zmin + thickness/2}, got {com.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672359/gpt_generated.stl')
