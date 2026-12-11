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
        # --- Parameters ---
        outer_d = 0.503822
        outer_r = outer_d / 2.0
        height = 0.75
    
        inner_d = 0.426316
        inner_r = inner_d / 2.0
        cavity_depth = 0.710526  # cut down from the top
    
        rod_d = 0.05921
        rod_r = rod_d / 2.0
        rod_len = 0.631579  # along X
        top_margin = 0.049342
        rod_z = height - top_margin
    
        # Tolerances for final asserts
        TOL_DIM = 2e-3
    
        # --- Step 1: Outer cylinder ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol_expected = math.pi * outer_r**2 * height
        print("[Step 1 - Outer cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected≈({outer_d:.6f},{outer_d:.6f},{height:.6f})")
        print(f"  Volume={result.val().Volume():.9f} expected≈{vol_expected:.9f}")
        print(f"  Faces={result.faces().size()} (expected: 3 for a cylinder)")
        print("  " + ("PASS" if (abs(bb.xlen-outer_d) < TOL_DIM and abs(bb.zlen-height) < TOL_DIM) else "MISMATCH: outer dims"))
    
        # --- Step 2: Inner cavity (blind cut from the top) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(inner_r).cutBlind(-cavity_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol_expected2 = vol_expected - (math.pi * inner_r**2 * cavity_depth)
        cyl_faces = result.faces("%Cylinder").size()
        bottom_thk = height - cavity_depth
        faces_on_centerline = result.val().facesIntersectedByLine((0, 0, -1), (0, 0, 1))
        print("[Step 2 - Inner cavity cut]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected unchanged≈({outer_d:.6f},{outer_d:.6f},{height:.6f})")
        print(f"  Volume={result.val().Volume():.9f} expected≈{vol_expected2:.9f}")
        print(f"  Cylindrical faces count={cyl_faces} (expected: 2 => outer wall + inner wall)")
        print(f"  Bottom thickness (expected)={bottom_thk:.6f}")
        print(f"  Faces intersected by center vertical line: {len(faces_on_centerline)} (should be >=2 if bottom present)")
        print("  " + ("PASS" if (abs(bb.zlen-height) < TOL_DIM and cyl_faces >= 2 and bottom_thk > 0) else "MISMATCH: cavity cut"))
    
        # --- Step 3: Horizontal rod along X, union with bucket ---
        # Build on YZ plane so extrude goes along +X by default.
        # Since extrude is not centerable, we translate by -rod_len/2 in X to center it.
        rod = (
            cq.Workplane("YZ")
            .circle(rod_r)
            .extrude(rod_len)                 # along +X
            .translate((-rod_len / 2.0, 0, 0))  # center about X=0
            .translate((0, 0, rod_z))           # lift to desired Z
        )
        result = result.union(rod)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print("[Step 3 - Rod union]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f})")
        print(f"  Expected zlen≈{height:.6f} (rod within height), expected ylen≈{outer_d:.6f}, expected xlen≈{max(outer_d, rod_len):.6f}")
        print(f"  Volume={result.val().Volume():.9f} (should be > Step2 volume)")
        print(f"  Faces total={result.faces().size()} | Cylindrical faces={result.faces('%Cylinder').size()}")
        print("  " + ("PASS" if (bb.xlen > outer_d and abs(bb.zlen-height) < TOL_DIM) else "MISMATCH: rod placement/union"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.zlen - height) < TOL_DIM, f"Overall height: expected {height}, got {bb.zlen}"
        assert abs(bb.ylen - outer_d) < TOL_DIM, f"Overall Y extent: expected {outer_d} (outer diameter), got {bb.ylen}"
        assert abs(bb.xlen - rod_len) < TOL_DIM, f"Overall X extent: expected {rod_len} (rod length), got {bb.xlen}"
    
        # Volume sanity check (rod overlaps bucket walls, so accept a range)
        vol_step2 = vol_expected2
        rod_vol = math.pi * rod_r**2 * rod_len
        vol = solid.Volume()
        assert vol > vol_step2 + 0.3 * rod_vol, f"Volume too small: expected > {vol_step2 + 0.3*rod_vol}, got {vol}"
        assert vol < vol_step2 + 1.05 * rod_vol, f"Volume too large: expected < {vol_step2 + 1.05*rod_vol}, got {vol}"
    
        # Feature presence checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected at least 3 (outer+inner+rod), got {cyl_faces}"
    
        bottom_thk = height - cavity_depth
        assert bottom_thk > 0, f"Bottom thickness must be positive, got {bottom_thk}"
        assert solid.isInside((0, 0, bottom_thk / 2.0), tolerance=1e-6), \
            "Bottom material missing: expected point inside solid near bottom center"
        assert not solid.isInside((0, 0, height - 1e-3), tolerance=1e-6), \
            "Cavity missing: expected point near top center to be hollow"
    
        # Rod placement: points near rod ends at rod_z should be inside
        assert solid.isInside((rod_len/2.0 - 1e-3, 0, rod_z), tolerance=1e-6), \
            "Rod not present near +X end at intended Z"
        assert solid.isInside((-rod_len/2.0 + 1e-3, 0, rod_z), tolerance=1e-6), \
            "Rod not present near -X end at intended Z"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997428/gpt_generated.stl')
