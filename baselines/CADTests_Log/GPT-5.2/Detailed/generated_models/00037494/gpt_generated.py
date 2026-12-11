import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units as given in prompt (CadQuery default unit is mm, but we treat these as abstract units)
        outer_side = 0.23077
        inside_padding = 0.023077
        inner_side = outer_side - 2 * inside_padding  # 0.184616 (prompt rounds to 0.18462)
        length_y = 0.75
    
        TOL = 1e-4  # tolerance for small numbers
    
        # --- Step 1: Outer square sketch in XZ plane, extrude 0.75 along the Y-axis ---
        # Note: In CadQuery, extrude(distance) goes along the workplane normal.
        # For "XZ" plane, the normal is +/-Y; here it results in Y spanning [-length_y, 0].
        result = cq.Workplane("XZ").rect(outer_side, outer_side).extrude(length_y)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = outer_side * outer_side * length_y
        print("[Step 1 - Outer prism] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected (~{outer_side:.6f}, ~{length_y:.6f}, ~{outer_side:.6f})")
        print(f"[Step 1 - Outer prism] BoundingBox mins/maxs: "
              f"x=({bb1.xmin:.6f},{bb1.xmax:.6f}) "
              f"y=({bb1.ymin:.6f},{bb1.ymax:.6f}) "
              f"z=({bb1.zmin:.6f},{bb1.zmax:.6f}) "
              f"(note: Y expected to span ~[-{length_y:.6f}, 0.0])")
        print(f"[Step 1 - Outer prism] Volume: {vol1:.9f} expected {expected_vol1:.9f}")
        print(f"[Step 1 - Outer prism] Faces: {result.faces().size()} expected 6")
        ok_step1 = (abs(bb1.xlen - outer_side) < TOL and
                    abs(bb1.zlen - outer_side) < TOL and
                    abs(bb1.ylen - length_y) < TOL and
                    abs(vol1 - expected_vol1) / expected_vol1 < 1e-3 and
                    result.faces().size() == 6)
        print(f"[Step 1 - Outer prism] {'PASS' if ok_step1 else 'MISMATCH: outer prism not as expected'}")
    
        # --- Step 2: Inner square cut (same center) extruded negatively along Y by 0.75 ---
        # Use the face at max Y (which is y=0) and cut backwards (-Y) through the full length.
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(inner_side, inner_side)
            .cutBlind(-length_y)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = (outer_side * outer_side - inner_side * inner_side) * length_y
        print("[Step 2 - Inner cut] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"expected unchanged (~{outer_side:.6f}, ~{length_y:.6f}, ~{outer_side:.6f})")
        print(f"[Step 2 - Inner cut] BoundingBox mins/maxs: "
              f"y=({bb2.ymin:.6f},{bb2.ymax:.6f}) expected ~[-{length_y:.6f}, 0.0]")
        print(f"[Step 2 - Inner cut] Volume: {vol2:.9f} expected {expected_vol2:.9f}")
        print(f"[Step 2 - Inner cut] Faces total: {result.faces().size()} (should be > 6 due to inner faces)")
        print(f"[Step 2 - Inner cut] Planar faces: {result.faces('%Plane').size()} (tube is all planar)")
        print(f"[Step 2 - Inner cut] Cylindrical faces: {result.faces('%Cylinder').size()} expected 0")
        ok_step2 = (abs(bb2.xlen - outer_side) < TOL and
                    abs(bb2.zlen - outer_side) < TOL and
                    abs(bb2.ylen - length_y) < TOL and
                    abs(vol2 - expected_vol2) / expected_vol2 < 1e-3 and
                    result.faces("%Cylinder").size() == 0 and
                    result.faces().size() > 6)
        print(f"[Step 2 - Inner cut] {'PASS' if ok_step2 else 'MISMATCH: inner cut not as expected'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_side) < TOL, f"X size: expected {outer_side}, got {bb.xlen}"
        assert abs(bb.zlen - outer_side) < TOL, f"Z size: expected {outer_side}, got {bb.zlen}"
        assert abs(bb.ylen - length_y) < TOL, f"Y size: expected {length_y}, got {bb.ylen}"
    
        # Placement: by observation, Y spans [-length_y, 0], so center Y is -length_y/2
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"Center X: expected ~0, got {cbb.x}"
        assert abs(cbb.z) < TOL, f"Center Z: expected ~0, got {cbb.z}"
        assert abs(cbb.y - (-length_y / 2)) < TOL, f"Center Y: expected {-length_y/2}, got {cbb.y}"
    
        assert abs(bb.ymin - (-length_y)) < TOL, f"Y min: expected {-length_y}, got {bb.ymin}"
        assert abs(bb.ymax - 0.0) < TOL, f"Y max: expected 0.0, got {bb.ymax}"
    
        # Volume check: outer minus inner
        expected_vol = (outer_side * outer_side - inner_side * inner_side) * length_y
        assert abs(vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face type checks: all planar, no cylinders
        assert final.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
        )
        assert final.faces("%Plane").size() == final.faces().size(), (
            f"Planar faces should equal total faces for this tube; "
            f"got planar={final.faces('%Plane').size()} total={final.faces().size()}"
        )
    
        # Should be a single solid
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        # Hollow check: a point at the centerline should be inside the void (so NOT inside the solid)
        test_pt = (0.0, -length_y / 2, 0.0)
        assert not solid.isInside(test_pt, tolerance=1e-9), f"Hollow check: point {test_pt} should be in void (not inside solid)"
    
        # And a point in the wall region should be inside the solid
        wall_pt = (outer_side / 2 - 1e-3, -length_y / 2, 0.0)
        assert solid.isInside(wall_pt, tolerance=1e-9), f"Wall check: point {wall_pt} should be inside solid material"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00037494/gpt_generated.stl')
