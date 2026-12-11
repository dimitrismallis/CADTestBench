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
        # --- Parameters (units as given in prompt) ---
        cyl_h = 0.468766
        cyl_d = 1.31858
        cyl_r = cyl_d / 2.0
    
        prism_l = 1.5
        prism_w = 0.1875
        prism_h = 0.075
    
        # --- Step 1: Base cylinder (axis along +Z, sitting on Z=0) ---
        cyl = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Step 2: Rectangular prism ---
        # Create centered box, then translate so its bottom rests on cylinder top (Z=cyl_h)
        # and its center is aligned above cylinder center (X=0, Y=0).
        prism = (
            cq.Workplane("XY")
            .box(prism_l, prism_w, prism_h, centered=True)
            .translate((0, 0, cyl_h + prism_h / 2.0))
        )
    
        # --- Step 3: Union into final model ---
        result = cyl.union(prism)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box extents
        exp_x = prism_l
        exp_y = cyl_d  # cylinder diameter larger than prism width
        exp_z = cyl_h + prism_h
    
        assert abs(bb.xlen - exp_x) < TOL, f"BB X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BB Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BB Z length: expected {exp_z}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - exp_z) < TOL, f"BB zmax: expected {exp_z}, got {bb.zmax}"
    
        # Volume check (union should have no overlap volume since prism starts at z=cyl_h)
        cyl_vol = math.pi * (cyl_r**2) * cyl_h
        prism_vol = prism_l * prism_w * prism_h
        exp_vol = cyl_vol + prism_vol
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-6, (
            f"Volume: expected {exp_vol}, got {got_vol}"
        )
    
        # Type/topology sanity:
        # - Exactly one cylindrical face (the curved side of the cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # - Planar faces exist and should be at least the 2 cylinder caps + 6 prism faces
        #   (booleans may split faces, so exact count is not stable).
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 8, f"Planar faces: expected >= 8, got {plane_faces}"
    
        # Ensure there is exactly one bottom-most face and one top-most face, and they are planar
        zmin_faces = result.faces("<Z")
        zmax_faces = result.faces(">Z")
        assert zmin_faces.size() == 1, f"Faces at zmin: expected 1, got {zmin_faces.size()}"
        assert zmax_faces.size() == 1, f"Faces at zmax: expected 1, got {zmax_faces.size()}"
        assert zmin_faces.faces("%Plane").size() == 1, "Bottom-most face: expected planar"
        assert zmax_faces.faces("%Plane").size() == 1, "Top-most face: expected planar"
    
        # Center of mass should lie on Z axis by symmetry (x=y=0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert 0.0 < com.z < exp_z, f"Center of mass Z: expected between 0 and {exp_z}, got {com.z}"
    
        # Containment checks: point in cylinder material, point in prism material, and a point outside
        assert solid.isInside((0, 0, cyl_h / 2.0), tolerance=1e-7), "Expected point inside cylinder is not inside"
        assert solid.isInside((0, 0, cyl_h + prism_h / 2.0), tolerance=1e-7), "Expected point inside prism is not inside"
        assert not solid.isInside((exp_x, 0, exp_z / 2.0), tolerance=1e-7), "Expected outside point is unexpectedly inside"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00019015/gpt_generated.stl')
