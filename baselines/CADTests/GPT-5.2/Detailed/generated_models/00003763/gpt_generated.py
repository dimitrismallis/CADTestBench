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
        h1 = 0.248985
        d1 = 0.192096
    
        h2 = 0.220645
        d2 = 0.13302
    
        h3 = 0.070261
        d3 = 0.250707
    
        total_h = h1 + h2 + h3  # should be 0.539891
        hole_d = 0.098666
    
        r1, r2, r3, rh = d1 / 2.0, d2 / 2.0, d3 / 2.0, hole_d / 2.0
    
        # --- Step 1: First cylinder sitting on XY plane (base at z=0) ---
        cyl1 = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Step 2: Second cylinder attached to center of first cylinder base, on opposite base (top) ---
        cyl2 = cq.Workplane("XY", origin=(0, 0, h1)).circle(r2).extrude(h2)
    
        # --- Step 3: Third cylinder attached to top of second cylinder ---
        cyl3 = cq.Workplane("XY", origin=(0, 0, h1 + h2)).circle(r3).extrude(h3)
    
        # --- Step 4: Union into one stepped solid ---
        result = cyl1.union(cyl2).union(cyl3)
    
        # --- Step 5: Axial through cut-out hole through entire assembly ---
        # Start from bottom face center and cut thru all.
        result = result.faces("<Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-3  # small because dimensions are small
        solid = result.findSolid()
        bb = solid.BoundingBox()
    
        # total height check
        assert abs(total_h - 0.539891) < 1e-6, f"Total height arithmetic: expected 0.539891, got {total_h}"
    
        # Bounding box: outermost diameter is d3, height is total_h; base at z=0
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - total_h) < TOL, f"BB zmax: expected {total_h}, got {bb.zmax}"
        assert abs(bb.zlen - total_h) < TOL, f"BB zlen: expected {total_h}, got {bb.zlen}"
    
        assert abs(bb.xlen - d3) < TOL, f"BB xlen: expected {d3}, got {bb.xlen}"
        assert abs(bb.ylen - d3) < TOL, f"BB ylen: expected {d3}, got {bb.ylen}"
    
        # Centering in X/Y
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, f"BB center XY: expected (0,0), got ({cbb.x},{cbb.y})"
    
        # Volume check: sum of cylinder volumes minus hole volume
        v_expected = (
            math.pi * (r1 ** 2) * h1
            + math.pi * (r2 ** 2) * h2
            + math.pi * (r3 ** 2) * h3
            - math.pi * (rh ** 2) * total_h
        )
        v_actual = solid.Volume()
        assert abs(v_actual - v_expected) / v_expected < 0.01, (
            f"Volume: expected ~{v_expected:.9f}, got {v_actual:.9f}"
        )
    
        # Face type sanity:
        # Expect 1 cylindrical face for each outer cylinder (3) + 1 cylindrical face for the hole (1) = 4
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (3 outer + 1 hole), got {cyl_faces}"
    
        # Planar faces:
        # External planar faces: bottom, top, plus two annular shoulders at z=h1 and z=h1+h2 -> 4 planar faces.
        # Plus planar faces produced by the hole on bottom and top are still part of those faces (not extra faces).
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 4, f"Planar faces: expected 4 (bottom/top + 2 shoulders), got {plane_faces}"
    
        # Ensure the hole actually goes through (line along Z should hit at least 2 cylindrical faces?):
        # Check that point at center is not inside solid due to hole (at mid-height)
        mid_pt = (0, 0, total_h / 2.0)
        assert not solid.isInside(mid_pt, tolerance=1e-6), f"Hole check: expected center point {mid_pt} to be outside solid (in hole)"
    
        # Ensure material exists near outer radius at mid-height (within largest cylinder section z near top of 2nd? pick z in 3rd)
        mat_pt = (r3 * 0.9, 0, h1 + h2 + h3 / 2.0)
        assert solid.isInside(mat_pt, tolerance=1e-6), f"Material check: expected point {mat_pt} to be inside solid"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00003763/gpt_generated.stl')
