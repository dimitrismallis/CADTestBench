import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (mm)
        # -----------------------------
        stem_w = 20.0          # width (X) of the vertical rectangle
        stem_h = 120.0         # length (Y) of the vertical rectangle
        cap_w = stem_w         # same width as stem
        cap_h = stem_h / 4.0   # around 1/4 of stem length
        thickness = 6.0        # small extrusion thickness (+Z)
        cap_center_y = stem_h/2.0 - cap_h/2.0 - 10.0  # closer to top
        skew_angle_deg = 12.0  # "skew" the cap in-plane
        TOL = 1e-2
    
        # -----------------------------
        # Step 1: Extrude the long vertical rectangle (stem)
        # -----------------------------
        result = (
            cq.Workplane("XY")
            .rect(stem_w, stem_h)
            .extrude(thickness)
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = stem_w * stem_h * thickness
        print("[Step 1 - Stem] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} "
              f"(expected ~{stem_w:.2f}, {stem_h:.2f}, {thickness:.2f})")
        print(f"[Step 1 - Stem] Volume: {s1.Volume():.2f} (expected ~{expected_vol1:.2f})")
        print(f"[Step 1 - Stem] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Stem] " +
              ("PASS" if (abs(bb1.xlen-stem_w) < TOL and abs(bb1.ylen-stem_h) < TOL and abs(bb1.zlen-thickness) < TOL)
               else "MISMATCH: stem dimensions not as expected"))
    
        # -----------------------------
        # Step 2: Add the horizontal rectangle (cap), connected near the top, skewed
        # -----------------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cap_center_y)              # move toward the top in +Y
            .transformed(rotate=cq.Vector(0, 0, skew_angle_deg))
            .rect(cap_w, cap_h)
            .extrude(thickness, combine=True)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_z2 = 2.0 * thickness
        print("[Step 2 - Add skewed cap] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} "
              f"(expected z ~{expected_z2:.2f}; x should grow vs stem if skew != 0)")
        print(f"[Step 2 - Add skewed cap] Volume: {s2.Volume():.2f}")
        print(f"[Step 2 - Add skewed cap] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 2 - Add skewed cap] Faces: {result.faces().size()} (informational)")
        print("[Step 2 - Add skewed cap] " +
              ("PASS" if abs(bb2.zlen-expected_z2) < TOL and result.solids().size() == 1
               else "MISMATCH: thickness stacking and/or solid count unexpected"))
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # 1) Must be a single solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        # 2) Thickness stacking: stem (thickness) + cap extruded from top face (another thickness)
        assert abs(bb.zlen - 2.0 * thickness) < TOL, f"Expected overall Z size {2.0*thickness}, got {bb.zlen}"
    
        # 3) Overall Y should cover at least the stem height (cap placed near top should not reduce it)
        assert bb.ylen >= stem_h - TOL, f"Expected overall Y >= {stem_h}, got {bb.ylen}"
    
        # 4) Ensure prismatic-only: no cylindrical faces
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        # 5) Verify the cap exists and is skewed in a measurable way:
        # With skew_angle != 0, the cap's rotated rectangle increases overall X span beyond stem_w.
        # (If skew_angle were 0, overall X would remain stem_w because cap_w == stem_w.)
        assert abs(skew_angle_deg) > 1e-6, f"Skew angle must be non-zero to be 'skewed'; got {skew_angle_deg}"
        assert bb.xlen > stem_w + 0.5, f"Expected overall X to be noticeably > stem_w ({stem_w}) due to skewed cap; got {bb.xlen}"
    
        # 6) Volume sanity: should be between stem volume and stem+cap volume (cap overlaps stem in XY)
        stem_vol = stem_w * stem_h * thickness
        cap_vol = cap_w * cap_h * thickness
        v = solid.Volume()
        lower = stem_vol + 0.2 * cap_vol
        upper = stem_vol + cap_vol
        assert lower <= v <= upper + 1e-6, (
            f"Volume out of expected bounds: got {v:.2f}, expected between {lower:.2f} and {upper:.2f}"
        )
    
        # 7) Face-count sanity: more than a simple box (stem alone has 6); adding cap should increase faces
        face_cnt = final.faces().size()
        assert face_cnt > 6, f"Expected >6 faces after adding cap, got {face_cnt}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998300/gpt_generated.stl')
