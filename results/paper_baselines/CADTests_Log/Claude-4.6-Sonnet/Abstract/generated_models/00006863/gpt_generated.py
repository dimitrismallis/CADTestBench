import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_width  = 80.0   # mm, along X
        rect_height = 50.0   # mm, along Y
        extrude_h   = 20.0   # mm, along Z
    
        # --- Step 1: Create rectangle sketch on XY plane ---
        result = cq.Workplane("XY").rect(rect_width, rect_height)
    
        # --- Debug: Step 1 ---
        wire_count = result.size()
        print(f"[Step 1 - Rectangle Sketch] Items on stack: {wire_count}")
        print(f"[Step 1 - Rectangle Sketch] Expected: 1 pending wire on stack")
        print(f"[Step 1 - Rectangle Sketch] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 item on stack'}")
    
        # --- Step 2: Extrude the rectangle to create a 3D solid ---
        result = result.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_width * rect_height * extrude_h
        face_count   = result.faces().size()
        edge_count   = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"\n[Step 2 - Extruded Rectangle]")
        print(f"  BoundingBox: xlen={bb.xlen:.2f}, ylen={bb.ylen:.2f}, zlen={bb.zlen:.2f}")
        print(f"  Expected:    xlen={rect_width:.2f}, ylen={rect_height:.2f}, zlen={extrude_h:.2f}")
        print(f"  BBox X: {'PASS' if abs(bb.xlen - rect_width)  < 0.01 else f'MISMATCH: got {bb.xlen:.2f}'}")
        print(f"  BBox Y: {'PASS' if abs(bb.ylen - rect_height) < 0.01 else f'MISMATCH: got {bb.ylen:.2f}'}")
        print(f"  BBox Z: {'PASS' if abs(bb.zlen - extrude_h)   < 0.01 else f'MISMATCH: got {bb.zlen:.2f}'}")
        print(f"  Volume: {vol:.2f}  (expected: {expected_vol:.2f})")
        print(f"  Volume: {'PASS' if abs(vol - expected_vol) < 0.01 else f'MISMATCH: got {vol:.2f}'}")
        print(f"  Faces:    {face_count}  (expected: 6 for a rectangular box)")
        print(f"  Edges:    {edge_count}  (expected: 12 for a rectangular box)")
        print(f"  Vertices: {vertex_count}  (expected: 8 for a rectangular box)")
        print(f"  Faces:    {'PASS' if face_count == 6    else f'MISMATCH: got {face_count}'}")
        print(f"  Edges:    {'PASS' if edge_count == 12   else f'MISMATCH: got {edge_count}'}")
        print(f"  Vertices: {'PASS' if vertex_count == 8  else f'MISMATCH: got {vertex_count}'}")
    
        # --- Debug: Step 2 – face normals ---
        # |Z  → faces whose normal is parallel to Z  → top + bottom (2 faces)
        # #Z  → faces whose normal is perpendicular to Z → 4 side faces
        top_face_count    = result.faces(">Z").size()
        bottom_face_count = result.faces("<Z").size()
        parallel_z_count  = result.faces("|Z").size()   # top + bottom (normals || Z)
        side_face_count   = result.faces("#Z").size()   # 4 sides (normals ⊥ Z)
    
        print(f"  Top face (>Z max):          {top_face_count}   (expected: 1)")
        print(f"  Bottom face (<Z min):       {bottom_face_count}   (expected: 1)")
        print(f"  Faces with normal || Z (|Z):{parallel_z_count}   (expected: 2 — top+bottom)")
        print(f"  Side faces (normal ⊥ Z, #Z):{side_face_count}   (expected: 4)")
        print(f"  Top:          {'PASS' if top_face_count    == 1 else f'MISMATCH: got {top_face_count}'}")
        print(f"  Bottom:       {'PASS' if bottom_face_count == 1 else f'MISMATCH: got {bottom_face_count}'}")
        print(f"  Parallel Z:   {'PASS' if parallel_z_count  == 2 else f'MISMATCH: got {parallel_z_count}'}")
        print(f"  Side (#Z):    {'PASS' if side_face_count   == 4 else f'MISMATCH: got {side_face_count}'}")
    
        # --- Debug: Step 2 – center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"  Center of mass: ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
        print(f"  Expected CoM:   (0.00, 0.00, {extrude_h/2:.2f})")
        print(f"  CoM X: {'PASS' if abs(com.x) < 0.01 else f'MISMATCH: got {com.x:.2f}'}")
        print(f"  CoM Y: {'PASS' if abs(com.y) < 0.01 else f'MISMATCH: got {com.y:.2f}'}")
        print(f"  CoM Z: {'PASS' if abs(com.z - extrude_h/2) < 0.01 else f'MISMATCH: got {com.z:.2f}'}")
    
        # --- Debug: Step 2 – planar faces only (no cylinders expected) ---
        planar_face_count = result.faces("%Plane").size()
        cyl_face_count    = result.faces("%Cylinder").size()
        print(f"  Planar faces:      {planar_face_count}  (expected: 6)")
        print(f"  Cylindrical faces: {cyl_face_count}  (expected: 0)")
        print(f"  Planar: {'PASS' if planar_face_count == 6 else f'MISMATCH: got {planar_face_count}'}")
        print(f"  Cylind: {'PASS' if cyl_face_count == 0    else f'MISMATCH: got {cyl_face_count}'}")
    
        # -----------------------------------------------------------------------
        # --- Final object verification ---
        # -----------------------------------------------------------------------
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - rect_width)  < TOL, f"BBox X: expected {rect_width}, got {bb.xlen}"
        assert abs(bb.ylen - rect_height) < TOL, f"BBox Y: expected {rect_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h)   < TOL, f"BBox Z: expected {extrude_h}, got {bb.zlen}"
    
        # Bounding box extents (centered on XY, base at Z=0)
        assert abs(bb.xmin - (-rect_width  / 2)) < TOL, f"BBox xmin: expected {-rect_width/2}, got {bb.xmin}"
        assert abs(bb.xmax - ( rect_width  / 2)) < TOL, f"BBox xmax: expected { rect_width/2}, got {bb.xmax}"
        assert abs(bb.ymin - (-rect_height / 2)) < TOL, f"BBox ymin: expected {-rect_height/2}, got {bb.ymin}"
        assert abs(bb.ymax - ( rect_height / 2)) < TOL, f"BBox ymax: expected { rect_height/2}, got {bb.ymax}"
        assert abs(bb.zmin - 0)         < TOL, f"BBox zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"BBox zmax: expected {extrude_h}, got {bb.zmax}"
    
        # Volume
        expected_vol = rect_width * rect_height * extrude_h
        assert abs(result.val().Volume() - expected_vol) < TOL, \
            f"Volume: expected {expected_vol}, got {result.val().Volume()}"
    
        # Topology counts
        assert result.faces().size()    == 6,  f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size()    == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8,  f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Face type checks — all faces are planar, none cylindrical
        assert result.faces("%Plane").size()    == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Face direction counts
        # |Z → normal parallel to Z → top + bottom = 2
        # #Z → normal perpendicular to Z → 4 side faces
        assert result.faces(">Z").size() == 1, f"Top face: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("|Z").size() == 2, f"Faces normal||Z: expected 2, got {result.faces('|Z').size()}"
        assert result.faces("#Z").size() == 4, f"Side faces: expected 4, got {result.faces('#Z').size()}"
    
        # Center of mass — centered in XY, halfway up Z
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL,                  f"CoM X: expected 0, got {com.x}"
        assert abs(com.y) < TOL,                  f"CoM Y: expected 0, got {com.y}"
        assert abs(com.z - extrude_h / 2) < TOL,  f"CoM Z: expected {extrude_h/2}, got {com.z}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    
    final_result = create_cad()
    print("\nAll assertions passed — model is correct.")
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00006863/gpt_generated.stl')
