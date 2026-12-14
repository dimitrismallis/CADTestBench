import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        R = 5.0                 # bulb radius
        bulb_h = 3.0            # bulb extrude height
        stem_len = 80.0         # long rectangle length (along +Y)
        stem_w = 4.0            # rectangle width (along X)
        stem_h = 2.5            # slightly less than bulb_h
        TOL = 1e-2
    
        # --- Step 1: Bulb (small circle extruded slightly) ---
        result = cq.Workplane("XY").circle(R).extrude(bulb_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_x1, exp_y1, exp_z1 = (2 * R), (2 * R), bulb_h
        exp_vol1 = math.pi * (R ** 2) * bulb_h
        print("[Step 1 - Bulb] BoundingBox (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} | "
              f"expected {exp_x1:.3f}, {exp_y1:.3f}, {exp_z1:.3f}")
        print(f"[Step 1 - Bulb] Volume: {s1.Volume():.3f} | expected ~{exp_vol1:.3f}")
        print(f"[Step 1 - Bulb] Faces: {result.faces().size()} | (cylinder typically 3 faces)")
        print("[Step 1 - Bulb] "
              f"{'PASS' if abs(bb1.xlen-exp_x1)<TOL and abs(bb1.ylen-exp_y1)<TOL and abs(bb1.zlen-exp_z1)<TOL else 'MISMATCH: bulb dimensions'}")
    
        # --- Step 2: Stem (very long rectangle from top edge of circle, extruded slightly less) ---
        # Create a rectangle on the bulb's top face, shifted so its *bottom* edge is tangent to the circle at y=+R.
        # Rect centered at (0, R + stem_len/2) so its bottom edge is at y=R.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, R + stem_len / 2.0)
            .rect(stem_w, stem_len)
            .extrude(stem_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        # Expected overall envelope:
        # X: max of bulb diameter vs stem width => 2R
        exp_x2 = max(2 * R, stem_w)
        # Y: from -R to (R + stem_len) => stem_len + 2R
        exp_y2 = stem_len + 2 * R
        # Z: bulb from 0..bulb_h; stem from bulb_h..bulb_h+stem_h => total bulb_h+stem_h
        exp_z2 = bulb_h + stem_h
    
        print("[Step 2 - Stem union] BoundingBox (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} | "
              f"expected {exp_x2:.3f}, {exp_y2:.3f}, {exp_z2:.3f}")
        print(f"[Step 2 - Stem union] Volume: {s2.Volume():.3f} | (should be > bulb volume)")
        print(f"[Step 2 - Stem union] Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Stem union] Cylindrical faces: {cyl_faces} | expected 1 (bulb side)")
        print(f"[Step 2 - Stem union] Planar faces: {plane_faces} | expected >= 6")
        print("[Step 2 - Stem union] "
              f"{'PASS' if abs(bb2.xlen-exp_x2)<TOL and abs(bb2.ylen-exp_y2)<TOL and abs(bb2.zlen-exp_z2)<TOL else 'MISMATCH: overall dimensions'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - exp_x2) < TOL, f"Overall X expected {exp_x2}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y2) < TOL, f"Overall Y expected {exp_y2}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z2) < TOL, f"Overall Z expected {exp_z2}, got {bb.zlen}"
    
        # Location checks: should start at y=-R and end at y=R+stem_len
        assert abs(bb.ymin - (-R)) < TOL, f"ymin expected {-R}, got {bb.ymin}"
        assert abs(bb.ymax - (R + stem_len)) < TOL, f"ymax expected {R + stem_len}, got {bb.ymax}"
    
        # Feature checks: bulb side should remain as a cylindrical face
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 1, f"Expected 1 cylindrical face (bulb side), got {cyl_count}"
    
        # Volume sanity: should be roughly bulb + stem minus overlap (overlap exists because stem sits on top face)
        bulb_vol = math.pi * (R ** 2) * bulb_h
        stem_vol = stem_w * stem_len * stem_h
        vol = solid.Volume()
        # Upper bound (no subtraction) and lower bound (arbitrary but must exceed bulb alone + most of stem)
        assert vol <= (bulb_vol + stem_vol) + 1e-6, (
            f"Volume too large; expected <= bulb+stem ({bulb_vol+stem_vol}), got {vol}"
        )
        assert vol > bulb_vol + 0.5 * stem_vol, (
            f"Volume too small; expected > bulb + 0.5*stem ({bulb_vol + 0.5*stem_vol}), got {vol}"
        )
    
        # Basic face expectations: should have at least one top and one bottom planar face
        assert result.faces(">Z").size() >= 1, f"Expected at least 1 top face, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() >= 1, f"Expected at least 1 bottom face, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520699/gpt_generated.stl')
