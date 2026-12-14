import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        s = 0.32592
        h = 0.023387
        TOL = 1e-6
    
        # --- Step 1: Square wire + face ---
        sq_wp = (
            cq.Workplane("XY")
            .moveTo(-s/2, -s/2)
            .lineTo( s/2, -s/2)
            .lineTo( s/2,  s/2)
            .lineTo(-s/2,  s/2)
            .close()
        )
        sq_wire = sq_wp.val()
        sq_face = cq.Face.makeFromWires(sq_wire)
    
        # --- Debug: Step 1 ---
        bb1 = sq_face.BoundingBox()
        area1 = sq_face.Area()
        expected_sq_area = s * s
        print(f"[Step 1 - Square face] BoundingBox: xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Square face] Expected: xlen={s:.6f}, ylen={s:.6f}, zlen=0")
        print(f"[Step 1 - Square face] Area: {area1:.12f} (expected: {expected_sq_area:.12f})")
        print(f"[Step 1 - Square face] Wire edges: {sq_wp.edges().size()} (expected: 4)")
        ok1 = abs(bb1.xlen - s) < 1e-6 and abs(bb1.ylen - s) < 1e-6 and abs(area1 - expected_sq_area) / expected_sq_area < 1e-8
        print(f"[Step 1 - Square face] {'PASS' if ok1 else 'MISMATCH: square wrong'}")
    
        # --- Step 2: Triangle wire + face (right angle at top-left corner of square) ---
        tri_wp = (
            cq.Workplane("XY")
            .moveTo(-s/2,  s/2)     # A
            .lineTo( s/2,  s/2)     # B (along square top edge, length s)
            .lineTo(-s/2,  3*s/2)   # C (vertical leg up from A, length s)
            .close()
        )
        tri_wire = tri_wp.val()
        tri_face = cq.Face.makeFromWires(tri_wire)
    
        # --- Debug: Step 2 ---
        bb2 = tri_face.BoundingBox()
        area2 = tri_face.Area()
        expected_tri_area = 0.5 * s * s
        print(f"[Step 2 - Triangle face] BoundingBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Triangle face] Expected: xlen={s:.6f}, ylen={s:.6f}, zlen=0")
        print(f"[Step 2 - Triangle face] Area: {area2:.12f} (expected: {expected_tri_area:.12f})")
        print(f"[Step 2 - Triangle face] Wire edges: {tri_wp.edges().size()} (expected: 3)")
        ok2 = abs(bb2.xlen - s) < 1e-6 and abs(bb2.ylen - s) < 1e-6 and abs(area2 - expected_tri_area) / expected_tri_area < 1e-8
        print(f"[Step 2 - Triangle face] {'PASS' if ok2 else 'MISMATCH: triangle wrong'}")
    
        # --- Step 3: Extrude both faces and union ---
        sq_solid = cq.Workplane("XY").add(sq_face).extrude(h)
        tri_solid = cq.Workplane("XY").add(tri_face).extrude(h)
        result = sq_solid.union(tri_solid)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb3 = solid.BoundingBox()
        vol3 = solid.Volume()
        expected_area_total = expected_sq_area + expected_tri_area
        expected_vol_total = expected_area_total * h
        print(f"[Step 3 - Union solid] BoundingBox: xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        print(f"[Step 3 - Union solid] Expected BB: xlen={s:.6f}, ylen={2*s:.6f}, zlen={h:.6f}")
        print(f"[Step 3 - Union solid] Volume: {vol3:.12f} (expected: {expected_vol_total:.12f})")
        print(f"[Step 3 - Union solid] Faces: {result.faces().size()} (note: may vary with coplanar merges)")
        ok3 = (abs(bb3.xlen - s) < 1e-6 and abs(bb3.ylen - 2*s) < 1e-6 and abs(bb3.zlen - h) < 1e-6 and abs(vol3-expected_vol_total)/expected_vol_total < 1e-6)
        print(f"[Step 3 - Union solid] {'PASS' if ok3 else 'MISMATCH: union result wrong'}")
    
        # --- Final object verification ---
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - s) < 1e-6, f"X size: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - 2*s) < 1e-6, f"Y size: expected {2*s}, got {bb.ylen}"
        assert abs(bb.zlen - h) < 1e-6, f"Thickness: expected {h}, got {bb.zlen}"
    
        assert abs(bb.xmin + s/2) < 1e-6 and abs(bb.xmax - s/2) < 1e-6, (
            f"X min/max: expected {-s/2},{s/2} got {bb.xmin},{bb.xmax}"
        )
        assert abs(bb.ymin + s/2) < 1e-6 and abs(bb.ymax - 3*s/2) < 1e-6, (
            f"Y min/max: expected {-s/2},{3*s/2} got {bb.ymin},{bb.ymax}"
        )
    
        vol = result.val().Volume()
        assert abs(vol - expected_vol_total) / expected_vol_total < 1e-6, (
            f"Volume: expected {expected_vol_total}, got {vol}"
        )
    
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672359/gpt_generated.stl')
