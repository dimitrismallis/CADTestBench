import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _bb_info(obj):
        bb = obj.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (mm)
        # -------------------------
        main_w = 60.0   # X length (longer edge)
        main_h = 30.0   # Y length (shorter edge)
    
        tab_w = 14.0    # X length of each side tab
        tab_h = 12.0    # Y length of each side tab
    
        thickness = 10.0
        hole_d = 24.0   # large hole diameter
    
        TOL = 1e-2
    
        expected_x = main_w + 2 * tab_w
        expected_y = max(main_h, tab_h)
    
        # -------------------------
        # Step 1: Create main rectangle solid by extruding a 2D rectangle
        # -------------------------
        main = cq.Workplane("XY").rect(main_w, main_h).extrude(thickness)
    
        # --- Debug: Step 1 ---
        sh = main.val()
        bb, lens, ext = _bb_info(sh)
        exp_vol1 = main_w * main_h * thickness
        print(f"[Step 1 - Main solid] BB lens: x={lens[0]:.2f}, y={lens[1]:.2f}, z={lens[2]:.2f} (expected: {main_w:.2f}, {main_h:.2f}, {thickness:.2f})")
        print(f"[Step 1 - Main solid] Volume: {sh.Volume():.2f} (expected: {exp_vol1:.2f})")
        print(f"[Step 1 - Main solid] Faces: {main.faces().size()} (expected: 6)")
        print(f"[Step 1 - Main solid] PASS? {'PASS' if abs(lens[0]-main_w)<TOL and abs(lens[1]-main_h)<TOL and abs(lens[2]-thickness)<TOL else 'MISMATCH'}")
    
        # -------------------------
        # Step 2: Create left and right tab solids and union them to form puzzle outline
        # -------------------------
        left_center_x = -(main_w/2 + tab_w/2)
        right_center_x = (main_w/2 + tab_w/2)
    
        left_tab = cq.Workplane("XY").center(left_center_x, 0).rect(tab_w, tab_h).extrude(thickness)
        right_tab = cq.Workplane("XY").center(right_center_x, 0).rect(tab_w, tab_h).extrude(thickness)
    
        combined = main.union(left_tab).union(right_tab)
    
        # --- Debug: Step 2 ---
        sh = combined.val()
        bb, lens, ext = _bb_info(sh)
        exp_vol2 = (main_w * main_h + 2 * tab_w * tab_h) * thickness
        print(f"[Step 2 - Union tabs] BB lens: x={lens[0]:.2f}, y={lens[1]:.2f}, z={lens[2]:.2f} (expected: {expected_x:.2f}, {expected_y:.2f}, {thickness:.2f})")
        print(f"[Step 2 - Union tabs] Volume: {sh.Volume():.2f} (expected: {exp_vol2:.2f})")
        print(f"[Step 2 - Union tabs] Solids count: {combined.solids().size()} (expected: 1 after union)")
        print(f"[Step 2 - Union tabs] PASS BB? {'PASS' if abs(lens[0]-expected_x)<TOL and abs(lens[1]-expected_y)<TOL and abs(lens[2]-thickness)<TOL else 'MISMATCH'}")
    
        # -------------------------
        # Step 3: Cut a centered circular through-hole
        # -------------------------
        result = combined.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 3 ---
        sh = result.val()
        bb, lens, ext = _bb_info(sh)
        hole_r = hole_d / 2.0
        exp_vol3 = exp_vol2 - math.pi * (hole_r ** 2) * thickness
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] BB lens: x={lens[0]:.2f}, y={lens[1]:.2f}, z={lens[2]:.2f} (expected unchanged: {expected_x:.2f}, {expected_y:.2f}, {thickness:.2f})")
        print(f"[Step 3 - Hole] Volume: {sh.Volume():.2f} (expected approx: {exp_vol3:.2f})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 3 - Hole] PASS cyl? {'PASS' if cyl_faces==1 else 'MISMATCH'}")
    
        # -------------------------
        # Final object verification
        # -------------------------
        final = result
        solid_shape = final.val()
        bb = solid_shape.BoundingBox()
    
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Expected 1 cylindrical face (one through-hole), got {cyl_faces}"
    
        actual_vol = solid_shape.Volume()
        rel_err = abs(actual_vol - exp_vol3) / exp_vol3
        assert rel_err < 0.03, f"Volume mismatch: expected ~{exp_vol3:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        com = cq.Shape.centerOfMass(solid_shape)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Center of mass XY not centered: expected (0,0), got ({com.x},{com.y})"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997071/gpt_generated.stl')
