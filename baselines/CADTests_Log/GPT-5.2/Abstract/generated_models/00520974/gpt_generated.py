import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        s = 20.0                 # square side length (mm)
        h = 2.0 * s              # extrusion length (mm), per requirement
        TOL = 1e-3
    
        # --- Step 1: Create square profile on XY plane ---
        wp = cq.Workplane("XY").rect(s, s)
    
        # --- Debug: Step 1 ---
        # Note: At this stage we have a pending wire (no solid yet), so no volume.
        wire_count = wp.wires().size()
        edge_count = wp.edges().size()
        print(f"[Step 1 - Square profile] Expected: 1 closed wire, 4 edges; side={s}")
        print(f"[Step 1 - Square profile] Wires: {wire_count} (expected: 1)")
        print(f"[Step 1 - Square profile] Edges: {edge_count} (expected: 4)")
        print(f"[Step 1 - Square profile] PASS? {'PASS' if wire_count == 1 and edge_count == 4 else 'MISMATCH: wire/edge count wrong'}")
    
        # --- Step 2: Extrude by 2*s to create prism ---
        result = wp.extrude(h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = s * s * h
        face_count = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrusion] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 2 - Extrusion] Expected BB: x={s:.3f}, y={s:.3f}, z={h:.3f}")
        print(f"[Step 2 - Extrusion] Volume: {vol:.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 2 - Extrusion] Faces: {face_count} (expected: 6)")
        print(f"[Step 2 - Extrusion] Planar faces: {planar_faces} (expected: 6)")
        print(
            f"[Step 2 - Extrusion] PASS? {'PASS' if abs(bb.xlen - s) < TOL and abs(bb.ylen - s) < TOL and abs(bb.zlen - h) < TOL else 'MISMATCH: dimensions wrong'}"
        )
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - s) < TOL, f"Overall X length: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - s) < TOL, f"Overall Y length: expected {s}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z length: expected {h}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        expected_vol = s * s * h
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Check top and bottom faces exist at expected Z extents
        zmin = bb.zmin
        zmax = bb.zmax
        top_face_bb_center_z = result.faces(">Z").val().CenterOfBoundBox().z
        bot_face_bb_center_z = result.faces("<Z").val().CenterOfBoundBox().z
        assert abs(top_face_bb_center_z - zmax) < TOL, (
            f"Top face Z: expected ~{zmax}, got {top_face_bb_center_z}"
        )
        assert abs(bot_face_bb_center_z - zmin) < TOL, (
            f"Bottom face Z: expected ~{zmin}, got {bot_face_bb_center_z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520974/gpt_generated.stl')
