import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        W = 80.0   # overall width (X)
        H = 50.0   # overall height (Y)
        T = 4.0    # extrusion thickness (Z) - "small amount"
    
        notch_w = 10.0
        notch_h = 8.0
    
        # --- Step 1: Create a sketch of a rectangle (as a base plate) ---
        result = cq.Workplane("XY").rect(W, H).extrude(T)
    
        # --- Step 2: Cutout two small rectangles from the bottom-left and bottom-right corners ---
        # Define notch centers in the same XY coordinates as the original rectangle.
        bl_center = (-W / 2 + notch_w / 2, -H / 2 + notch_h / 2)
        br_center = ( W / 2 - notch_w / 2, -H / 2 + notch_h / 2)
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([bl_center, br_center])
            .rect(notch_w, notch_h)
            .cutBlind(T)  # cut down from top face through full thickness
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions should remain outer W x H, thickness T
        assert abs(bb.xlen - W) < TOL, f"X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Z length: expected {T}, got {bb.zlen}"
    
        # Extrusion should be from z=0 to z=T
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - T) < TOL, f"Z max: expected {T}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base minus two notch prisms
        expected_vol = (W * H - 2.0 * (notch_w * notch_h)) * T
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face type sanity: no cylinders
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Planar faces should be at least top/bottom plus multiple sides due to notches
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 8, f"Planar faces: expected >= 8, got {planar_faces}"
    
        # Verify notch voids exist via point containment at mid-thickness
        z_mid = T / 2.0
        void_pts = [
            (-W/2 + notch_w/2, -H/2 + notch_h/2, z_mid),
            ( W/2 - notch_w/2, -H/2 + notch_h/2, z_mid),
        ]
        for p in void_pts:
            assert not solid.isInside(p, tolerance=1e-6), (
                f"Notch void: expected point {p} outside solid, but it was inside"
            )
    
        # Verify material near bottom but away from notches
        solid_pts = [
            (-W/2 + notch_w + 5.0, -H/2 + notch_h/2, z_mid),
            ( W/2 - notch_w - 5.0, -H/2 + notch_h/2, z_mid),
            (0.0, 0.0, z_mid),
        ]
        for p in solid_pts:
            assert solid.isInside(p, tolerance=1e-6), (
                f"Material: expected point {p} inside solid, but it was outside"
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00984234/gpt_generated.stl')
