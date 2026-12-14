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
        cyl_d = 0.988192
        cyl_r = cyl_d / 2.0
        height = 0.75
    
        oct_d = 0.79436  # interpreted as diameter across vertices (circumscribed circle)
        oct_R = oct_d / 2.0
        n = 8
    
        # --- Step 1: Base cylinder from circle sketch extrude ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(height)
    
        # --- Step 2: Octagonal through-hole cut from top face ---
        # Use polygon(n, diameter) where diameter is the circumscribed circle diameter.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(n, oct_d)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box (cylinder OD and height)
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X (OD): expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y (OD): expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z (height): expected {height}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Centering: bounding box centered at origin in X/Y; z from 0..height
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"BB zmax: expected {height}, got {bb.zmax}"
    
        # Volume check: cylinder minus octagonal prism
        cyl_vol = math.pi * (cyl_r ** 2) * height
        # Regular octagon area with circumradius R: A = (n/2) * R^2 * sin(2*pi/n)
        oct_area = (n / 2.0) * (oct_R ** 2) * math.sin(2.0 * math.pi / n)
        oct_vol = oct_area * height
        expected_vol = cyl_vol - oct_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol} (cyl {cyl_vol} - oct {oct_vol}), got {actual_vol}"
        )
    
        # Face type expectations:
        # - 2 planar annulus faces (top/bottom) + 1 outer cylindrical face + 8 inner planar faces (hole walls) = 11 faces total
        face_count = result.faces().size()
        assert face_count == 11, f"Faces: expected 11 (2 planar + 1 outer cyl + 8 hole walls), got {face_count}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 outer cylinder, got {cyl_faces}"
    
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar faces: expected 10 (2 caps + 8 hole walls), got {planar_faces}"
    
        # Hole existence / alignment: points inside/outside checks
        # Point along axis should be in the hole => NOT inside solid
        assert not solid.isInside((0, 0, height / 2.0), tolerance=1e-6), (
            "Center point should be in through-hole (not inside solid), but isInside returned True"
        )
        # Point near outer radius should be inside solid
        assert solid.isInside((0.49 * cyl_d, 0, height / 2.0), tolerance=1e-6), (
            "Point near outer wall should be inside solid, but isInside returned False"
        )
        # Point just outside should be outside
        assert not solid.isInside((0.51 * cyl_d, 0, height / 2.0), tolerance=1e-6), (
            "Point outside OD should be outside solid, but isInside returned True"
        )
    
        # Center of mass should lie on central axis (x=y=0) at mid-height due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - height / 2.0) < TOL, f"COM Z: expected {height/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997536/gpt_generated.stl')
