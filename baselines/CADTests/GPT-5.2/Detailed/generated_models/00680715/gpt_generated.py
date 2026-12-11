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
        # --- Step 1: Parameters / derived dimensions ---
        height = 0.00656
        outer_d = 1.5
        offset = 0.203459
        inner_d = outer_d - 2.0 * offset
        assert inner_d > 0, "Derived inner diameter must be positive"
    
        ro = outer_d / 2.0
        ri = inner_d / 2.0
    
        # --- Step 2: Build annular cylinder (ring) along +Z on XY plane ---
        ring = (
            cq.Workplane("XY")
            .circle(ro)
            .extrude(height, combine=False)  # spans Z: [0, height]
            .faces(">Z").workplane()
            .circle(ri)
            .cutThruAll()
        )
    
        # --- Step 3: Re-orient so axis is X (rotate Z->X) ---
        result = ring.rotate((0, 0, 0), (0, 1, 0), 90)  # spans X: [0, height]
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - height) < TOL, f"X length: expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y length: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - outer_d) < TOL, f"Z length: expected {outer_d}, got {bb.zlen}"
    
        # Center location
        c = solid.Center()
        assert abs(c.x - (height / 2.0)) < TOL, f"Center X: expected {height/2.0}, got {c.x}"
        assert abs(c.y - 0.0) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - 0.0) < TOL, f"Center Z: expected 0, got {c.z}"
    
        # Volume
        expected_vol = math.pi * (ro**2 - ri**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Cylindrical faces: outer + inner
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # End faces should be the planar faces at min/max X
        left_face_wp = result.faces("<X")
        right_face_wp = result.faces(">X")
        assert left_face_wp.size() == 1, f"Min-X face count: expected 1, got {left_face_wp.size()}"
        assert right_face_wp.size() == 1, f"Max-X face count: expected 1, got {right_face_wp.size()}"
        assert left_face_wp.faces("%PLANE").size() == 1, "Min-X face: expected planar"
        assert right_face_wp.faces("%PLANE").size() == 1, "Max-X face: expected planar"
    
        # Hole/material existence checks using isInside (robust)
        eps = height * 1e-3  # tiny offset from end faces
        x_samples = [0.0 + eps, height - eps]
    
        r_mid = (ri + ro) / 2.0
        r_out = ro + 0.1
    
        for xs in x_samples:
            # Centerline should be in the hole => not inside solid
            assert not solid.isInside((xs, 0.0, 0.0), tolerance=1e-7), (
                f"Hole check at x={xs}: expected center to be outside (hole), but isInside=True"
            )
            # Mid-radius should be inside material
            assert solid.isInside((xs, r_mid, 0.0), tolerance=1e-7), (
                f"Material check at x={xs}: expected mid-radius to be inside, but isInside=False"
            )
            # Outside outer radius should be outside
            assert not solid.isInside((xs, r_out, 0.0), tolerance=1e-7), (
                f"Outside check at x={xs}: expected outside outer radius to be outside, but isInside=True"
            )
    
        # Inner diameter check via smaller cylindrical face bbox
        cyls = result.faces("%CYLINDER").vals()
        inner_face = min(cyls, key=lambda f: f.BoundingBox().ylen)
        ibb = inner_face.BoundingBox()
        assert abs(ibb.ylen - inner_d) < 1e-3, f"Inner hole Y dia: expected {inner_d}, got {ibb.ylen}"
        assert abs(ibb.zlen - inner_d) < 1e-3, f"Inner hole Z dia: expected {inner_d}, got {ibb.zlen}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00680715/gpt_generated.stl')
