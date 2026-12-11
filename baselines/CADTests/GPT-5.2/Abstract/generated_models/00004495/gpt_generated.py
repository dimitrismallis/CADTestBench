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
        outer_radius = 20.0
        inner_radius = 15.0
        height = 30.0
        assert inner_radius < outer_radius
    
        # --- Step 1: Outer cylinder (centered about origin) ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Step 2: Cut inner cylinder through all to create a hollow tube ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(2 * inner_radius)
    
        # --- Final object verification ---
        TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2 * outer_radius) < TOL, f"X length: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, f"Y length: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z length: expected {height}, got {bb.zlen}"
    
        # Centering (symmetric about origin)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected (0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        # Volume check against analytic tube volume
        expected_vol = math.pi * height * (outer_radius**2 - inner_radius**2)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Face-type checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top+bottom), got {planar_faces}"
    
        # Ray-cast through the wall in X: should intersect 4 faces total
        # (outer enter, inner enter, inner exit, outer exit)
        p0 = (outer_radius + 5.0, 0.0, 0.0)
        axis = (-1.0, 0.0, 0.0)
        hits = solid.facesIntersectedByLine(p0, axis)
        assert len(hits) == 4, f"Wall ray face hits: expected 4, got {len(hits)}"
    
        # Ensure those hits include cylindrical geometry (tube walls), not just planar caps
        hit_types = [f.geomType() for f in hits]
        cyl_hit_count = sum(1 for t in hit_types if "CYLINDER" in t.upper())
        assert cyl_hit_count >= 2, f"Wall ray cylindrical hit count: expected >=2, got {cyl_hit_count} (types={hit_types})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00004495/gpt_generated.stl')
