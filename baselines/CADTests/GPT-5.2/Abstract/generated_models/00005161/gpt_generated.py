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
        # --- Parameters (mm) ---
        big_d = 100.0
        big_h = 40.0
    
        small_d = 90.0          # slightly smaller diameter
        small_h = 80.0          # larger height than the first cylinder
    
        big_r = big_d / 2.0
        small_r = small_d / 2.0
    
        # --- Step 1: Big cylinder, base on XY plane (z=0..big_h) ---
        result = cq.Workplane("XY").circle(big_r).extrude(big_h)
    
        # --- Step 2: Second cylinder on top, coaxial, from center of big cylinder top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(small_r).extrude(small_h)   # unions by default
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: X/Y governed by big diameter; Z is stacked heights
        expected_x = big_d
        expected_y = big_d
        expected_z = big_h + small_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Z length: expected {expected_z}, got {bb.zlen}"
    
        # Base should sit on Z=0 (extrude from XY plane upward)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
    
        # Centered about X/Y
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X center: expected 0.0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < TOL, f"Y center: expected 0.0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Volume should be sum of both cylinders (no overlap volume since they stack)
        expected_vol = math.pi * big_r**2 * big_h + math.pi * small_r**2 * small_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Topology checks:
        # Faces: bottom plane, top plane, and one planar annular "step" at z=big_h => 3 planar
        # plus two outer cylindrical faces (big side and small side) => 2 cylinders
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
    
        assert plane_faces == 3, f"Planar face count: expected 3, got {plane_faces}"
        assert cyl_faces == 2, f"Cylindrical face count: expected 2, got {cyl_faces}"
    
        # Ensure it's a single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00005161/gpt_generated.stl')
