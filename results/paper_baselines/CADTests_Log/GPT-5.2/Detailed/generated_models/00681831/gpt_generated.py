import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        diam = 0.955953
        r = diam / 2.0
        width = 0.295686
    
        trap_base = 0.163062
        trap_top = trap_base  # per prompt
        offset = 0.698688
        trap_h = diam - offset  # per prompt
    
        # Notch placement: top of circle at y=+r, notch spans y in [r-trap_h, r]
        y_center_notch = r - trap_h / 2.0
    
        # Translation requested
        x_translate = 0.0
        y_translate = width / 2.0
        z_translate = -0.272116
    
        TOL = 1e-4
    
        # --- Step 1: Create full cylinder (before notch) ---
        base = cq.Workplane("XY").circle(r).extrude(width)
    
        # --- Debug: Step 1 ---
        s1 = base.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_full_vol = math.pi * r * r * width
        print(f"[Step 1 - Full cylinder] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f} (expected {diam:.6f}, {diam:.6f}, {width:.6f})")
        print(f"[Step 1 - Full cylinder] Volume={vol1:.9f} (expected ~{expected_full_vol:.9f})")
        print(f"[Step 1 - Full cylinder] Faces={base.faces().size()} (expected: 3)")
        print(f"[Step 1 - Full cylinder] Cylindrical faces={base.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 1 - Full cylinder] {'PASS' if abs(bb1.xlen-diam)<5e-3 and abs(bb1.ylen-diam)<5e-3 and abs(bb1.zlen-width)<5e-3 else 'MISMATCH: base cylinder dims'}")
    
        # --- Step 2: Cut the notch (rectangular prism cut) from the top of the circle ---
        cut_z = width + 1.0  # ensure it spans beyond the cylinder thickness
        cutter = (
            cq.Workplane("XY")
            .center(0, y_center_notch)
            .box(trap_base, trap_h, cut_z, centered=(True, True, True))
            .translate((0, 0, width / 2.0))  # align cutter in Z with cylinder mid-plane
        )
    
        notched = base.cut(cutter)
    
        # --- Debug: Step 2 ---
        s2 = notched.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_ylen_after_notch = diam - trap_h  # ymin stays ~-r, ymax becomes ~r-trap_h
        print(f"[Step 2 - Notched cylinder] BB xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f} (expected ylen ~{expected_ylen_after_notch:.6f}, zlen {width:.6f})")
        print(f"[Step 2 - Notched cylinder] Volume={vol2:.9f} (expected < {expected_full_vol:.9f})")
        print(f"[Step 2 - Notched cylinder] Faces={notched.faces().size()} (expected > 3)")
        print(f"[Step 2 - Notched cylinder] Cylindrical faces={notched.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 2 - Notched cylinder] {'PASS' if vol2 < vol1 and abs(bb2.ylen-expected_ylen_after_notch)<1e-2 else 'MISMATCH: notch size/location unexpected'}")
    
        # --- Step 3: Translate solid by (0, width/2, -0.272116) ---
        result = notched.translate((x_translate, y_translate, z_translate))
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        bbcenter3 = s3.CenterOfBoundBox()
        com3 = cq.Shape.centerOfMass(s3)
        print(f"[Step 3 - Translated] BB center=({bbcenter3.x:.6f}, {bbcenter3.y:.6f}, {bbcenter3.z:.6f})")
        print(f"[Step 3 - Translated] COM=({com3.x:.6f}, {com3.y:.6f}, {com3.z:.6f})")
        print(f"[Step 3 - Translated] BB zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} (expected zmin={z_translate:.6f}, zmax={z_translate+width:.6f})")
        print(f"[Step 3 - Translated] {'PASS' if abs(bb3.zmin-z_translate)<5e-6 and abs(bb3.zmax-(z_translate+width))<5e-6 else 'MISMATCH: Z translation/extents'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
        bbcenter = final.CenterOfBoundBox()
        com = cq.Shape.centerOfMass(final)
    
        # Parameter sanity
        assert trap_h > 0, f"Notch height must be positive; got trap_h={trap_h}"
        assert abs(trap_top - trap_base) < TOL, f"Top length expected equal to base length; got top={trap_top}, base={trap_base}"
    
        # X dimension should remain full diameter (notch is only at top in Y)
        assert abs(bb.xlen - diam) < 5e-3, f"Overall X size: expected ~{diam}, got {bb.xlen}"
    
        # Y dimension should shrink by trap_h (top removed)
        expected_ylen = diam - trap_h
        assert abs(bb.ylen - expected_ylen) < 1e-2, f"Overall Y size: expected ~{expected_ylen}, got {bb.ylen}"
    
        # Z dimension is extrusion thickness
        assert abs(bb.zlen - width) < 5e-3, f"Overall Z size: expected ~{width}, got {bb.zlen}"
    
        # Z translation: extrusion from z=0..width, then translated by z_translate
        assert abs(bb.zmin - z_translate) < 5e-6, f"Z min: expected {z_translate}, got {bb.zmin}"
        assert abs(bb.zmax - (z_translate + width)) < 5e-6, f"Z max: expected {z_translate+width}, got {bb.zmax}"
        assert abs(bbcenter.z - (z_translate + width/2.0)) < 5e-6, f"BB center Z: expected {z_translate+width/2.0}, got {bbcenter.z}"
    
        # Y translation: bounding box center shifts by +y_translate
        # Pre-translation Y bounds approx [-r, r-trap_h] -> center = (-trap_h)/2
        expected_bb_center_y = y_translate - trap_h / 2.0
        assert abs(bbcenter.y - expected_bb_center_y) < 1e-2, f"BB center Y: expected ~{expected_bb_center_y}, got {bbcenter.y}"
    
        # X remains centered
        assert abs(bbcenter.x - 0.0) < 5e-3, f"BB center X: expected ~0, got {bbcenter.x}"
    
        # Volume reduced relative to full cylinder
        assert vol < expected_full_vol, f"Volume: expected less than full cylinder {expected_full_vol}, got {vol}"
        assert vol > 0.5 * expected_full_vol, f"Volume: expected >50% of full cylinder; full={expected_full_vol}, got {vol}"
    
        # Face type checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 outer cylinder face, got {cyl_faces}"
        assert result.faces("%Plane").size() >= 2, f"Planar faces: expected at least 2, got {result.faces('%Plane').size()}"
    
        # COM sanity (X ~ 0, Z around mid-thickness, Y near translated value but shifted due notch)
        assert abs(com.x - 0.0) < 1e-2, f"COM X: expected near 0, got {com.x}"
        assert abs(com.z - (z_translate + width/2.0)) < 1e-2, f"COM Z: expected near {z_translate+width/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681831/gpt_generated.stl')
