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
        main_d = 1.5
        main_r = main_d / 2.0
        height = 0.1
    
        hole_d = 0.1124
        hole_r = hole_d / 2.0
    
        padding = 0.041187
    
        # Per prompt: offset = (half the main cylinder's radius) - (half the hole diameter) - padding
        # "main cylinder's radius" = main_r, so half of that = main_r/2
        offset = (main_r / 2.0) - hole_r - padding
    
        # --- Step 1: Main cylinder (disk) ---
        result = cq.Workplane("XY").circle(main_r).extrude(height)
    
        # --- Step 2: Four through-holes in a square layout, rotated 45 degrees ---
        # Base square points (before 45° rotation)
        pts = [( offset,  offset),
               (-offset,  offset),
               (-offset, -offset),
               ( offset, -offset)]
    
        # Rotate points by +45° around origin in the sketch plane
        ang = math.radians(45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        pts_rot = [(ca*x - sa*y, sa*x + ca*y) for (x, y) in pts]
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts_rot)
            .hole(hole_d)
        )
    
        # --- Step 3: Rotate part 90 degrees about Y-axis ---
        # Rotate about global origin (part is centered on origin in XY; z from 0..height after extrude)
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Step 4: Translate to center in 3D space (center bounding box at origin) ---
        solid = result.val()
        bb = solid.BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        result = result.translate((-cx, -cy, -cz))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # After 90° rotation about Y: original Z thickness becomes X thickness.
        assert abs(bb.xlen - height) < TOL, f"BB X length: expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - main_d) < TOL, f"BB Y length: expected {main_d}, got {bb.ylen}"
        assert abs(bb.zlen - main_d) < TOL, f"BB Z length: expected {main_d}, got {bb.zlen}"
    
        # Centering check: bounding box center should be at origin
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs((bb.zmin + bb.zmax) / 2.0) < TOL, f"BB center Z: expected 0, got {(bb.zmin + bb.zmax)/2.0}"
    
        # Hole and outer cylinder face counts:
        # Expect 4 cylindrical faces for holes + 1 cylindrical face for outer surface
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5 (4 holes + outer), got {cyl_faces}"
    
        # Planar faces: two main disk faces + 4*2 circular cut faces? Actually holes create circular edges on planar faces but faces remain planar.
        # So should still be 2 planar faces (top and bottom) plus maybe additional planar faces from hole bottoms? through holes => none.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top/bottom), got {plane_faces}"
    
        # Volume check: disk minus 4 holes
        expected_vol = math.pi * (main_r ** 2) * height - 4.0 * (math.pi * (hole_r ** 2) * height)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Sanity: offset should be positive and holes should be within main cylinder radius
        assert offset > 0, f"Computed offset should be > 0, got {offset}"
        # farthest hole center radius from origin after rotation is sqrt(2)*offset, plus hole_r must be <= main_r
        max_center_r = math.sqrt(2) * offset
        assert max_center_r + hole_r <= main_r + 1e-6, (
            f"Hole placement: expected holes within disk radius {main_r}, "
            f"got max_center_r+hole_r={max_center_r+hole_r}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00034243/gpt_generated.stl')
