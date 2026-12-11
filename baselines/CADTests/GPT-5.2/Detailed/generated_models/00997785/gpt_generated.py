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
        s_hex = 1.50001
        h_hex = 0.409382
    
        s_sq = 0.867904
        h_sq = 0.272921
        rot_sq_deg = 45.0
    
        # Regular hexagon: side length s equals circumradius R
        R_hex = s_hex
    
        # Derived sizes for verification and placement
        sq_half_diag = (s_sq / 2.0) * math.sqrt(2.0)
    
        # CadQuery polygon starts at angle 0 (vertex on +X):
        expected_x = 2.0 * R_hex
        expected_y = math.sqrt(3.0) * R_hex
        expected_z = h_hex + h_sq
    
        # --- Step 1: Base hexagon prism (extrude upward from Z=0) ---
        result = cq.Workplane("XY").polygon(6, 2 * R_hex).extrude(h_hex)
    
        # --- Step 2: Top square tier (rotated 45 degrees) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(s_sq, s_sq)
            .rotate((0, 0, 0), (0, 0, 1), rot_sq_deg)
            .extrude(h_sq)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Z placement: base starts at Z=0
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
    
        # Centering in XY and Z
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected (0,0), got ({c.x},{c.y})"
        assert abs(c.z - expected_z / 2.0) < 2 * TOL, f"Center Z: expected {expected_z/2.0}, got {c.z}"
    
        # Volume check: hex prism + square prism
        A_hex = (3.0 * math.sqrt(3.0) / 2.0) * (s_hex ** 2)
        V_hex = A_hex * h_hex
        V_sq = (s_sq ** 2) * h_sq
        expected_vol = V_hex + V_sq
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # All faces planar; no cylinders
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
        n_plane = result.faces("%Plane").size()
        n_faces_total = result.faces().size()
        assert n_plane == n_faces_total, (
            f"Planar faces: expected all faces planar, got {n_plane} planar out of {n_faces_total} total"
        )
    
        # Top and bottom face areas
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) == 1, f"Top faces: expected 1, got {len(top_faces)}"
        top_area = top_faces[0].Area()
        assert abs(top_area - (s_sq ** 2)) < 1e-3, f"Top area: expected {s_sq**2}, got {top_area}"
    
        bottom_faces = result.faces("<Z").vals()
        assert len(bottom_faces) == 1, f"Bottom faces: expected 1, got {len(bottom_faces)}"
        bottom_area = bottom_faces[0].Area()
        assert abs(bottom_area - A_hex) / A_hex < 1e-4, f"Bottom area: expected {A_hex}, got {bottom_area}"
    
        # Containment checks:
        assert solid.isInside((0, 0, h_hex + h_sq * 0.5), tolerance=1e-7), (
            "Containment: expected point inside top tier to be inside solid"
        )
    
        test_x = (sq_half_diag + R_hex) / 2.0
        assert test_x > sq_half_diag and test_x < R_hex, (
            f"Test point x range: expected between {sq_half_diag} and {R_hex}, got {test_x}"
        )
        assert not solid.isInside((test_x, 0, h_hex + h_sq * 0.5), tolerance=1e-7), (
            "Containment: expected point outside square (but within hex) at upper tier Z to be outside solid"
        )
        assert solid.isInside((test_x, 0, h_hex * 0.5), tolerance=1e-7), (
            "Containment: expected point within hex base at base Z to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997785/gpt_generated.stl')
