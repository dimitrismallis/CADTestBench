import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 120.0   # page length in X
        W = 80.0    # page width in Y
        T = 3.0     # page thickness in Z (small)
        hole_d = 6.0
        hole_r = hole_d / 2.0
    
        # Hole placement
        left_margin = 12.0
        top_margin = 12.0
        bottom_margin = 12.0
    
        x_hole = -L/2 + left_margin
        y_top =  W/2 - top_margin
        y_bot = -W/2 + bottom_margin
    
        # --- Step 1: Base "page" rectangular prism (sketch rectangle then extrude) ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * T
        print("[Step 1 - Base page] BoundingBox (mm): "
              f"x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} | expected {L:.2f}, {W:.2f}, {T:.2f}")
        print(f"[Step 1 - Base page] Volume (mm^3): {vol:.2f} | expected {expected_vol:.2f}")
        print(f"[Step 1 - Base page] Faces: {result.faces().size()} | expected 6")
        print("[Step 1 - Base page] " +
              ("PASS" if (abs(bb.xlen-L) < 1e-3 and abs(bb.ylen-W) < 1e-3 and abs(bb.zlen-T) < 1e-3) else "MISMATCH: base dims"))
    
        # --- Step 2: Add two through-holes on the left side (near top and bottom) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_hole, y_top), (x_hole, y_bot)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        expected_hole_vol = 2 * (math.pi * (hole_r ** 2) * T)
        expected_vol2 = expected_vol - expected_hole_vol
        print("[Step 2 - Two holes] BoundingBox (mm): "
              f"x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} | expected unchanged {L:.2f}, {W:.2f}, {T:.2f}")
        print(f"[Step 2 - Two holes] Volume (mm^3): {vol2:.2f} | expected ~{expected_vol2:.2f} (base - 2 holes)")
        print(f"[Step 2 - Two holes] Cylindrical faces: {cyl_faces} | expected 2 (one per hole)")
        print("[Step 2 - Two holes] " +
              ("PASS" if (abs(bb2.xlen-L) < 1e-3 and abs(bb2.ylen-W) < 1e-3 and abs(bb2.zlen-T) < 1e-3 and cyl_faces == 2)
               else "MISMATCH: dims and/or cylindrical faces"))
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bbF = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bbF.xlen - L) < TOL, f"Overall X length: expected {L}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bbF.zlen}"
    
        # Bounding box symmetry and Z extents (extrude goes from z=0 to z=T)
        assert abs(bbF.xmin + bbF.xmax) < 1e-6, f"X symmetry: expected xmin=-xmax, got xmin={bbF.xmin}, xmax={bbF.xmax}"
        assert abs(bbF.ymin + bbF.ymax) < 1e-6, f"Y symmetry: expected ymin=-ymax, got ymin={bbF.ymin}, ymax={bbF.ymax}"
        assert abs(bbF.zmin - 0.0) < TOL, f"Z min: expected 0, got {bbF.zmin}"
        assert abs(bbF.zmax - T) < TOL, f"Z max: expected {T}, got {bbF.zmax}"
    
        # Face sanity
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Two holes -> two cylindrical faces
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (two through-holes), got {result.faces('%Cylinder').size()}"
        )
    
        # Circular edge rims: 2 on top face, 2 on bottom face
        top_circles = result.faces(">Z").edges("%Circle").size()
        bot_circles = result.faces("<Z").edges("%Circle").size()
        assert top_circles == 2, f"Top face circular edges: expected 2 (two hole rims), got {top_circles}"
        assert bot_circles == 2, f"Bottom face circular edges: expected 2 (two hole rims), got {bot_circles}"
    
        # Volume check
        volF = solid.Volume()
        expected_volF = expected_vol - 2 * (math.pi * (hole_r ** 2) * T)
        rel_err = abs(volF - expected_volF) / expected_volF
        assert rel_err < 0.02, f"Volume: expected ~{expected_volF:.2f}, got {volF:.2f} (rel err {rel_err:.3%})"
    
        # Hole void check: points on the hole axes should not be inside the solid
        for (xh, yh, label) in [(x_hole, y_top, "top hole"), (x_hole, y_bot, "bottom hole")]:
            assert not solid.isInside((xh, yh, T/2), tolerance=1e-6), (
                f"{label}: expected point at hole center to be outside solid (void), but isInside() returned True"
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670454/gpt_generated.stl')
