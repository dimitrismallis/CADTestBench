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
        h = 0.6
        d = 1.5
        r = d / 2.0
        t = 0.075  # inward shell thickness (wall thickness)
    
        # --- Step 1: Create solid cylinder (centered about origin in Z by default) ---
        result = cq.Workplane("XY").cylinder(height=h, radius=r)
    
        # --- Step 2: Shell by removing the top face and offsetting inward ---
        result = result.faces(">Z").shell(-t)
    
        # --- Step 3: Translate so the base is centered at the origin (base at Z=0) ---
        result = result.translate((0, 0, h / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box: diameter in X/Y, height in Z, base at Z=0
        assert abs(bb.xlen - d) < TOL, f"X length: expected {d}, got {bb.xlen}"
        assert abs(bb.ylen - d) < TOL, f"Y length: expected {d}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z length: expected {h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Base Z (zmin): expected 0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Top Z (zmax): expected {h}, got {bb.zmax}"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer wall + inner wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Planar faces:
        # - outer bottom disk
        # - inner bottom disk (created by inward offset, sits at z=t)
        # - top rim annulus (opening boundary at z=h)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar faces: expected 3 (outer bottom + inner bottom + top rim), got {plane_faces}"
    
        # Volume check: outer cylinder volume minus inner cavity volume.
        # Inner cavity radius = r - t. Inner cavity height = h - t (because bottom offsets upward by t; top is open).
        expected_vol = (math.pi * r * r * h) - (math.pi * (r - t) ** 2 * (h - t))
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f} (rel err {rel_err:.4f})"
    
        # Center of bounding box should be at (0,0,h/2)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, (
            f"CenterOfBoundBox XY: expected (0,0), got ({cbb.x},{cbb.y})"
        )
        assert abs(cbb.z - h / 2.0) < TOL, f"CenterOfBoundBox Z: expected {h/2.0}, got {cbb.z}"
    
        # Sanity: point on axis near bottom is inside material; point on axis near top is in void (open cavity)
        assert solid.isInside((0, 0, 0.01), tolerance=1e-6), "Containment: expected point near base center to be inside material"
        assert not solid.isInside((0, 0, h - 0.01), tolerance=1e-6), "Containment: expected point near top center to be in cavity (not inside material)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520675/gpt_generated.stl')
