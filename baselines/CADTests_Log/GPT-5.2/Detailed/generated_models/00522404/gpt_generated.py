import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        base_x = 0.307377
        base_z = 0.307377
        base_y = 0.012295
    
        body_x = 0.307377
        body_z = 0.184426
        body_y = 0.737705
    
        # --- Step 1: Square base on XZ plane, extrude along +Y ---
        result = cq.Workplane("XZ").rect(base_x, base_z).extrude(base_y)
    
        # Translate so bottom sits at y=0 (CadQuery extrude here produced ymin=-base_y in observation)
        result = result.translate((0, base_y, 0))
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = base_x * base_z * base_y
        print("[Step 1 - Base] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} "
              f"(expected: {base_x:.6f}, {base_y:.6f}, {base_z:.6f})")
        print(f"[Step 1 - Base] ymin={bb1.ymin:.6f}, ymax={bb1.ymax:.6f} (expected: 0.000000, {base_y:.6f})")
        print(f"[Step 1 - Base] Volume: {s1.Volume():.9f} (expected: {expected_vol1:.9f})")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected: 6)")
        pass_dim1 = (abs(bb1.xlen - base_x) < 1e-5 and abs(bb1.ylen - base_y) < 1e-5 and abs(bb1.zlen - base_z) < 1e-5)
        pass_ypos1 = (abs(bb1.ymin - 0.0) < 1e-5 and abs(bb1.ymax - base_y) < 1e-5)
        pass_vol1 = abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-4
        print(f"[Step 1 - Base] {'PASS' if (pass_dim1 and pass_ypos1 and pass_vol1 and result.faces().size()==6) else 'MISMATCH: base dims/position/vol/faces off'}")
    
        # --- Step 2: Smaller centered rectangle on top of base, extrude along +Y for main body ---
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(body_x, body_z)
            .extrude(body_y)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_y_total = base_y + body_y
        expected_vol2 = expected_vol1 + (body_x * body_z * body_y)
        print("[Step 2 - Body] BoundingBox (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} "
              f"(expected: {base_x:.6f}, {expected_y_total:.6f}, {base_z:.6f})")
        print(f"[Step 2 - Body] ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f} (expected: 0.000000, {expected_y_total:.6f})")
        print(f"[Step 2 - Body] Volume: {s2.Volume():.9f} (expected: {expected_vol2:.9f})")
        print(f"[Step 2 - Body] Faces: {result.faces().size()} (expected: 10 for union of 2 boxes)")
        print(f"[Step 2 - Body] Planar faces: {result.faces('%Plane').size()} (expected: all faces planar)")
        pass_dim2 = (abs(bb2.xlen - base_x) < 1e-5 and abs(bb2.ylen - expected_y_total) < 1e-5 and abs(bb2.zlen - base_z) < 1e-5)
        pass_ypos2 = (abs(bb2.ymin - 0.0) < 1e-5 and abs(bb2.ymax - expected_y_total) < 1e-5)
        pass_vol2 = abs(s2.Volume() - expected_vol2) / expected_vol2 < 1e-4
        pass_faces2 = (result.faces("%Plane").size() == result.faces().size())
        print(f"[Step 2 - Body] {'PASS' if (pass_dim2 and pass_ypos2 and pass_vol2 and pass_faces2) else 'MISMATCH: overall dims/position/vol/planarity off'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - base_x) < 1e-5, f"Overall X length: expected {base_x}, got {bb.xlen}"
        assert abs(bb.zlen - base_z) < 1e-5, f"Overall Z length: expected {base_z}, got {bb.zlen}"
        assert abs(bb.ylen - (base_y + body_y)) < 1e-5, f"Overall Y height: expected {base_y + body_y}, got {bb.ylen}"
    
        # Position: bottom at y=0
        assert abs(bb.ymin - 0.0) < 1e-5, f"Expected bottom at y=0, got ymin={bb.ymin}"
        assert abs(bb.ymax - (base_y + body_y)) < 1e-5, f"Expected top at y={base_y + body_y}, got ymax={bb.ymax}"
    
        # Volume check (sum of two prisms, since body starts on top face)
        expected_vol = (base_x * base_z * base_y) + (body_x * body_z * body_y)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Faces: stepped pillar => typically 10 planar faces
        face_count = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == face_count, f"Expected all faces planar, got plane_faces={plane_faces}, total_faces={face_count}"
        assert face_count == 10, f"Expected 10 faces for stepped pillar (2 fused boxes), got {face_count}"
    
        # Centering/symmetry about X=0 and Z=0
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < 1e-6, f"CenterOfBoundBox X: expected ~0, got {cbb.x}"
        assert abs(cbb.z) < 1e-6, f"CenterOfBoundBox Z: expected ~0, got {cbb.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00522404/gpt_generated.stl')
