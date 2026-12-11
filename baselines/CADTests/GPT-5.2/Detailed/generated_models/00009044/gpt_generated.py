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
        h = 0.375
        outer_d = 1.5
        outer_r = outer_d / 2.0
    
        hole_d = 0.237219
        hole_r = hole_d / 2.0
    
        # --- Step 1: Create the main cylinder (axis along Z) ---
        result = cq.Workplane("XY").cylinder(h, outer_r)
    
        # --- Step 2: Add the central circular cutout (through-hole) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: cylinder should be centered at origin in X/Y, and centered in Z (CadQuery default)
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z: expected {h}, got {bb.zlen}"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs((bb.zmin + bb.zmax) / 2.0) < TOL, f"Z center: expected 0, got {(bb.zmin + bb.zmax)/2.0}"
    
        # Volume check: main cylinder volume minus through-hole cylinder volume
        expected_vol = math.pi * (outer_r ** 2) * h - math.pi * (hole_r ** 2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology / feature checks
        # Cylindrical faces: outer curved surface + inner hole surface = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer + hole), got {cyl_faces}"
    
        # Planar faces: top annulus + bottom annulus = 2
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top + bottom), got {planar_faces}"
    
        # Ensure there is exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Sanity check: point at center is void (inside hole), point in ring is solid
        assert not solid.isInside((0, 0, 0)), "Containment: expected center point to be in through-hole (not inside solid)"
        assert solid.isInside((outer_r * 0.9, 0, 0)), "Containment: expected point in outer ring to be inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009044/gpt_generated.stl')
