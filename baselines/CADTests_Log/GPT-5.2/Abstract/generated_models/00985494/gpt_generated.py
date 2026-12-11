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
        base_bottom = 60.0   # longer base (at y = -h/2)
        base_top = 30.0      # shorter base (at y = +h/2)
        trap_height = 25.0   # height of trapezium in Y direction
        prism_height = 40.0  # extrusion in +Z
    
        TOL = 1e-2
    
        # --- Step 1: Create 2D regular trapezium (isosceles trapezoid) sketch on XY ---
        pts = [
            (-base_bottom / 2.0, -trap_height / 2.0),  # bottom-left
            ( base_bottom / 2.0, -trap_height / 2.0),  # bottom-right
            ( base_top    / 2.0,  trap_height / 2.0),  # top-right
            (-base_top    / 2.0,  trap_height / 2.0),  # top-left
        ]
    
        wp = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wires_ct = wp.wires().size()
        edges_ct = wp.edges().size()
        print(f"[Step 1 - Trapezium sketch] Wires on stack: {wires_ct} (expected: >=1)")
        print(f"[Step 1 - Trapezium sketch] Edges selected: {edges_ct} (expected: 4)")
        print(f"[Step 1 - Trapezium sketch] {'PASS' if wires_ct >= 1 and edges_ct == 4 else 'MISMATCH: wire/edge count unexpected'}")
    
        # --- Step 2: Extrude the trapezium to create a prism ---
        result = wp.extrude(prism_height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_x = base_bottom
        expected_y = trap_height
        expected_z = prism_height
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BB: x~{expected_x:.2f}, y~{expected_y:.2f}, z~{expected_z:.2f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6 for a prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
    
        trap_area = (base_bottom + base_top) * 0.5 * trap_height
        expected_vol = trap_area * prism_height
        actual_vol = solid.Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected: {expected_vol:.2f})")
    
        c = solid.Center()
        print(f"[Step 2 - Extrude] Solid.Center(): x={c.x:.6f}, y={c.y:.6f}, z={c.z:.6f}")
    
        ok_dims = (abs(bb.xlen - expected_x) < 0.2 and abs(bb.ylen - expected_y) < 0.2 and abs(bb.zlen - expected_z) < TOL)
        ok_faces = (result.faces().size() == 6 and result.faces('%Plane').size() == 6)
        ok_vol = abs(actual_vol - expected_vol) / expected_vol < 1e-3
        print(f"[Step 2 - Extrude] {'PASS' if (ok_dims and ok_faces and ok_vol) else 'MISMATCH: dimensions/faces/volume not as expected'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Overall dimensions (bounding box)
        assert abs(bb.xlen - base_bottom) < 0.2, f"Overall X (max width): expected ~{base_bottom}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < 0.2, f"Overall Y: expected ~{trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - prism_height) < TOL, f"Overall Z: expected {prism_height}, got {bb.zlen}"
    
        # Faces: trapezoid prism => 6 planar faces
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = ((base_bottom + base_top) * 0.5 * trap_height) * prism_height
        assert abs(vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {vol}"
    
        # Centroid checks:
        c = result.val().Center()
        assert abs(c.x) < 1e-6, f"Center X: expected 0, got {c.x}"
        assert abs(c.z - prism_height / 2.0) < 1e-6, f"Center Z: expected {prism_height/2.0}, got {c.z}"
    
        # Analytical centroid Y for trapezoid with bottom base a, top base b, height h:
        # distance from bottom base: y_from_bottom = h*(a + 2b)/(3*(a+b))
        a = base_bottom
        b = base_top
        h = trap_height
        y_from_bottom = h * (a + 2.0 * b) / (3.0 * (a + b))
        expected_cy = -h / 2.0 + y_from_bottom
        assert abs(c.y - expected_cy) < 1e-6, f"Center Y: expected {expected_cy}, got {c.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00985494/gpt_generated.stl')
