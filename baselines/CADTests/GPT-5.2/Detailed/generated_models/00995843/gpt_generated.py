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
        d1 = 0.567213
        h1 = 0.5625
    
        d2 = 0.266022
        h2 = 0.1875
    
        r1 = d1 / 2.0
        r2 = d2 / 2.0
    
        # --- Step 1: Base cylinder (Ø0.567213, height 0.5625) ---
        result = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Step 2: Top boss cylinder (Ø0.266022, height 0.1875) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(h2)
    
        # --- Final object verification ---
        TOL = 1e-4  # small model units -> tight tolerance
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        expected_height = h1 + h2
        assert abs(bb.zlen - expected_height) < TOL, f"Overall height Z: expected {expected_height}, got {bb.zlen}"
        assert abs(bb.xlen - d1) < TOL, f"Overall diameter X: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d1) < TOL, f"Overall diameter Y: expected {d1}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at Z=0: expected zmin 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_height) < TOL, f"Top at Z={expected_height}: expected zmax {expected_height}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check (union of two cylinders stacked)
        v_expected = math.pi * (r1**2) * h1 + math.pi * (r2**2) * h2
        v_actual = solid.Volume()
        assert abs(v_actual - v_expected) < 1e-6, f"Volume: expected {v_expected}, got {v_actual}"
    
        # Cylindrical faces: outer curved face + boss curved face = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical face count: expected 2, got {cyl_faces}"
    
        # Planar faces: bottom + top of boss + annular shoulder on base = 3
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar face count: expected 3, got {plane_faces}"
    
        # Center of bounding box should be on Z mid and X,Y ~0 due to symmetry
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - expected_height/2) < TOL, f"CenterOfBoundBox Z: expected {expected_height/2}, got {cbb.z}"
    
        # Inside/outside spot checks to confirm both radii at appropriate heights
        # Point inside base but outside boss at boss-height region (just above shoulder)
        z_shoulder = h1 + 0.01 * h2
        assert solid.isInside((0.0, 0.0, z_shoulder), tolerance=1e-9), "Containment: expected center point inside solid"
        assert solid.isInside((r2 * 0.99, 0.0, z_shoulder), tolerance=1e-9), "Containment: expected near-boss radius point inside (boss present)"
        assert not solid.isInside((r2 * 1.01, 0.0, z_shoulder), tolerance=1e-9), "Containment: expected just outside boss radius to be outside at boss height"
        # But at same radius slightly below the shoulder (within base), should be inside up to r1
        z_below = h1 - 0.01 * h1
        assert solid.isInside((r2 * 1.05, 0.0, z_below), tolerance=1e-9), "Containment: expected point between r2 and r1 to be inside below shoulder"
        assert not solid.isInside((r1 * 1.01, 0.0, z_below), tolerance=1e-9), "Containment: expected just outside base radius to be outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00995843/gpt_generated.stl')
