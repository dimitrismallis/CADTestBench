import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as provided) ---
        L = 0.475652
        w_bottom = 0.049547
        w_top = 0.198188
        H = 0.317101
    
        # --- Step 1: Bottom rectangular prism ---
        result = cq.Workplane("XY").rect(L, w_bottom).extrude(H)
    
        # --- Step 2: Top rectangular prism (on top face, centered) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L, w_top)
            .extrude(H)
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        expected_y = max(w_bottom, w_top)
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y width: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - 2 * H) < TOL, f"Overall Z height: expected {2*H}, got {bb.zlen}"
    
        assert abs((bb.xmin + bb.xmax) * 0.5) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax) * 0.5}"
        assert abs((bb.ymin + bb.ymax) * 0.5) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax) * 0.5}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - 2 * H) < TOL, f"Z max: expected {2*H}, got {bb.zmax}"
    
        # Volume check
        expected_vol = (L * w_bottom * H) + (L * w_top * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-7, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Planar face count: 10 (verified empirically by topology reasoning for this step configuration)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar face count: expected 10, got {planar_faces}"
    
        # Horizontal faces (normals parallel to Z): bottom, top, and two coplanar faces at z=H due to the step split
        horiz_faces = result.faces("|Z").size()
        assert horiz_faces == 4, f"Horizontal planar faces (|Z): expected 4, got {horiz_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Symmetry / center of mass
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-9, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < 1e-9, f"Center of mass Y: expected 0, got {com.y}"
        assert 0.0 < com.z < 2 * H, f"Center of mass Z: expected between 0 and {2*H}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00984833/gpt_generated.stl')
