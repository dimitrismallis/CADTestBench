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
        # --- Parameters (units as given) ---
        d1 = 0.38527
        h1 = 0.256849
        d2 = 0.256849
        h2 = 0.493151
    
        r1 = d1 / 2.0
        r2 = d2 / 2.0
    
        # --- Step 1: Base cylinder (wider, shorter), base on Z=0 ---
        result = cq.Workplane("XY").cylinder(h1, r1, centered=(True, True, False))
    
        # --- Step 2: Second cylinder on top, centered on first cylinder axis ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(r2)
            .extrude(h2, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_z = h1 + h2
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall height: expected {expected_z}, got {bb.zlen}"
    
        # X/Y extents should match the larger diameter
        assert abs(bb.xlen - d1) < TOL, f"Overall X diameter: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d1) < TOL, f"Overall Y diameter: expected {d1}, got {bb.ylen}"
    
        # Should be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume should be sum of the two cylinder volumes (they touch at a face, no overlap volume)
        v1 = math.pi * (r1 ** 2) * h1
        v2 = math.pi * (r2 ** 2) * h2
        expected_v = v1 + v2
        actual_v = solid.Volume()
        assert abs(actual_v - expected_v) / expected_v < 5e-3, (
            f"Volume: expected {expected_v}, got {actual_v}"
        )
    
        # There should be two cylindrical side faces (one for each diameter)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Planar faces: bottom of first, interface ring on top of first, top of second => 3 planar faces
        # (Interface is annular planar face, still a plane face)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar faces: expected 3, got {plane_faces}"
    
        # Symmetry: center of bounding box in X/Y should be near origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, f"Center XY: expected (0,0), got ({cbb.x},{cbb.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00005161/gpt_generated.stl')
