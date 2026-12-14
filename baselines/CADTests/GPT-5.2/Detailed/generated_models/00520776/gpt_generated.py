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
        h = 0.381001
        outer_d = 1.5
        outer_r = outer_d / 2.0
    
        hole_d = 0.060198
        hole_r = hole_d / 2.0
    
        # --- Step 1: Outer circle and positive extrusion to form cylinder ---
        result = cq.Workplane("XY").circle(outer_r).extrude(h)
    
        # --- Step 2: Inner circle at center and negative extrusion to create through-hole ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z: expected {h}, got {bb.zlen}"
    
        # Placement checks (extrude from XY plane goes from Z=0..h)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBB X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBB Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - (h / 2.0)) < TOL, f"CenterOfBB Z: expected {h/2.0}, got {cbb.z}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Z max: expected {h}, got {bb.zmax}"
    
        # Volume check (outer cylinder minus inner cylinder)
        expected_vol = math.pi * (outer_r**2 - hole_r**2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cyl_faces_wp = result.faces("%CYLINDER")
        cyl_faces = cyl_faces_wp.size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer wall + hole wall), got {cyl_faces}"
    
        planar_faces = result.faces("%PLANE").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top + bottom), got {planar_faces}"
    
        # Verify the hole exists and is through by checking:
        # - top face has two circular edges (outer perimeter + hole edge)
        # - bottom face has two circular edges (outer perimeter + hole edge)
        top_circles = result.faces(">Z").edges("%CIRCLE").size()
        bot_circles = result.faces("<Z").edges("%CIRCLE").size()
        assert top_circles == 2, f"Top face circular edges: expected 2 (outer + hole), got {top_circles}"
        assert bot_circles == 2, f"Bottom face circular edges: expected 2 (outer + hole), got {bot_circles}"
    
        # Additionally, identify the smaller cylindrical face by area and recover its radius:
        # cylinder lateral area A = 2*pi*r*h => r = A/(2*pi*h)
        cyl_faces_list = cyl_faces_wp.vals()
        areas = [f.Area() for f in cyl_faces_list]
        inner_face_area = min(areas)  # hole wall is smaller radius => smaller area
        inferred_r = inner_face_area / (2.0 * math.pi * h)
        assert abs(inferred_r - hole_r) < 5e-4, (
            f"Hole radius from inner cylindrical face area: expected {hole_r}, got {inferred_r}"
        )
    
        # And outer cylindrical face radius similarly:
        outer_face_area = max(areas)
        inferred_outer_r = outer_face_area / (2.0 * math.pi * h)
        assert abs(inferred_outer_r - outer_r) < 5e-4, (
            f"Outer radius from outer cylindrical face area: expected {outer_r}, got {inferred_outer_r}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520776/gpt_generated.stl')
