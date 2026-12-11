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
        base_side = 1.5
        h = 0.023438
        margin = 0.05625
        top_side = base_side - 2 * margin  # reduced on each side by margin
    
        # --- Step 1: Base square prism (1.5 x 1.5) extruded to height 0.023438 ---
        result = cq.Workplane("XY").rect(base_side, base_side).extrude(h)
    
        # --- Step 2: Top smaller square prism, centered, extruded same height from top face ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(top_side, top_side)
            .extrude(h)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
    
        # Bounding box: should be base_side x base_side x (2*h)
        bb = solid.BoundingBox()
        assert abs(bb.xlen - base_side) < TOL, f"Overall X: expected {base_side}, got {bb.xlen}"
        assert abs(bb.ylen - base_side) < TOL, f"Overall Y: expected {base_side}, got {bb.ylen}"
        assert abs(bb.zlen - (2 * h)) < TOL, f"Overall Z: expected {2*h}, got {bb.zlen}"
    
        # Centered on origin in X/Y, spanning z from 0 to 2h (because extrude from XY)
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2}"
        assert abs((bb.ymin + bb.ymax) / 2) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (2 * h)) < TOL, f"Z max: expected {2*h}, got {bb.zmax}"
    
        # Volume: sum of two prisms (no overlap since second starts at z=h)
        expected_vol = (base_side * base_side * h) + (top_side * top_side * h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Faces: deterministic for this stepped extrusion
        # Bottom (1), top (1), 4 outer sides, plus 4 vertical step faces, plus 1 horizontal "shelf" ring face at z=h => 11 planar faces total
        n_planar = result.faces("%Plane").size()
        assert n_planar == 11, f"Planar face count: expected 11, got {n_planar}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Z-level planar faces counts:
        # z=0: 1 bottom face, z=2h: 1 top face, z=h: the horizontal shelf ring face (1 face)
        z0_faces = [f for f in result.faces("%Plane").vals() if abs(f.CenterOfBoundBox().z - 0.0) < TOL]
        zh_faces = [f for f in result.faces("%Plane").vals() if abs(f.CenterOfBoundBox().z - h) < TOL]
        z2h_faces = [f for f in result.faces("%Plane").vals() if abs(f.CenterOfBoundBox().z - (2 * h)) < TOL]
        assert len(z0_faces) == 1, f"Planar faces at z=0: expected 1, got {len(z0_faces)}"
        assert len(zh_faces) == 1, f"Planar faces at z=h: expected 1 (shelf ring), got {len(zh_faces)}"
        assert len(z2h_faces) == 1, f"Planar faces at z=2h: expected 1, got {len(z2h_faces)}"
    
        # Side faces: all other planar faces should be vertical (perpendicular to Z)
        vertical_planar = result.faces("%Plane").faces("#Z").size()
        # There are 8 vertical planar faces: 4 outer sides + 4 step sides
        assert vertical_planar == 8, f"Vertical planar faces (#Z): expected 8, got {vertical_planar}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00676218/gpt_generated.stl')
