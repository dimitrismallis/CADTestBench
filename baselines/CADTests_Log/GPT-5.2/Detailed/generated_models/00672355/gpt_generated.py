import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        cyl_d = 0.95
        cyl_r = cyl_d / 2.0
        cyl_h = 0.475
    
        rect_w = 0.76   # ~4/5 diameter
        rect_l = 0.7
        rect_extrude_h = 0.2375  # ~1/2 cylinder height
    
        TOL = 1e-3
    
        # --- Step 1: Base cylinder (Ø0.95 x 0.475) ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (cyl_r ** 2) * cyl_h
        print(f"[Step 1 - Cylinder] BB (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected≈({cyl_d:.6f}, {cyl_d:.6f}, {cyl_h:.6f})")
        print(f"[Step 1 - Cylinder] Volume={s1.Volume():.8f} expected≈{expected_vol1:.8f}")
        print(f"[Step 1 - Cylinder] Faces total={result.faces().size()} expected=3 (top,bottom,side)")
        print(f"[Step 1 - Cylinder] Cylindrical faces={result.faces('%Cylinder').size()} expected=1")
        print(f"[Step 1 - Cylinder] PASS="
              f"{abs(bb1.xlen-cyl_d)<TOL and abs(bb1.ylen-cyl_d)<TOL and abs(bb1.zlen-cyl_h)<TOL and result.faces().size()==3}")
    
        # --- Step 2: Top rectangular boss (0.76 x 0.7) extruded +0.2375 from top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect_w, rect_l)
            .extrude(rect_extrude_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 + (rect_w * rect_l * rect_extrude_h)
        print(f"[Step 2 - Boss] BB (x,y,z)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"expected≈({cyl_d:.6f}, {cyl_d:.6f}, {(cyl_h+rect_extrude_h):.6f})")
        print(f"[Step 2 - Boss] Volume={s2.Volume():.8f} expected≈{expected_vol2:.8f}")
        print(f"[Step 2 - Boss] Faces total={result.faces().size()} expected>=8 (often larger due to face splitting)")
        print(f"[Step 2 - Boss] Planar faces={result.faces('%Plane').size()} expected>=7 (often larger due to face splitting)")
        print(f"[Step 2 - Boss] Cylindrical faces={result.faces('%Cylinder').size()} expected=1")
        print(f"[Step 2 - Boss] PASS="
              f"{abs(bb2.xlen-cyl_d)<TOL and abs(bb2.ylen-cyl_d)<TOL and abs(bb2.zlen-(cyl_h+rect_extrude_h))<TOL}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X length: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y length: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - (cyl_h + rect_extrude_h)) < TOL, (
            f"Overall Z length: expected {cyl_h + rect_extrude_h}, got {bb.zlen}"
        )
        assert abs(bb.zmin - 0.0) < TOL, f"Expected base at z=0, got zmin={bb.zmin}"
        assert abs(bb.zmax - (cyl_h + rect_extrude_h)) < TOL, f"Expected top at z={cyl_h+rect_extrude_h}, got zmax={bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Centering (should be centered about X=0, Y=0)
        c = final.Center()
        assert abs(c.x) < 1e-6, f"Center X: expected ~0, got {c.x}"
        assert abs(c.y) < 1e-6, f"Center Y: expected ~0, got {c.y}"
    
        # Volume check (base cylinder + boss rectangular prism)
        expected_total_vol = math.pi * (cyl_r ** 2) * cyl_h + rect_w * rect_l * rect_extrude_h
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.01, f"Volume: expected {expected_total_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Face-type sanity checks (robust against face splitting)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Expected 1 cylindrical face (outer cylinder), got {cyl_faces}"
    
        # There must be at least:
        # - 1 top planar face at zmax (rectangle top)
        # - 1 bottom planar face at zmin (cylinder bottom)
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces >= 1, f"Expected at least 1 face at zmax, got {top_faces}"
        assert bot_faces >= 1, f"Expected at least 1 face at zmin, got {bot_faces}"
    
        # Verify the very top face area matches the rectangle top (within tolerance)
        top_face = result.faces(">Z").val()
        top_area = top_face.Area()
        expected_top_area = rect_w * rect_l
        assert abs(top_area - expected_top_area) / expected_top_area < 0.01, (
            f"Top face area: expected ~{expected_top_area}, got {top_area}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672355/gpt_generated.stl')
