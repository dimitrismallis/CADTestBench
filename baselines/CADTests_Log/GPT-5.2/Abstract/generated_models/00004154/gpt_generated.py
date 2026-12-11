import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        width = 60.0        # X
        height = 30.0       # Y
        corner_r = 6.0      # 3D fillet on vertical edges
        thickness = 10.0    # Z extrude
    
        TOL = 1e-2
    
        # --- Step 1: Extrude a sharp-corner rectangle (prism) ---
        base = cq.Workplane("XY").rect(width, height).extrude(thickness)
    
        # --- Debug: Step 1 ---
        s1 = base.val()
        bb1 = s1.BoundingBox()
        v1 = s1.Volume()
        expected_v1 = width * height * thickness
        print(f"[Step 1 - Rectangular prism] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Rectangular prism] Expected: x={width:.3f}, y={height:.3f}, z={thickness:.3f}")
        print(f"[Step 1 - Rectangular prism] Volume: {v1:.3f}, expected {expected_v1:.3f}")
        print(f"[Step 1 - Rectangular prism] Faces: {base.faces().size()} (expected 6)")
        pass_dims1 = (abs(bb1.xlen - width) < TOL) and (abs(bb1.ylen - height) < TOL) and (abs(bb1.zlen - thickness) < TOL)
        pass_vol1 = abs(v1 - expected_v1) / expected_v1 < 1e-6
        print(f"[Step 1 - Rectangular prism] {'PASS' if (pass_dims1 and pass_vol1) else 'MISMATCH: prism dims/volume off'}")
    
        # --- Step 2: Fillet the 4 vertical edges to make a rounded-rectangle prism ---
        # Select all edges parallel to Z (vertical). For a rectangular prism there are 4.
        result = base.edges("|Z").fillet(corner_r)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        v2 = s2.Volume()
        # Expected volume after fillet: subtract 4*(r^2 - pi*r^2/4)*thickness = (4 - pi)*r^2*thickness
        expected_v2 = expected_v1 - (4.0 - math.pi) * (corner_r ** 2) * thickness
        print(f"[Step 2 - Fillet vertical edges] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Fillet vertical edges] Expected bbox unchanged: x={width:.3f}, y={height:.3f}, z={thickness:.3f}")
        print(f"[Step 2 - Fillet vertical edges] Volume: {v2:.3f}, expected ~{expected_v2:.3f}")
        print(f"[Step 2 - Fillet vertical edges] Total faces: {result.faces().size()} (often 10: 2 planar + 4 planar sides + 4 cylindrical)")
        print(f"[Step 2 - Fillet vertical edges] Planar faces: {result.faces('%Plane').size()} (expected 6: top/bottom + 4 sides)")
        print(f"[Step 2 - Fillet vertical edges] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 4)")
        pass_dims2 = (abs(bb2.xlen - width) < TOL) and (abs(bb2.ylen - height) < TOL) and (abs(bb2.zlen - thickness) < TOL)
        pass_cyl2 = (result.faces("%Cylinder").size() == 4)
        pass_vol2 = abs(v2 - expected_v2) / expected_v2 < 0.03
        print(f"[Step 2 - Fillet vertical edges] {'PASS' if (pass_dims2 and pass_cyl2 and pass_vol2) else 'MISMATCH: fillet dims/cyl/volume off'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions should remain width/height/thickness
        assert abs(bb.xlen - width) < TOL, f"Overall X length: expected {width}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Extents for an extrude from XY should be 0..thickness in Z
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected ~0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"zmax: expected ~{thickness}, got {bb.zmax}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Feature checks: 4 cylindrical faces from 4 rounded corners
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4, got {cyl_faces}"
    
        # Top/bottom are planar
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Volume close to analytic rounded-rectangle prism volume
        expected_v = (width * height - (4.0 - math.pi) * (corner_r ** 2)) * thickness
        actual_v = final_solid.Volume()
        assert abs(actual_v - expected_v) / expected_v < 0.03, f"Volume: expected ~{expected_v:.3f}, got {actual_v:.3f}"
    
        # Centering: rect was centered on origin; extrude makes z in [0, thickness]
        ctr = final_solid.CenterOfBoundBox()
        assert abs(ctr.x) < 1e-6, f"Center X: expected ~0, got {ctr.x}"
        assert abs(ctr.y) < 1e-6, f"Center Y: expected ~0, got {ctr.y}"
        assert abs(ctr.z - thickness / 2.0) < TOL, f"Center Z: expected ~{thickness/2.0}, got {ctr.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00004154/gpt_generated.stl')
