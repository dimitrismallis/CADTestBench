import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        W = 50.0          # width (X)
        H = 30.0          # height (Y)
        T = 3.0           # thickness (Z)
        R = 6.0           # radius for top-left and top-right corner rounds
    
        hole_d = 6.0
        hole_r = hole_d / 2.0
        hole_drop = 6.0   # from top edge down to hole center
    
        TOL = 1e-2
    
        # Key coordinates in XY sketch plane (centered)
        xL, xR = -W / 2.0, W / 2.0
        yB, yT = -H / 2.0, H / 2.0
    
        # Hole position (centered in X, slightly below top edge)
        hole_center_y = yT - hole_drop
    
        # --- Step 1: 2D outline using explicit lines/arcs (rounded only at the top corners) ---
        # Outline path (counter-clockwise):
        # (xL,yB) -> (xL,yT-R) -> arc to (xL+R,yT) -> (xR-R,yT) -> arc to (xR,yT-R) -> (xR,yB) -> close
        tag_2d = (
            cq.Workplane("XY")
            .moveTo(xL, yB)
            .lineTo(xL, yT - R)
            # top-left quarter-circle (tangent to left and top edges)
            .threePointArc((xL, yT), (xL + R, yT))
            .lineTo(xR - R, yT)
            # top-right quarter-circle
            .threePointArc((xR, yT), (xR, yT - R))
            .lineTo(xR, yB)
            .close()
        )
    
        # turn the closed wire into a face (so we can extrude)
        tag_face = tag_2d.makeFace()
    
        # --- Debug: Step 1 ---
        face1 = tag_face.val()
        bb1 = face1.BoundingBox()
        area1 = face1.Area()
        expected_area1 = (W * H) - 2.0 * (R * R) + 2.0 * (math.pi * R * R / 4.0)
        print("[Step 1 - 2D outline] BoundingBox (2D face): "
              f"xlen={bb1.xlen:.2f} (exp {W:.2f}), ylen={bb1.ylen:.2f} (exp {H:.2f}), zlen={bb1.zlen:.2f} (exp ~0)")
        print(f"[Step 1 - 2D outline] Area: {area1:.2f} (expected ~{expected_area1:.2f})")
        print(f"[Step 1 - 2D outline] Faces in WP: {tag_face.faces().size()} (expected: 1)")
        print(f"[Step 1 - 2D outline] "
              f"{'PASS' if abs(bb1.xlen - W) < 0.05 and abs(bb1.ylen - H) < 0.05 and abs(area1-expected_area1)/expected_area1 < 0.03 else 'MISMATCH: outline dims/area'}")
    
        # --- Step 2: Extrude to thickness ---
        tag_3d = tag_face.extrude(T)
    
        # --- Debug: Step 2 ---
        solid2 = tag_3d.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = expected_area1 * T
        print("[Step 2 - Extrude] BoundingBox: "
              f"xlen={bb2.xlen:.2f} (exp {W:.2f}), ylen={bb2.ylen:.2f} (exp {H:.2f}), zlen={bb2.zlen:.2f} (exp {T:.2f})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.2f} (expected ~{expected_vol2:.2f})")
        print(f"[Step 2 - Extrude] Solids: {tag_3d.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {tag_3d.faces('%CYLINDER').size()} (expected: 0)")
        print(f"[Step 2 - Extrude] "
              f"{'PASS' if abs(bb2.xlen - W) < 0.05 and abs(bb2.ylen - H) < 0.05 and abs(bb2.zlen - T) < 0.05 else 'MISMATCH: extrude dims'}")
    
        # --- Step 3: Add circular cutout (through hole) ---
        tag_final = (
            tag_3d
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_center_y)
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        solid3 = tag_final.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        cyl_faces3 = tag_final.faces("%CYLINDER").size()
        expected_vol3 = expected_vol2 - (math.pi * hole_r * hole_r * T)
        print("[Step 3 - Hole] BoundingBox: "
              f"xlen={bb3.xlen:.2f} (exp {W:.2f}), ylen={bb3.ylen:.2f} (exp {H:.2f}), zlen={bb3.zlen:.2f} (exp {T:.2f})")
        print(f"[Step 3 - Hole] Volume: {vol3:.2f} (expected ~{expected_vol3:.2f})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces3} (expected: 1)")
        hit_faces = solid3.facesIntersectedByLine((0, hole_center_y, 0), (0, 0, 1))
        print(f"[Step 3 - Hole] facesIntersectedByLine@hole center: {len(hit_faces)} (expected >= 2)")
        print(f"[Step 3 - Hole] "
              f"{'PASS' if cyl_faces3 >= 1 and abs(bb3.xlen - W) < 0.05 and abs(bb3.ylen - H) < 0.05 else 'MISMATCH: hole or outer dims'}")
    
        # --- Final object verification ---
        solid = tag_final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        assert tag_final.solids().size() == 1, f"Solids count: expected 1, got {tag_final.solids().size()}"
    
        assert abs(bb.xlen - W) < 0.05, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < 0.05, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < 0.05, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        cyl_faces = tag_final.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (one through-hole), got {cyl_faces}"
    
        # Hole emptiness at intended location (mid-thickness)
        assert not solid.isInside((0, hole_center_y, 0), tolerance=1e-6), (
            f"Hole center point should be empty: expected isInside=False, got True at (0, {hole_center_y}, 0)"
        )
        # Interior point away from hole should remain solid
        assert solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Body center point should be inside solid: expected isInside=True at (0,0,0)"
        )
    
        expected_final_vol = expected_area1 * T - (math.pi * hole_r * hole_r * T)
        rel_err = abs(vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.05, f"Volume: expected ~{expected_final_vol:.2f}, got {vol:.2f} (rel err {rel_err:.3f})"
    
        # Centered overall in X
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.2, f"Center of mass X: expected near 0, got {com.x}"
    
        return tag_final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670266/gpt_generated.stl')
