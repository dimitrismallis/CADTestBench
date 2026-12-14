import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        bottom_w = 60.0   # long base
        top_w = 30.0      # short base
        trap_h = 20.0     # trapezoid height in Y
        thickness = 10.0  # extrusion in +Z
    
        hb = bottom_w / 2.0
        ht = top_w / 2.0
    
        # --- Step 1: Create 2D trapezoid WIRE then FACE on XY (for clean 2D inspection) ---
        pts = [(-hb, 0.0), (hb, 0.0), (ht, trap_h), (-ht, trap_h)]
        wire_wp = cq.Workplane("XY").polyline(pts).close()  # stack now contains a Wire
        wire = wire_wp.val()
        face = cq.Face.makeFromWires(wire)
        face_wp = cq.Workplane("XY").add(face)
    
        # --- Debug: Step 1 ---
        bb1 = face.BoundingBox()
        expected_area1 = (bottom_w + top_w) * 0.5 * trap_h
        print("[Step 1 - 2D trapezoid face] BoundingBox "
              f"x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} "
              f"(expected approx x={bottom_w:.2f}, y={trap_h:.2f}, z=0.00)")
        print(f"[Step 1 - 2D trapezoid face] Faces: {face_wp.faces().size()} (expected: 1)")
        print(f"[Step 1 - 2D trapezoid face] Edges: {face_wp.edges().size()} (expected: 4)")
        print(f"[Step 1 - 2D trapezoid face] Area: {face.Area():.3f} (expected: {expected_area1:.3f})")
        pass_step1 = (
            abs(bb1.xlen - bottom_w) < 1e-6 and
            abs(bb1.ylen - trap_h) < 1e-6 and
            bb1.zlen < 1e-6 and
            face_wp.faces().size() == 1 and
            face_wp.edges().size() == 4 and
            abs(face.Area() - expected_area1) < 1e-6
        )
        print(f"[Step 1 - 2D trapezoid face] {'PASS' if pass_step1 else 'MISMATCH: face bbox/topology/area unexpected'}")
    
        # --- Step 2: Extrude to make a 3D solid ---
        result = face_wp.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_vol2 = expected_area1 * thickness
        print("[Step 2 - Extrude] BoundingBox "
              f"x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} "
              f"(expected approx x={bottom_w:.2f}, y={trap_h:.2f}, z={thickness:.2f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Edges: {result.edges().size()} (expected: 12)")
        print(f"[Step 2 - Extrude] Volume: {solid2.Volume():.3f} (expected: {expected_vol2:.3f})")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 0)")
        pass_step2 = (
            abs(bb2.xlen - bottom_w) < 1e-6 and
            abs(bb2.ylen - trap_h) < 1e-6 and
            abs(bb2.zlen - thickness) < 1e-6 and
            result.faces().size() == 6 and
            result.edges().size() == 12 and
            cyl_faces == 0
        )
        print(f"[Step 2 - Extrude] {'PASS' if pass_step2 else 'MISMATCH: solid bbox/topology unexpected'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - bottom_w) < TOL, f"X length: expected {bottom_w}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        expected_vol = expected_area1 * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-9, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-9, f"Center of mass X: expected ~0, got {com.x}"
    
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520570/gpt_generated.stl')
