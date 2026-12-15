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
        base_d = 0.681818
        base_r = base_d / 2.0
        base_h = 0.681818
    
        top_d = 1.5
        top_r = top_d / 2.0
        top_h = 0.252273
    
        # --- Step 1: Base cylinder (diameter 0.681818, height 0.681818) ---
        result = cq.Workplane("XY").circle(base_r).extrude(base_h)
    
        # --- Step 2: Larger circle near the top (on the top face) ---
        # --- Step 3: Extrude to form the upper cylindrical segment (height 0.252273) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(top_r).extrude(top_h)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = top_d
        expected_y = top_d
        expected_z = base_h + top_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Placement: extruded from Z=0 upwards
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
    
        # Center should be on axis in X/Y
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
    
        # Center Z must be volume-weighted centroid of the two cylinders
        v1 = math.pi * (base_r ** 2) * base_h
        v2 = math.pi * (top_r ** 2) * top_h
        z1 = base_h / 2.0
        z2 = base_h + top_h / 2.0
        expected_cz = (v1 * z1 + v2 * z2) / (v1 + v2)
        assert abs(c.z - expected_cz) < 5 * TOL, f"Center Z: expected {expected_cz}, got {c.z}"
    
        # Volume = sum of two cylinders (they meet at a face; no overlap volume)
        expected_vol = v1 + v2
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces: 3 planar (bottom, shoulder annulus, top) and 2 cylindrical (outer walls)
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert planar_faces == 3, f"Planar faces: expected 3 (bottom, shoulder, top), got {planar_faces}"
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two outer walls), got {cyl_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00982481/gpt_generated.stl')
