import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters ---
        L = 1.49973      # overall length
        W = 0.16071      # overall width (also slot diameter)
        T = 0.05357      # thickness
        r = W / 2.0
        hole_d = 0.080357
        hole_r = hole_d / 2.0
    
        # centers of the semicircular ends (along X axis)
        end_x = (L / 2.0) - r
    
        # --- Step 2: Sketch capsule (rectangle with semicircular ends) ---
        profile = cq.Workplane("XY").slot2D(L, W)
    
        # --- Step 3: Extrude to thickness ---
        result = profile.extrude(T)
    
        # --- Step 4: Create two through holes at the centers of the semicircular ends ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(+end_x, 0.0), (-end_x, 0.0)])
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Symmetry / centroid: centered in X/Y; extruded from XY in +Z => center at z=T/2
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z - (T / 2.0)) < TOL, (
            f"Center: expected (~0,~0,{T/2.0}), got ({c.x},{c.y},{c.z})"
        )
    
        # Cylindrical faces: 2 hole cylinders + outer capsule has cylindrical curvature at both ends
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces (2 holes + 2 ends): expected 4, got {cyl_faces}"
    
        # Top face circular edges:
        # - 2 circles from the 2 holes
        # - 2 semicircular end edges on the outer boundary, both are circular edges geometrically
        top_circ_edges = result.faces(">Z").edges("%Circle").size()
        assert top_circ_edges == 4, f"Top face circular edges: expected 4 (2 holes + 2 ends), got {top_circ_edges}"
    
        # Hole void containment: points on hole centerlines should be outside material
        assert not solid.isInside((+end_x, 0.0, T / 2.0), tolerance=1e-6), (
            "Containment: expected +end hole center point to be in void, but is inside solid"
        )
        assert not solid.isInside((-end_x, 0.0, T / 2.0), tolerance=1e-6), (
            "Containment: expected -end hole center point to be in void, but is inside solid"
        )
        # Also ensure the geometric center is solid (not accidentally cut away)
        assert solid.isInside((0.0, 0.0, T / 2.0), tolerance=1e-6), (
            "Containment: expected center point (0,0,T/2) to be inside solid, but it is not"
        )
    
        # Volume check (analytic)
        capsule_area = (L - 2.0 * r) * W + math.pi * r * r
        expected_solid_vol = capsule_area * T
        expected_hole_vol = 2.0 * (math.pi * hole_r * hole_r * T)
        expected_vol = expected_solid_vol - expected_hole_vol
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol}, rel_err={rel_err}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00032961/gpt_generated.stl')
