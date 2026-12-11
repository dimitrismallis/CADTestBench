import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _bb(shape):
        return shape.BoundingBox()
    
    def _overlap_area_two_circles(r, d):
        if d <= 0:
            return math.pi * r * r
        if d >= 2 * r:
            return 0.0
        return 2 * r * r * math.acos(d / (2 * r)) - 0.5 * d * math.sqrt(max(0.0, 4 * r * r - d * d))
    
    def create_cad() -> cq.Workplane:
        R_outer = 0.489821
        R_inner = 0.319623
        dx = 0.260308
        h = 0.006808
    
        # symmetric centers
        x1 = -dx / 2.0
        x2 =  dx / 2.0
    
        expected_xlen = dx + 2 * R_outer
        expected_ylen = 2 * R_outer
        expected_zlen = h
    
        # --- Step 1: Create outer solid = union of two cylinders (extruded circles) ---
        cyl1 = cq.Workplane("XY").center(x1, 0).circle(R_outer).extrude(h)
        cyl2 = cq.Workplane("XY").center(x2, 0).circle(R_outer).extrude(h)
        outer = cyl1.union(cyl2)
    
        # --- Debug: Step 1 ---
        s1 = outer.val()
        bb1 = _bb(s1)
        print(f"[Step 1 - Outer union solid] BoundingBox xlen={bb1.xlen:.6f} (exp {expected_xlen:.6f}), "
              f"ylen={bb1.ylen:.6f} (exp {expected_ylen:.6f}), zlen={bb1.zlen:.6f} (exp {expected_zlen:.6f})")
        print(f"[Step 1 - Outer union solid] Volume={s1.Volume():.12f}")
        print(f"[Step 1 - Outer union solid] Faces={outer.faces().size()}  CylFaces={outer.faces('%Cylinder').size()}")
        print(f"[Step 1 - Outer union solid] "
              f"{'PASS' if abs(bb1.xlen-expected_xlen)<1e-6 and abs(bb1.ylen-expected_ylen)<1e-6 and abs(bb1.zlen-expected_zlen)<1e-9 else 'MISMATCH: outer union bbox'}")
    
        # --- Step 2: Create inner cut solid = union of two cylinders (holes) ---
        hole1 = cq.Workplane("XY").center(x1, 0).circle(R_inner).extrude(h)
        hole2 = cq.Workplane("XY").center(x2, 0).circle(R_inner).extrude(h)
        holes = hole1.union(hole2)
    
        # --- Debug: Step 2 ---
        s2 = holes.val()
        bb2 = _bb(s2)
        print(f"[Step 2 - Hole union solid] BoundingBox xlen={bb2.xlen:.6f} (exp {dx+2*R_inner:.6f}), "
              f"ylen={bb2.ylen:.6f} (exp {2*R_inner:.6f}), zlen={bb2.zlen:.6f} (exp {expected_zlen:.6f})")
        print(f"[Step 2 - Hole union solid] Volume={s2.Volume():.12f}")
        print(f"[Step 2 - Hole union solid] Faces={holes.faces().size()}  CylFaces={holes.faces('%Cylinder').size()}")
        print(f"[Step 2 - Hole union solid] "
              f"{'PASS' if abs(bb2.zlen-expected_zlen)<1e-9 else 'MISMATCH: hole height'}")
    
        # --- Step 3: Cut holes from outer ---
        result = outer.cut(holes)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = _bb(s3)
        print(f"[Step 3 - Final solid after cut] BoundingBox xlen={bb3.xlen:.6f} (exp {expected_xlen:.6f}), "
              f"ylen={bb3.ylen:.6f} (exp {expected_ylen:.6f}), zlen={bb3.zlen:.6f} (exp {expected_zlen:.6f})")
        print(f"[Step 3 - Final solid after cut] Volume={s3.Volume():.12f}")
        print(f"[Step 3 - Final solid after cut] Faces={result.faces().size()}  CylFaces={result.faces('%Cylinder').size()}")
        print(f"[Step 3 - Final solid after cut] "
              f"{'PASS' if abs(bb3.zlen-expected_zlen)<1e-9 else 'MISMATCH: final height'}")
    
        # --- Final object verification ---
        TOL = 5e-6
        solid = result.val()
        bbF = solid.BoundingBox()
    
        assert abs(bbF.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bbF.xlen}"
        assert abs(bbF.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bbF.ylen}"
        assert abs(bbF.zlen - expected_zlen) < 5e-9, f"Overall Z length: expected {expected_zlen}, got {bbF.zlen}"
    
        # Centered about origin by symmetric placement
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < 1e-6 and abs(cbb.y) < 1e-6, f"CenterOfBoundBox XY: expected (0,0), got ({cbb.x},{cbb.y})"
    
        # top and bottom faces exist uniquely
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Expect cylindrical faces for outer perimeter and inner holes
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 3, f"Cylindrical faces: expected >=3 (outer boundary + hole walls), got {cyl_count}"
    
        # Volume sanity check via analytical 2D areas * height
        outer_union_area = 2 * math.pi * (R_outer ** 2) - _overlap_area_two_circles(R_outer, dx)
        inner_union_area = 2 * math.pi * (R_inner ** 2) - _overlap_area_two_circles(R_inner, dx)
        expected_area = outer_union_area - inner_union_area
        expected_vol = expected_area * h
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / (expected_vol if expected_vol != 0 else 1.0)
        assert rel_err < 0.05, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00996457/gpt_generated.stl')
