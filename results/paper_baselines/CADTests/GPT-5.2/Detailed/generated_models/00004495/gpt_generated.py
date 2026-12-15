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
        height = 0.75
        od = 0.85714
        id_ = 0.535714
    
        ro = od / 2.0
        ri = id_ / 2.0
    
        # --- Step 1: Outer cylinder (solid) ---
        result = cq.Workplane("XY").cylinder(height, ro)
    
        # --- Step 2: Inner through hole (cut) ---
        result = result.faces(">Z").workplane().hole(id_)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: cylinder is centered at origin by default
        assert abs(bb.xlen - od) < TOL, f"Overall X length: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Overall Y length: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
    
        # Center of bounding box should be at origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox: expected ~(0,0,0), got ({cbb.x},{cbb.y},{cbb.z})"
        )
    
        # Volume check: V = pi*(ro^2 - ri^2)*height
        expected_vol = math.pi * (ro**2 - ri**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
        )
    
        # Face topology checks (deterministic for a simple tube):
        # Planar faces: top annulus + bottom annulus = 2
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top/bottom), got {planar_faces}"
    
        # Cylindrical faces: outer curved + inner curved = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # The top face should have two circular edges (outer rim + inner rim)
        top_circ_edges = result.faces(">Z").edges("%Circle").size()
        assert top_circ_edges == 2, f"Top circular edges: expected 2, got {top_circ_edges}"
    
        # Basic sanity: hole exists by checking a point on axis is NOT inside, but a point in wall IS inside
        # Point along axis mid-height should be inside hole (thus not inside solid)
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), "Axis point (0,0,0): expected outside solid (in hole), but was inside"
        # Point in wall region should be inside
        mid_r = (ri + ro) / 2.0
        assert solid.isInside((mid_r, 0, 0), tolerance=1e-6), f"Wall point ({mid_r},0,0): expected inside solid, but was outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00004495/gpt_generated.stl')
