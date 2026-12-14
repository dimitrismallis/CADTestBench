import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_str(bb):
        return f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} (xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})"
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        h1 = 0.75
        d1 = 0.470339
        r1 = d1 / 2
    
        h2 = 0.082627
        d2 = 0.152542
        r2 = d2 / 2
    
        h3 = 0.190678
        d3 = 0.075981
        r3 = d3 / 2
    
        padding = 0.247881
    
        # Interpret padding as radial clearance from outer edge of cyl1 to centerline of cyl2/cyl3:
        # center_offset = R1 - padding, but clamp to >=0 to avoid nonsensical negative offsets.
        center_offset_raw = r1 - padding
        center_offset = max(0.0, center_offset_raw)
    
        # "slightly below the center": put it in -Y if we have a positive offset, else centered.
        off_x = 0.0
        off_y = -center_offset if center_offset > 0 else 0.0
    
        # --- Step 1: Main cylinder (height h1, diameter d1) ---
        result = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = math.pi * (r1**2) * h1
        print("[Step 1 - Main cylinder]")
        print(f"  BB: {_bb_str(bb1)}")
        print(f"  Expected BB: xlen~{d1:.6f}, ylen~{d1:.6f}, zlen~{h1:.6f}")
        print(f"  Volume: {vol1:.9f}, expected: {exp_vol1:.9f}")
        print(f"  Faces: {result.faces().size()} (expected 3 for a standalone cylinder)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        ok1 = (abs(bb1.xlen - d1) < 1e-4 and abs(bb1.ylen - d1) < 1e-4 and abs(bb1.zlen - h1) < 1e-4)
        print(f"  {'PASS' if ok1 else 'MISMATCH: main cylinder dimensions'}")
    
        # --- Step 2: Add second cylinder on one circular base (top face), offset in -Y ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(off_x, off_y)
            .circle(r2)
            .extrude(h2, combine=True)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_vol2 = exp_vol1 + math.pi * (r2**2) * h2  # face-touch union (no overlap volume)
        print("[Step 2 - Add second cylinder (boss)]")
        print(f"  padding={padding:.6f}, center_offset_raw={center_offset_raw:.6f}, clamped center_offset={center_offset:.6f}")
        print(f"  Offset used: (x={off_x:.6f}, y={off_y:.6f})")
        print(f"  BB: {_bb_str(bb2)}")
        print(f"  Volume: {vol2:.9f}, expected approx: {exp_vol2:.9f}")
        print(f"  Solids: {result.solids().size()} (expected 1 - fused)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected 2: main OD + boss OD)")
        ok2 = (
            result.solids().size() == 1
            and abs(vol2 - exp_vol2) / exp_vol2 < 0.02
            and result.faces("%Cylinder").size() >= 2
        )
        print(f"  {'PASS' if ok2 else 'MISMATCH: boss add/fusion/volume'}")
    
        # --- Step 3: Add third cylinder concentric with second, protruding outward from top of second ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(r3)
            .extrude(h3, combine=True)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        exp_vol3 = exp_vol2 + math.pi * (r3**2) * h3
        print("[Step 3 - Add third cylinder (concentric on boss)]")
        print(f"  BB: {_bb_str(bb3)}")
        print(f"  Volume: {vol3:.9f}, expected approx: {exp_vol3:.9f}")
        print(f"  Solids: {result.solids().size()} (expected 1)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected 3: main OD + boss OD + small OD)")
        ok3 = (
            result.solids().size() == 1
            and abs(vol3 - exp_vol3) / exp_vol3 < 0.02
            and result.faces("%Cylinder").size() >= 3
        )
        print(f"  {'PASS' if ok3 else 'MISMATCH: third cylinder add/volume/cylinder faces'}")
    
        # --- Step 4: Rotate entire assembly -90 degrees around Y axis ---
        result = result.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        vol4 = s4.Volume()
        print("[Step 4 - Rotate about Y by -90 deg]")
        print(f"  BB: {_bb_str(bb4)}")
        print(f"  Volume: {vol4:.9f} (should be unchanged from Step 3: {vol3:.9f})")
        print(f"  Faces: {result.faces().size()}, Cylindrical faces: {result.faces('%Cylinder').size()}")
        ok4 = abs(vol4 - vol3) / vol3 < 1e-6
        print(f"  {'PASS' if ok4 else 'MISMATCH: rotation changed volume'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
    
        exp_xlen = h1 + h2 + h3          # axis length after rotation (Z->X)
        exp_ylen = d1                    # envelope in Y still dominated by main cylinder OD
        exp_zlen = d1                    # envelope in Z dominated by main cylinder OD
        exp_vol = exp_vol3
    
        TOL_DIM = 5e-3
        TOL_VOL_REL = 0.02
    
        assert result.solids().size() == 1, f"Expected 1 fused solid, got {result.solids().size()}"
        assert abs(vol - exp_vol) / exp_vol < TOL_VOL_REL, f"Volume expected ~{exp_vol:.9f}, got {vol:.9f}"
    
        assert abs(bb.xlen - exp_xlen) < TOL_DIM, f"X length expected ~{exp_xlen:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - exp_ylen) < TOL_DIM, f"Y length expected ~{exp_ylen:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - exp_zlen) < TOL_DIM, f"Z length expected ~{exp_zlen:.6f}, got {bb.zlen:.6f}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Expected 3 cylindrical side faces (one per cylinder OD), got {cyl_faces}"
    
        # If we actually achieved a non-zero offset, COM should shift toward -Y; otherwise it should stay ~0.
        com = cq.Shape.centerOfMass(final)
        if center_offset > 1e-9:
            assert com.y < 0, f"Expected center of mass y<0 due to boss below center, got y={com.y}"
        else:
            assert abs(com.y) < 1e-6, f"Expected center of mass y~0 (offset clamped to 0), got y={com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670268/gpt_generated.stl')
