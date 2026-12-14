import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(shape: cq.Shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # -------------------------
        # Parameters (units as given)
        # -------------------------
        main_d = 1.5
        main_r = main_d / 2.0
        height = 0.1
    
        hole_d = 0.1124
        hole_r = hole_d / 2.0
        padding = 0.041187
    
        # Offset formula: half main radius - half hole diameter - padding
        # (half main radius) = main_r/2; (half hole diameter) = hole_d/2 = hole_r
        hole_offset = (main_r / 2.0) - hole_r - padding
    
        # -------------------------
        # Step 1: Main cylinder
        # -------------------------
        result = cq.Workplane("XY").circle(main_r).extrude(height)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb, (xlen, ylen, zlen), _ = _bb_info(s1)
        expected_vol_1 = math.pi * (main_r**2) * height
        print("[Step 1 - Main cylinder]")
        print(f"  BoundingBox (x,y,z): ({xlen:.6f}, {ylen:.6f}, {zlen:.6f}) expected approx ({main_d:.6f}, {main_d:.6f}, {height:.6f})")
        print(f"  zmin/zmax: ({bb.zmin:.6f}, {bb.zmax:.6f}) expected (-{height/2:.6f}, +{height/2:.6f}) because extrude is centered about workplane")
        print(f"  Volume: {s1.Volume():.9f} expected {expected_vol_1:.9f}")
        print(f"  Faces total: {result.faces().size()} expected 3 (top, bottom, cylindrical)")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(xlen-main_d)<TOL and abs(ylen-main_d)<TOL and abs(zlen-height)<TOL) else 'MISMATCH'}")
    
        # -------------------------
        # Step 2: 4 symmetric through-holes in square layout (before any rotation)
        # -------------------------
        pts = [
            (+hole_offset, +hole_offset),
            (+hole_offset, -hole_offset),
            (-hole_offset, +hole_offset),
            (-hole_offset, -hole_offset),
        ]
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)  # through hole since depth=None defaults to through the solid thickness in this context
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2, (xlen2, ylen2, zlen2), _ = _bb_info(s2)
        expected_hole_vol = 4 * math.pi * (hole_r**2) * height
        expected_vol_2 = expected_vol_1 - expected_hole_vol
        cyl_faces_2 = result.faces("%Cylinder").size()
        print("[Step 2 - Four holes cut]")
        print(f"  hole_offset: {hole_offset:.6f} (computed)")
        print(f"  BoundingBox (x,y,z): ({xlen2:.6f}, {ylen2:.6f}, {zlen2:.6f}) expected unchanged (~{main_d:.6f}, ~{main_d:.6f}, ~{height:.6f})")
        print(f"  Volume: {s2.Volume():.9f} expected ~{expected_vol_2:.9f} (main minus 4 holes)")
        print(f"  Cylindrical faces: {cyl_faces_2} expected >= 5 (outer cylinder + 4 hole walls)")
        print(f"  Faces total: {result.faces().size()} (diagnostic)")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(xlen2-main_d)<TOL and abs(ylen2-main_d)<TOL and abs(zlen2-height)<TOL and cyl_faces_2>=5) else 'MISMATCH'}")
    
        # -------------------------
        # Step 3: Rotate configuration 45 degrees about Z
        # -------------------------
        result = result.rotate((0, 0, 0), (0, 0, 1), 45)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3, (xlen3, ylen3, zlen3), _ = _bb_info(s3)
        # For a circle, rotation around Z shouldn't change x/y extents.
        print("[Step 3 - Rotate 45 deg about Z]")
        print(f"  BoundingBox (x,y,z): ({xlen3:.6f}, {ylen3:.6f}, {zlen3:.6f}) expected unchanged (~{main_d:.6f}, ~{main_d:.6f}, ~{height:.6f})")
        print(f"  Volume: {s3.Volume():.9f} expected unchanged ~{expected_vol_2:.9f}")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(xlen3-main_d)<TOL and abs(ylen3-main_d)<TOL and abs(zlen3-height)<TOL) else 'MISMATCH'}")
    
        # -------------------------
        # Step 4: Rotate part 90 degrees around Y-axis
        # -------------------------
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4, (xlen4, ylen4, zlen4), (xmin4, xmax4, ymin4, ymax4, zmin4, zmax4) = _bb_info(s4)
        # After Y-rotation, original Z thickness (height) becomes X thickness.
        print("[Step 4 - Rotate 90 deg about Y]")
        print(f"  BoundingBox (x,y,z): ({xlen4:.6f}, {ylen4:.6f}, {zlen4:.6f}) expected approx ({height:.6f}, {main_d:.6f}, {main_d:.6f})")
        print(f"  CenterOfBoundBox: {s4.CenterOfBoundBox()}")
        print(f"  Volume: {s4.Volume():.9f} expected unchanged ~{expected_vol_2:.9f}")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(xlen4-height)<TOL and abs(ylen4-main_d)<TOL and abs(zlen4-main_d)<TOL) else 'MISMATCH'}")
    
        # -------------------------
        # Step 5: Translate to center in 3D space (bounding-box center to origin)
        # -------------------------
        cbb = s4.CenterOfBoundBox()
        result = result.translate((-cbb.x, -cbb.y, -cbb.z))
    
        # --- Debug: Step 5 ---
        s5 = result.val()
        bb5, (xlen5, ylen5, zlen5), _ = _bb_info(s5)
        cbb5 = s5.CenterOfBoundBox()
        com5 = cq.Shape.centerOfMass(s5)
        print("[Step 5 - Translate to center]")
        print(f"  BoundingBox (x,y,z): ({xlen5:.6f}, {ylen5:.6f}, {zlen5:.6f}) expected approx ({height:.6f}, {main_d:.6f}, {main_d:.6f})")
        print(f"  CenterOfBoundBox after translate: ({cbb5.x:.9f}, {cbb5.y:.9f}, {cbb5.z:.9f}) expected (0,0,0)")
        print(f"  Center of mass (diagnostic): ({com5.x:.9f}, {com5.y:.9f}, {com5.z:.9f})")
        print(f"  PASS/MISMATCH: {'PASS' if (abs(cbb5.x)<1e-6 and abs(cbb5.y)<1e-6 and abs(cbb5.z)<1e-6) else 'MISMATCH'}")
    
        # -------------------------
        # --- Final object verification ---
        # -------------------------
        final = result.val()
        bbF = final.BoundingBox()
    
        # Dimensions after Y-rotation: X = height, Y = main_d, Z = main_d
        assert abs(bbF.xlen - height) < 2e-3, f"X length expected {height}, got {bbF.xlen}"
        assert abs(bbF.ylen - main_d) < 2e-3, f"Y length expected {main_d}, got {bbF.ylen}"
        assert abs(bbF.zlen - main_d) < 2e-3, f"Z length expected {main_d}, got {bbF.zlen}"
    
        # Centering
        cbbF = final.CenterOfBoundBox()
        assert abs(cbbF.x) < 1e-6 and abs(cbbF.y) < 1e-6 and abs(cbbF.z) < 1e-6, (
            f"Part not centered by bounding box: CenterOfBoundBox={cbbF}"
        )
    
        # Volume check (within 1% relative) - should be invariant to rigid transforms
        volF = final.Volume()
        assert abs(volF - expected_vol_2) / expected_vol_2 < 0.01, (
            f"Volume expected ~{expected_vol_2}, got {volF}"
        )
    
        # Cylindrical faces: outer cylinder + 4 hole cylinders = at least 5 cylinders
        cyl_faces_F = result.faces("%Cylinder").size()
        assert cyl_faces_F >= 5, f"Expected >=5 cylindrical faces (outer + 4 holes), got {cyl_faces_F}"
    
        # Ensure we still have exactly one solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00034243/gpt_generated.stl')
