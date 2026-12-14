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
        od = 0.702675
        wall = 0.049281
        length = 0.75
    
        ro = od / 2.0
        ri = ro - wall
        assert ri > 0, "Invalid parameters: inner radius must be positive"
    
        # --- Step 1: Hollow cylinder (pipe) with axis along X ---
        outer = cq.Workplane("YZ").cylinder(length, ro, centered=(True, True, True))
        inner = cq.Workplane("YZ").cylinder(length, ri, centered=(True, True, True))
        pipe = outer.cut(inner)
    
        # --- Step 2: Remove a box-shaped section (sector-like) ---
        # Build the cut box aligned with axes:
        # create rectangle on YZ and extrude along +X by 'length', then shift to center it on X
        cut_box = (
            cq.Workplane("YZ")
            .rect(od, od)          # (Y, Z)
            .extrude(length)       # along +X from x=0..length
            .translate((-length / 2.0, 0, ro / 2.0))  # center in X and shift +Z to clip a portion
        )
    
        result = pipe.cut(cut_box)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: full length along X. Cut is shifted in +Z, so Z reduced, Y should remain full OD.
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Overall Y size: expected {od}, got {bb.ylen}"
        assert bb.zlen < od - 1e-4, f"Overall Z size should be reduced by cut: expected < {od}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check: (pipe volume) - (intersection volume with cut box)
        pipe_solid = pipe.val()
        inter = pipe_solid.intersect(cut_box.val())
        expected_vol = pipe_solid.Volume() - inter.Volume()
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / max(expected_vol, 1e-12)
        assert rel_err < 1e-4, (
            f"Volume: expected {expected_vol:.9f} (pipe - intersection), got {actual_vol:.9f}, rel_err={rel_err:.2e}"
        )
    
        # Planar faces: two ends + faces created by cut
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 4, f"Planar faces: expected at least 4 (2 ends + >=2 cut faces), got {planar_faces}"
    
        # Cylindrical faces: outer + inner curved surfaces should remain
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected at least 2 (inner+outer), got {cyl_faces}"
    
        # Verify "open" nature by checking containment on opposite sides (+Z removed, -Z remains).
        z_removed = ro * 0.9
        z_kept = -ro * 0.9
        assert solid.isInside((0, 0, z_kept), tolerance=1e-6), (
            f"Containment: expected point (0,0,{z_kept}) to be inside remaining pipe, but it is outside"
        )
        assert not solid.isInside((0, 0, z_removed), tolerance=1e-6), (
            f"Containment: expected point (0,0,{z_removed}) to be outside due to cut, but it is inside"
        )
    
        # Center of mass should shift toward -Z due to removal on +Z side
        com = cq.Shape.centerOfMass(solid)
        assert com.z < -1e-6, f"Center of mass Z: expected negative due to +Z cut, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00995686/gpt_generated.stl')
