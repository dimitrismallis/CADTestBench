import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 0.448905
        W = 0.75
        depth = 0.136861
    
        hole_L = 0.328467
        hole_W = 0.229927
        gap = 0.104015
    
        # choose a reasonable fillet radius (prompt doesn't specify exact value)
        hole_r = 0.2 * min(hole_L, hole_W)
        hole_r = min(hole_r, 0.5 * min(hole_L, hole_W) - 1e-6)
    
        x_offset = gap / 2.0 + hole_L / 2.0
    
        # --- Step 1: Outer block extrusion ---
        result = cq.Workplane("XY").rect(L, W).extrude(depth)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Outer block] BoundingBox: xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Outer block] Expected: xlen={L:.6f}, ylen={W:.6f}, zlen={depth:.6f}")
        print(f"[Step 1 - Outer block] Volume: {s1.Volume():.12f} (expected {L*W*depth:.12f})")
        print(f"[Step 1 - Outer block] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Outer block] {'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-depth)<1e-6) else 'MISMATCH: outer dimensions'}")
    
        # --- Step 2: Create and cut two rounded-rectangle holes ---
        hole_sk = cq.Sketch().rect(hole_L, hole_W).vertices().fillet(hole_r)
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_offset, 0.0), (x_offset, 0.0)])
            .placeSketch(hole_sk)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Holes cut] BoundingBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Holes cut] Volume: {s2.Volume():.12f}")
        print(f"[Step 2 - Holes cut] Cylindrical faces: {cyl_faces} (expected: 4 for 2 holes x 2 cylinders per hole sidewall, typically)")
        print(f"[Step 2 - Holes cut] Total faces: {result.faces().size()}")
        print(f"[Step 2 - Holes cut] {'PASS' if (abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-depth)<1e-6 and cyl_faces>0) else 'MISMATCH: post-cut geometry'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z depth: expected {depth}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces should exist due to rounded corners in holes
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 4, f"Cylindrical faces: expected at least 4, got {cyl_count}"
    
        # Through-hole checks via line intersection:
        # - Through each hole center: line should intersect *more* faces than a solid region line.
        # - Through the middle gap (x=0): should behave like solid region (no hole).
        # Use a point at mid-thickness and cast along +Z.
        p_left = (-x_offset, 0.0, depth / 2.0)
        p_right = (x_offset, 0.0, depth / 2.0)
        p_gap = (0.0, 0.0, depth / 2.0)
        axis = (0.0, 0.0, 1.0)
    
        faces_left = solid.facesIntersectedByLine(p_left, axis)
        faces_right = solid.facesIntersectedByLine(p_right, axis)
        faces_gap = solid.facesIntersectedByLine(p_gap, axis)
    
        # In a solid region, a line typically intersects 2 faces (top and bottom).
        # In a through-hole region, it also intersects the cylindrical wall faces, so count should be >2.
        assert len(faces_left) > 2, f"Left hole check: expected >2 intersected faces along Z, got {len(faces_left)}"
        assert len(faces_right) > 2, f"Right hole check: expected >2 intersected faces along Z, got {len(faces_right)}"
        assert len(faces_gap) == 2, f"Gap check: expected 2 intersected faces along Z (no hole), got {len(faces_gap)}"
    
        # Volume sanity: removed volume should be close to two *nominal* rectangular holes (unrounded),
        # and must be <= that (since rounding reduces hole area).
        outer_vol = L * W * depth
        actual_vol = solid.Volume()
        removed = outer_vol - actual_vol
    
        nominal_rect_hole_vol = hole_L * hole_W * depth
        # Bounds: removed should be between 0.7x and 1.0x of 2 nominal rectangular holes (generous lower bound)
        # and definitely <= 2 nominal rectangular holes.
        assert removed > 2.0 * nominal_rect_hole_vol * 0.7, (
            f"Removed volume too small: expected > {2.0*nominal_rect_hole_vol*0.7}, got {removed}"
        )
        assert removed <= 2.0 * nominal_rect_hole_vol * 1.001, (
            f"Removed volume too large: expected <= {2.0*nominal_rect_hole_vol}, got {removed}"
        )
    
        # Symmetry: COM near origin in X,Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997878/gpt_generated.stl')
