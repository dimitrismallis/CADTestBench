import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # Parameters
        n_sides = 6
        across_vertices_d = 40.0  # polygon "diameter" in CadQuery polygon(): across vertices (circumdiameter)
        thickness = 10.0
    
        R = across_vertices_d / 2.0  # circumradius
        # Regular hexagon area in terms of circumradius: A = (n/2) R^2 sin(2π/n)
        # For n=6 => A = 3 * R^2 * sin(60°) = (3*sqrt(3)/2) R^2
        expected_area = (n_sides / 2.0) * (R ** 2) * math.sin(2.0 * math.pi / n_sides)
        expected_volume = expected_area * thickness
    
        # --- Step 1: Create 2D hexagon wire on XY plane ---
        wp2d = cq.Workplane("XY").polygon(n_sides, across_vertices_d)
    
        # --- Debug: Step 1 ---
        # Note: wp2d has pending wires; extruded solid doesn't exist yet.
        # We'll still report stack size and pending wire count via edges on the wire after making a face.
        try:
            face_tmp = wp2d.close().val()  # may fail if already closed; safe attempt
        except Exception:
            # If close() isn't applicable, just create a face from wires by extruding tiny and inspecting is overkill.
            face_tmp = None
    
        print("[Step 1 - 2D Hexagon] Workplane stack size:", wp2d.size())
        if face_tmp is not None:
            bb = face_tmp.BoundingBox()
            print(f"[Step 1 - 2D Hexagon] BoundingBox (face): x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected z~0)")
            print(f"[Step 1 - 2D Hexagon] Area: {face_tmp.Area():.2f} (expected ~{expected_area:.2f})")
            print(f"[Step 1 - 2D Hexagon] PASS area? {('PASS' if abs(face_tmp.Area()-expected_area)/expected_area < 0.02 else 'MISMATCH: area off')}")
        else:
            print("[Step 1 - 2D Hexagon] (Could not directly inspect 2D face; will validate after extrusion)")
    
        # --- Step 2: Extrude to make hexagonal prism ---
        result = wp2d.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected z={thickness:.2f})")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f} (expected approx 0..{thickness:.2f})")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.2f} (expected ~{expected_volume:.2f})")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected: 8 -> 6 sides + top + bottom)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 8)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Extrude] PASS dims? {('PASS' if abs(bb.zlen-thickness) < 1e-3 else 'MISMATCH: thickness wrong')}")
    
        # --- Final object verification ---
        TOL = 1e-2
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Z thickness and placement (extrude from XY plane should go 0..thickness)
        assert abs(bb.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"zmax: expected ~{thickness}, got {bb.zmax}"
    
        # Overall XY size: for a regular hex with one vertex on +X axis, x-span should be ~2R; y-span ~sqrt(3)R
        expected_xlen = 2.0 * R
        expected_ylen = math.sqrt(3.0) * R
        assert abs(bb.xlen - expected_xlen) < 0.2, f"X span: expected ~{expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < 0.2, f"Y span: expected ~{expected_ylen}, got {bb.ylen}"
    
        # Faces: 6 rectangular sides + 2 hex faces
        assert result.faces().size() == 8, f"Face count: expected 8, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 8, f"Planar faces: expected 8, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check (within 2%)
        vol = solid.Volume()
        assert abs(vol - expected_volume) / expected_volume < 0.02, f"Volume: expected ~{expected_volume}, got {vol}"
    
        # Center of mass should be centered in X,Y and at mid-thickness in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM x: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"COM y: expected ~0, got {com.y}"
        assert abs(com.z - thickness / 2.0) < TOL, f"COM z: expected ~{thickness/2.0}, got {com.z}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009823/gpt_generated.stl')
