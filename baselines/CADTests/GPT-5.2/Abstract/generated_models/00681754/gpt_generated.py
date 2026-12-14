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
        L = 80.0          # rectangle length (X)
        W = 40.0          # rectangle width  (Y)
        H_block = 20.0    # block height (Z)
        d_cyl = L / 4.0   # cylinder diameter (1/4 of rectangle length)
        r_cyl = d_cyl / 2.0
        H_cyl = 25.0      # cylinder height above block
    
        # --- Step 1: Sketch rectangle and extrude to form rectangular block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H_block)
    
        # --- Step 2: Sketch centered circle on top face ---
        # --- Step 3: Extrude circle upwards to create cylinder on top ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r_cyl).extrude(H_cyl)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
    
        # Overall bounding box dimensions
        bb = solid.BoundingBox()
        exp_x, exp_y, exp_z = L, W, H_block + H_cyl
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Should be a single solid (block fused with cylinder)
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Center of mass should lie on the central Z axis (symmetry in X and Y)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X symmetry: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y symmetry: expected ~0, got {com.y}"
    
        # Volume check (block + cylinder)
        expected_vol = (L * W * H_block) + (math.pi * (r_cyl ** 2) * H_cyl)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.002, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.6f})"
    
        # Feature check: cylindrical face(s) exist (at least the outer cylinder wall)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (outer boss), got {cyl_faces}"
    
        # Topmost face should be planar and located at expected max Z
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) == 1, f"Top face count at max Z: expected 1, got {len(top_faces)}"
        top_face = top_faces[0]
        top_center = top_face.CenterOfBoundBox()
        assert abs(top_center.z - (H_block + H_cyl)) < TOL, (
            f"Top face Z: expected {(H_block + H_cyl)}, got {top_center.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681754/gpt_generated.stl')
