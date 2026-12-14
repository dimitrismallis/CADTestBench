import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base = 60.0
        height = 140.0            # > 2x base
        thickness = 12.0          # extrusion thickness (Z)
        wall = 6.0                # wall thickness of rack
    
        assert wall * 2 < base and wall * 2 < height, "wall too large for given base/height"
    
        # Outer vertices: A(0,0), B(base,0), C(0,height)
        A = (0.0, 0.0)
        B = (base, 0.0)
        C = (0.0, height)
    
        # Inner vertices inset from legs by wall
        Ai = (wall, wall)
        Bi = (base - wall, wall)
        Ci = (wall, height - wall)
    
        # --- Step 1: Outer wire (closed right triangle) ---
        wp1 = (
            cq.Workplane("XY")
            .moveTo(*A)
            .lineTo(*B)
            .lineTo(*C)
            .close()
        )
    
        # --- Debug: Step 1 ---
        outer_wire = wp1.val()
        bb1 = outer_wire.BoundingBox()
        print(f"[Step 1 - Outer wire] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Outer wire] Expected XY extents: x~{base:.2f}, y~{height:.2f}, z~0")
        print(f"[Step 1 - Outer wire] Edges (current wire): {wp1.edges().size()} (expected: 3)")
        print(f"[Step 1 - Outer wire] PASS/MISMATCH: "
              f"{'PASS' if abs(bb1.xlen-base) < 1e-6 and abs(bb1.ylen-height) < 1e-6 and wp1.edges().size()==3 else 'MISMATCH'}")
    
        # --- Step 2: Add inner wire (hole loop) ---
        wp2 = (
            wp1
            .moveTo(*Ai)
            .lineTo(*Bi)
            .lineTo(*Ci)
            .close()
        )
    
        # Build an explicit face-with-hole for robust inspection (does not change final geometry approach)
        outer_wire_shape = (
            cq.Workplane("XY")
            .moveTo(*A).lineTo(*B).lineTo(*C).close()
            .wire().val()
        )
        inner_wire_shape = (
            cq.Workplane("XY")
            .moveTo(*Ai).lineTo(*Bi).lineTo(*Ci).close()
            .wire().val()
        )
        ring_face = cq.Face.makeFromWires(outer_wire_shape, [inner_wire_shape])
        ring_face_wp = cq.Workplane("XY").newObject([ring_face])
    
        # --- Debug: Step 2 ---
        outer_area = 0.5 * base * height
        inner_area = 0.5 * (base - 2 * wall) * (height - 2 * wall)
        expected_area = outer_area - inner_area
    
        face_bb = ring_face.BoundingBox()
        wire_cnt_on_face = ring_face_wp.wires().size()  # should be 2 (outer + inner)
        print(f"[Step 2 - Ring face] Face bbox: x={face_bb.xlen:.2f}, y={face_bb.ylen:.2f}, z={face_bb.zlen:.2f}")
        print(f"[Step 2 - Ring face] Expected XY extents: x~{base:.2f}, y~{height:.2f}")
        print(f"[Step 2 - Ring face] Face area: {ring_face.Area():.2f} (expected: {expected_area:.2f})")
        print(f"[Step 2 - Ring face] Wire count on face (wires()): {wire_cnt_on_face} (expected: 2)")
        print(f"[Step 2 - Ring face] PASS/MISMATCH: "
              f"{'PASS' if abs(face_bb.xlen-base) < 1e-6 and abs(face_bb.ylen-height) < 1e-6 and abs(ring_face.Area()-expected_area)/expected_area < 1e-6 and wire_cnt_on_face==2 else 'MISMATCH'}")
    
        # --- Step 3: Extrude to make the 3D rack ---
        result = wp2.extrude(thickness)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb3 = solid.BoundingBox()
        expected_vol = expected_area * thickness
        print(f"[Step 3 - Extrude] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Extrude] Expected bbox: x~{base:.2f}, y~{height:.2f}, z~{thickness:.2f}")
        print(f"[Step 3 - Extrude] Volume: {solid.Volume():.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 3 - Extrude] Total faces: {result.faces().size()} (expected: 8)")
        print(f"[Step 3 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 8)")
        print(f"[Step 3 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 3 - Extrude] PASS/MISMATCH: "
              f"{'PASS' if abs(bb3.xlen-base) < 1e-6 and abs(bb3.ylen-height) < 1e-6 and abs(bb3.zlen-thickness) < 1e-6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - base) < TOL, f"X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 2e-3, f"Volume: expected ~{expected_vol}, got {vol}"
    
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert total_faces == 8, f"Total faces: expected 8, got {total_faces}"
        assert planar_faces == 8, f"Planar faces: expected 8, got {planar_faces}"
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Hollow check: point well inside inner triangular prism should be void
        probe_void = (wall + 5.0, wall + 5.0, thickness * 0.5)
        inside_void = result.val().isInside(probe_void, tolerance=1e-6)
        assert inside_void is False, f"Hollowness probe: expected {probe_void} to be void (isInside=False), got {inside_void}"
    
        # Material check: point in the bottom leg material should be inside
        probe_mat = (base * 0.5, wall * 0.5, thickness * 0.5)
        inside_mat = result.val().isInside(probe_mat, tolerance=1e-6)
        assert inside_mat is True, f"Material probe: expected {probe_mat} inside solid (isInside=True), got {inside_mat}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00980412/gpt_generated.stl')
