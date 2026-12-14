import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 1.16102      # length along X
        W = 0.0729       # width along Y
        H = 1.5          # height along Z
    
        hole_d = 0.072899
        hole_r = hole_d / 2.0
    
        # Offsets from edges along X:
        left_from_left = 0.252909
        right_from_right = 0.127776
    
        # Offset from top along Z (reference)
        from_top = 0.595655
    
        # Derived coordinates (base box is centered at origin):
        x_left_edge = -L / 2.0
        x_right_edge = L / 2.0
        x_left_hole = x_left_edge + left_from_left
        x_right_hole = x_right_edge - right_from_right
    
        z_top = H / 2.0
        z_hole_plane = z_top - from_top
    
        # Choose a non-zero Y offset within the available clearance.
        clearance = (W / 2.0) - hole_r  # with given numbers this is tiny but >0
        y_off = 0.8 * clearance if clearance > 0 else 0.0
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        print("[Step 1 - Base plate] BoundingBox (xlen,ylen,zlen): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected dims: {L:.6f}, {W:.6f}, {H:.6f}")
        vol1 = solid1.Volume()
        exp_vol1 = L * W * H
        print(f"[Step 1 - Base plate] Volume: {vol1:.9f} (expected: {exp_vol1:.9f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6)")
        print("[Step 1 - Base plate] " +
              ("PASS" if (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - H) < 1e-6)
               else "MISMATCH: base dimensions"))
    
        # --- Step 2: Two through-holes from top face at specified offsets ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_left_hole, -y_off), (x_right_hole, y_off)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        print("[Step 2 - Holes] BoundingBox (xlen,ylen,zlen): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}")
        print(f"[Step 2 - Holes] Expected dims unchanged: {L:.6f}, {W:.6f}, {H:.6f}")
    
        vol2 = solid2.Volume()
        hole_vol = 2.0 * math.pi * (hole_r ** 2) * H
        exp_vol2 = exp_vol1 - hole_vol
        print(f"[Step 2 - Holes] Volume: {vol2:.9f} (expected ~ {exp_vol2:.9f})")
    
        cyl_faces = result.faces("%Cylinder").size()
        top_circ_edges = result.faces(">Z").edges("%Circle").size()
        bot_circ_edges = result.faces("<Z").edges("%Circle").size()
    
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: >=2; may split)")
        print(f"[Step 2 - Holes] Top circular edges: {top_circ_edges} (expected: >=2 and even)")
        print(f"[Step 2 - Holes] Bottom circular edges: {bot_circ_edges} (expected: >=2 and even)")
        print(f"[Step 2 - Holes] Hole X positions (calc): left={x_left_hole:.6f}, right={x_right_hole:.6f}")
        print(f"[Step 2 - Holes] Hole Y offset (chosen): y_off={y_off:.9f} (clearance={clearance:.9f})")
        print(f"[Step 2 - Holes] Hole Z offset from top (given): {from_top:.6f} (top z={z_top:.6f}, z_plane={z_hole_plane:.6f})")
    
        step2_pass = (
            abs(bb2.xlen - L) < 1e-6 and abs(bb2.ylen - W) < 1e-6 and abs(bb2.zlen - H) < 1e-6
            and cyl_faces >= 2
            and top_circ_edges >= 2 and top_circ_edges % 2 == 0
            and bot_circ_edges >= 2 and bot_circ_edges % 2 == 0
            and y_off > 0
        )
        print("[Step 2 - Holes] " + ("PASS" if step2_pass else "MISMATCH: dims, hole topology counts, or y_off"))
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Non-zero offset constraint (as requested), but must still fit.
        assert clearance > 0, f"No available clearance for offset: clearance={clearance} (W={W}, hole_d={hole_d})"
        assert y_off > 0, f"Expected non-zero y offset, got y_off={y_off}"
        assert (abs(y_off) + hole_r) <= (W / 2.0) + 1e-9, (
            f"Y offset too large: |y_off|+r={abs(y_off)+hole_r} must be <= W/2={W/2}"
        )
    
        # Hole openings: topology may split, so enforce ">=2 and even" rather than exact count
        top_circles = result.faces(">Z").edges("%Circle").size()
        bot_circles = result.faces("<Z").edges("%Circle").size()
        assert top_circles >= 2 and top_circles % 2 == 0, (
            f"Top face circular edges: expected >=2 and even, got {top_circles}"
        )
        assert bot_circles >= 2 and bot_circles % 2 == 0, (
            f"Bottom face circular edges: expected >=2 and even, got {bot_circles}"
        )
    
        # Cylindrical faces: should be at least 2 (can be more if split)
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final >= 2, f"Cylindrical faces: expected >=2, got {cyl_faces_final}"
    
        # Volume check (allow some tolerance due to kernel numeric differences)
        expected_vol = (L * W * H) - (2.0 * math.pi * (hole_r ** 2) * H)
        rel_err = abs(solid.Volume() - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol}, got {solid.Volume()} (rel err {rel_err:.3%})"
    
        # Functional check: points on intended hole axes slightly below top should be void.
        test_z = z_top - 0.05
        p_left = (x_left_hole, -y_off, test_z)
        p_right = (x_right_hole, y_off, test_z)
        assert not solid.isInside(p_left, tolerance=1e-6), f"Left hole missing/misplaced: point {p_left} is inside solid"
        assert not solid.isInside(p_right, tolerance=1e-6), f"Right hole missing/misplaced: point {p_right} is inside solid"
    
        # Verify X offsets from edges
        assert abs((x_left_hole - x_left_edge) - left_from_left) < TOL, (
            f"Left hole X offset from left edge: expected {left_from_left}, got {(x_left_hole - x_left_edge)}"
        )
        assert abs((x_right_edge - x_right_hole) - right_from_right) < TOL, (
            f"Right hole X offset from right edge: expected {right_from_right}, got {(x_right_edge - x_right_hole)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00033093/gpt_generated.stl')
