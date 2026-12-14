import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R = 25.0          # circle radius
        H = 20.0          # extrusion height
        cut_depth = 8.0   # trapezium height in Y
        top_width = 10.0  # trapezium top width (at y=+R)
        bot_width = 16.0  # trapezium bottom width (at y=+R-cut_depth)
    
        TOL = 1e-2
    
        # Trapezium definition (2D on XY)
        y_top = R
        y_bot = R - cut_depth
        trap_pts = [
            (-top_width/2.0, y_top),
            ( top_width/2.0, y_top),
            ( bot_width/2.0, y_bot),
            (-bot_width/2.0, y_bot),
        ]
        trap_area = (top_width + bot_width) * 0.5 * cut_depth  # full trapezium area (some lies outside circle)
    
        # --- Step 1: Create the base cylinder by extruding a circle ---
        base = cq.Workplane("XY").circle(R).extrude(H)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = math.pi * R * R * H
        print("[Step 1 - Base cylinder (extruded circle)]")
        print(f"  BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected {2*R:.2f}, {2*R:.2f}, {H:.2f})")
        print(f"  Extents: xmin={bb1.xmin:.2f}, xmax={bb1.xmax:.2f}, ymin={bb1.ymin:.2f}, ymax={bb1.ymax:.2f}, zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f}")
        print(f"  Volume: {vol1:.2f} (expected ~{expected_vol1:.2f})")
        print(f"  Faces: {base.faces().size()} (expected: 3 for a cylinder)")
        print(f"  Cylindrical faces: {base.faces('%Cylinder').size()} (expected: 1)")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb1.xlen-2*R)<0.2 and abs(bb1.ylen-2*R)<0.2 and abs(bb1.zlen-H)<0.05 else 'MISMATCH'}")
    
        # --- Step 2: Create trapezium prism positioned at the top of the circle ---
        trap_prism = cq.Workplane("XY").polyline(trap_pts).close().extrude(H)
    
        # --- Debug: Step 2 ---
        bb2 = trap_prism.val().BoundingBox()
        vol2 = trap_prism.val().Volume()
        expected_vol2 = trap_area * H
        print("[Step 2 - Trapezium cut tool (extruded prism)]")
        print(f"  BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected ~{bot_width:.2f} in X, ~{cut_depth:.2f} in Y, {H:.2f} in Z)")
        print(f"  Y extents: ymin={bb2.ymin:.2f}, ymax={bb2.ymax:.2f} (expected {y_bot:.2f}, {y_top:.2f})")
        print(f"  Volume: {vol2:.2f} (expected ~{expected_vol2:.2f})")
        print(f"  Faces: {trap_prism.faces().size()} (expected: 6 for a prism)")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb2.zlen-H)<0.05 and abs(bb2.ymax-y_top)<0.05 and abs(bb2.ymin-y_bot)<0.05 else 'MISMATCH'}")
    
        # --- Step 3: Cut the trapezium out of the cylinder ---
        result = base.cut(trap_prism)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        removed_vol = vol1 - vol3
        print("[Step 3 - Final solid (cylinder minus trapezium prism)]")
        print(f"  BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"  Extents: xmin={bb3.xmin:.2f}, xmax={bb3.xmax:.2f}, ymin={bb3.ymin:.2f}, ymax={bb3.ymax:.2f}, zmin={bb3.zmin:.2f}, zmax={bb3.zmax:.2f}")
        print(f"  Volume: {vol3:.2f}")
        print(f"  Removed volume (base - final): {removed_vol:.2f} (must be >0 and < trapezium prism volume {vol2:.2f})")
        print(f"  Faces: {result.faces().size()} (expected: >3 due to cutout)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1 outer cylindrical face)")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb3.xlen-2*R)<0.2 and abs(bb3.zlen-H)<0.05 and result.faces('%Cylinder').size()==1 and removed_vol>0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # X remains full diameter since cut is at the top in +Y
        assert abs(bb.xlen - 2*R) < 0.2, f"Overall X size: expected ~{2*R}, got {bb.xlen}"
    
        # Y shrinks because we removed the extreme +Y point; bottom should remain at -R.
        assert abs(bb.ymin - (-R)) < 0.2, f"Y min: expected ~{-R}, got {bb.ymin}"
        assert bb.ymax < R - 1e-3, f"Y max: expected < {R} after cut, got {bb.ymax}"
        assert bb.ylen < 2*R - 1e-3, f"Overall Y size: expected < {2*R} after cut, got {bb.ylen}"
        # But it should not shrink by more than the cut depth (rough bound)
        assert bb.ylen > 2*R - cut_depth - 0.5, f"Overall Y size: expected > {2*R-cut_depth} (approx bound), got {bb.ylen}"
    
        # Z should remain H, extruded from z=0 to z=H
        assert abs(bb.zlen - H) < 0.02, f"Overall Z size: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 0.02, f"Z min: expected ~0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < 0.02, f"Z max: expected ~{H}, got {bb.zmax}"
    
        # Cylindrical face count: outer wall remains
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer wall), got {cyl_faces}"
    
        # Volume bounds: removed volume equals intersection(trapezium, circle)*H, so it's <= trapezium_prism volume.
        base_vol = math.pi * R * R * H
        final_vol = solid.Volume()
        removed = base_vol - final_vol
        trap_prism_vol = trap_area * H
        assert removed > 0, f"Removed volume: expected >0, got {removed}"
        assert removed < trap_prism_vol + 1e-6, f"Removed volume: expected <={trap_prism_vol}, got {removed}"
    
        # Should have more faces than a plain cylinder (3)
        assert final.faces().size() > 3, f"Face count: expected >3 due to cutout, got {final.faces().size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681831/gpt_generated.stl')
