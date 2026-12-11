import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        r1 = 50.0   # base radius
        h1 = 20.0   # base height
        r2 = 40.0   # top radius (slightly smaller)
        h2 = 10.0   # top height
    
        # --- Step 1: Big circle extruded into base cylinder ---
        result = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Step 2: Smaller circle extruded on top face ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(h2)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
    
        # Bounding box checks
        bb = solid.BoundingBox()
        exp_x = 2 * r1
        exp_y = 2 * r1
        exp_z = h1 + h2
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at Z=0: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - exp_z) < TOL, f"Top at Z={exp_z}: expected {exp_z}, got {bb.zmax}"
    
        # Centering / symmetry checks (should be centered around X=0, Y=0)
        c_bb = solid.CenterOfBoundBox()
        assert abs(c_bb.x) < TOL, f"BB center X: expected 0, got {c_bb.x}"
        assert abs(c_bb.y) < TOL, f"BB center Y: expected 0, got {c_bb.y}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check (sum of two cylinders; fused at interface without overlap volume)
        expected_vol = math.pi * (r1**2) * h1 + math.pi * (r2**2) * h2
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.6f})"
    
        # Face type/count checks:
        # Fused stacked cylinders should have:
        # - 3 planar faces: bottom, shoulder annulus at z=h1, and top
        # - 2 cylindrical faces: outer of base and outer of top
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert plane_faces == 3, f"Planar face count: expected 3, got {plane_faces}"
        assert cyl_faces == 2, f"Cylindrical face count: expected 2, got {cyl_faces}"
    
        # Check there is exactly one topmost planar face at z = h1+h2
        top_face = result.faces(">Z").val()
        top_center = top_face.CenterOfBoundBox()
        assert abs(top_center.z - (h1 + h2)) < TOL, f"Top face Z: expected {h1+h2}, got {top_center.z}"
        assert result.faces(">Z").faces("%Plane").size() == 1, "Topmost face: expected planar"
    
        # Check there is exactly one planar "shoulder" face at z = h1 (annulus)
        shoulder_faces = [f for f in result.faces("%Plane").vals() if abs(f.CenterOfBoundBox().z - h1) < TOL]
        assert len(shoulder_faces) == 1, f"Shoulder planar face count at z={h1}: expected 1, got {len(shoulder_faces)}"
    
        # Check there is exactly one planar bottom face at z = 0
        bottom_faces = [f for f in result.faces("%Plane").vals() if abs(f.CenterOfBoundBox().z - 0.0) < TOL]
        assert len(bottom_faces) == 1, f"Bottom planar face count at z=0: expected 1, got {len(bottom_faces)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00004935/gpt_generated.stl')
