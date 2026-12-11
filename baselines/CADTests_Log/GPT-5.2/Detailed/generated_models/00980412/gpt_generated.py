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
        base_len = 0.037173
        height_len = 0.759401
        thickness = 0.015931
    
        # Inner similar triangle scale factor (0<s<1)
        s = 0.6
        inner_base = base_len * s
        inner_h = height_len * s
    
        # --- Step 1: Build outer and inner triangle wires (2D) ---
        outer_wp = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base_len, 0)
            .lineTo(0, height_len)
            .close()
        )
        inner_wp = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(inner_base, 0)
            .lineTo(0, inner_h)
            .close()
        )
    
        outer_wire = outer_wp.val()
        inner_wire = inner_wp.val()
    
        # --- Debug: Step 1 ---
        bb_outer = outer_wire.BoundingBox()
        bb_inner = inner_wire.BoundingBox()
        print("[Step 1 - Outer/Inner triangle wires]")
        print(f"  Outer BBox xlen={bb_outer.xlen:.6f}, ylen={bb_outer.ylen:.6f}, zlen={bb_outer.zlen:.6f} (expected x={base_len:.6f}, y={height_len:.6f})")
        print(f"  Inner BBox xlen={bb_inner.xlen:.6f}, ylen={bb_inner.ylen:.6f}, zlen={bb_inner.zlen:.6f} (expected x={inner_base:.6f}, y={inner_h:.6f})")
        print(f"  Outer edges={outer_wp.edges().size()} (expected 3), Inner edges={inner_wp.edges().size()} (expected 3)")
        ok1 = (
            abs(bb_outer.xlen - base_len) < 1e-6 and abs(bb_outer.ylen - height_len) < 1e-6
            and abs(bb_inner.xlen - inner_base) < 1e-6 and abs(bb_inner.ylen - inner_h) < 1e-6
        )
        print("  " + ("PASS" if ok1 else "MISMATCH: wire dimensions"))
        print()
    
        # --- Step 2: Create a planar face with an inner hole (hollow triangle) ---
        hollow_face = cq.Face.makeFromWires(outer_wire, [inner_wire])
        face_wp = cq.Workplane("XY").add(hollow_face)
    
        # --- Debug: Step 2 ---
        face_shape = face_wp.val()
        bb2 = face_shape.BoundingBox()
        area2 = face_shape.Area()
        expected_outer_area = 0.5 * base_len * height_len
        expected_inner_area = 0.5 * inner_base * inner_h
        expected_area = expected_outer_area - expected_inner_area
        print("[Step 2 - Hollow triangle face (Face.makeFromWires)]")
        print(f"  Face BBox xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"  Expected xlen~{base_len:.6f}, ylen~{height_len:.6f}, zlen~0")
        print(f"  Face area={area2:.12f}, expected~{expected_area:.12f}")
        print(f"  Selected faces count={face_wp.faces().size()} (expected: 1)")
        ok2 = abs(bb2.xlen - base_len) < 1e-6 and abs(bb2.ylen - height_len) < 1e-6 and (abs(area2 - expected_area) / expected_area) < 0.02
        print("  " + ("PASS" if ok2 else "MISMATCH: face bbox/area"))
        print()
    
        # --- Step 3: Extrude to 3D thickness ---
        result = face_wp.extrude(thickness)
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        expected_vol = expected_area * thickness
        total_faces3 = result.faces().size()
        cyl_faces3 = result.faces("%Cylinder").size()
        print("[Step 3 - Extruded 3D hollow rack]")
        print(f"  Solid BBox xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        print(f"  Expected xlen~{base_len:.6f}, ylen~{height_len:.6f}, zlen~{thickness:.6f}")
        print(f"  Volume={vol3:.15f}, expected~{expected_vol:.15f}")
        print(f"  Faces total={total_faces3}, cylindrical={cyl_faces3} (expected cylindrical=0)")
        ok3 = abs(bb3.xlen - base_len) < 1e-6 and abs(bb3.ylen - height_len) < 1e-6 and abs(bb3.zlen - thickness) < 1e-6
        print("  " + ("PASS" if ok3 else "MISMATCH: solid bbox"))
        print()
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Dimensions
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - height_len) < TOL, f"Overall Y length: expected {height_len}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall thickness: expected {thickness}, got {bb.zlen}"
    
        # Proportion
        assert height_len > 2 * base_len, f"Proportion: expected height > 2*base, got height={height_len}, base={base_len}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Hollow: should have internal vertical faces. A solid triangular prism has 5 faces; hollow should have more.
        total_faces = result.faces().size()
        assert total_faces >= 8, f"Hollow check: expected >=8 faces, got {total_faces}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, f"Unexpected cylindrical faces: got {result.faces('%Cylinder').size()}"
    
        # Volume close to analytic expectation
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol > 0 else 0.0
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel_err={rel_err:.4f})"
    
        # isInside checks:
        # 1) A point in the material region near the outer boundary but outside the inner void.
        # Choose x slightly larger than inner_base so it cannot be in the removed inner triangle.
        frame_pt = (inner_base * 1.10, inner_h * 0.05, thickness * 0.5)
        assert solid.isInside(frame_pt, tolerance=1e-6), f"Expected point {frame_pt} to be inside the solid frame"
    
        # 2) A point deep inside the inner triangle void, away from boundaries.
        # Ensure it's strictly inside inner triangle: x/inner_base + y/inner_h = 0.1 + 0.4 = 0.5 < 1
        void_pt = (inner_base * 0.10, inner_h * 0.40, thickness * 0.5)
        assert not solid.isInside(void_pt, tolerance=1e-6), f"Expected point {void_pt} to be in the hollow void (outside solid)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00980412/gpt_generated.stl')
