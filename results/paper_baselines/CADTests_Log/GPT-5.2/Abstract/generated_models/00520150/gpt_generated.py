import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_w = 60.0
        outer_h = 40.0
        leg = 15.0
        thickness = 12.0
    
        notch_w = outer_w - leg  # 45
        notch_h = outer_h - leg  # 25
    
        # Notch centered in the top-right region of the outer rectangle (outer centered at origin)
        notch_cx = (outer_w + leg) / 4.0  # 18.75
        notch_cy = (outer_h + leg) / 4.0  # 13.75
    
        TOL = 1e-3
    
        # --- Step 1: Outer rectangular prism ---
        result = cq.Workplane("XY").rect(outer_w, outer_h).extrude(thickness)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = outer_w * outer_h * thickness
        print(f"[Step 1 - Outer prism] BB (x,y,z): ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected ({outer_w:.2f}, {outer_h:.2f}, {thickness:.2f})")
        print(f"[Step 1 - Outer prism] Volume: {vol1:.2f} expected {exp_vol1:.2f}")
        print(f"[Step 1 - Outer prism] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Outer prism] {'PASS' if (abs(bb1.xlen-outer_w)<TOL and abs(bb1.ylen-outer_h)<TOL and abs(bb1.zlen-thickness)<TOL) else 'MISMATCH: outer prism dims'}")
    
        # --- Step 2: Notch cut (through all) to make the L ---
        # Use pushPoints() to locate the notch center explicitly in workplane coordinates.
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .pushPoints([(notch_cx, notch_cy)])
            .rect(notch_w, notch_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (outer_w * outer_h - notch_w * notch_h) * thickness
        removed = exp_vol1 - vol2
        expected_removed = notch_w * notch_h * thickness
        print(f"[Step 2 - Notch cut] BB (x,y,z): ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected ({outer_w:.2f}, {outer_h:.2f}, {thickness:.2f})")
        print(f"[Step 2 - Notch cut] Volume: {vol2:.2f} expected {expected_vol2:.2f}")
        print(f"[Step 2 - Notch cut] Removed volume: {removed:.2f} expected {expected_removed:.2f}")
        print(f"[Step 2 - Notch cut] Total faces: {result.faces().size()} (note: may vary due to face merging)")
        print(f"[Step 2 - Notch cut] Planar faces: {result.faces('%Plane').size()} (expected: all planar)")
        print(f"[Step 2 - Notch cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Notch cut] Faces |Z (parallel to XY): {result.faces('|Z').size()} (expected: 2)")
        print(f"[Step 2 - Notch cut] {'PASS' if (abs(bb2.xlen-outer_w)<TOL and abs(bb2.ylen-outer_h)<TOL and abs(bb2.zlen-thickness)<TOL) else 'MISMATCH: bbox changed'}")
    
        # --- Final object verification ---
        final = result
        bb = final.val().BoundingBox()
    
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        actual_vol = final.val().Volume()
        expected_vol = (outer_w * outer_h - notch_w * notch_h) * thickness
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        assert final.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
        )
        assert final.faces("%Plane").size() == final.faces().size(), (
            f"Planar faces: expected all planar, got {final.faces('%Plane').size()} of {final.faces().size()}"
        )
        assert final.faces("|Z").size() == 2, f"Faces parallel to XY: expected 2, got {final.faces('|Z').size()}"
    
        # COM sanity: notch removed from +X,+Y
        com = cq.Shape.centerOfMass(final.val())
        assert com.x < 0 and com.y < 0, f"Center of mass: expected x<0,y<0, got ({com.x},{com.y})"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520150/gpt_generated.stl')
