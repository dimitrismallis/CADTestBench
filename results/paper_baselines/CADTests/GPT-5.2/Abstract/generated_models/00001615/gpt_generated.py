import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        D = 40.0          # cylinder diameter
        R = D / 2.0
        H = 60.0          # cylinder height
    
        cut_h = H / 4.0   # remove top ~1/4 of height
        cut_w = D / 2.0   # remove ~1/2 diameter in X
        cut_l = D / 2.0   # remove ~1/2 diameter in Y
    
        # --- Step 1: Base cylinder ---
        cyl = cq.Workplane("XY").circle(R).extrude(H)
    
        # --- Step 2: Cutting solid (box) positioned to remove top quadrant portion ---
        # Box spans x in [0, R], y in [0, R], z in [H-cut_h, H]
        # Build centered box then translate its center to (R/2, R/2, H - cut_h/2)
        cutter = (
            cq.Workplane("XY")
            .box(cut_w, cut_l, cut_h, centered=True)
            .translate((cut_w / 2.0, cut_l / 2.0, H - cut_h / 2.0))
        )
    
        # --- Step 3: Cut ---
        result = cyl.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain that of the original full cylinder
        assert abs(bb.xlen - D) < TOL, f"BB xlen: expected {D}, got {bb.xlen}"
        assert abs(bb.ylen - D) < TOL, f"BB ylen: expected {D}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"BB zlen: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"BB zmax: expected {H}, got {bb.zmax}"
    
        # Volume check:
        # Removed region is exactly the quarter-cylinder sector (x>=0,y>=0) for the top cut_h.
        cyl_vol = math.pi * (R ** 2) * H
        removed_vol = (math.pi * (R ** 2) / 4.0) * cut_h
        expected_vol = cyl_vol - removed_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # There should still be exactly one cylindrical side face (outer surface)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer surface), got {cyl_faces}"
    
        # Planar faces should be more than 2 (bottom + remaining top) because the cut introduces extra planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 4, f"Planar faces: expected >=4 after cut, got {planar_faces}"
    
        # The cut should create two vertical planar faces aligned with X=0 and Y=0 half-planes (faces perpendicular to X/Y)
        # We can at least assert there exist planar faces perpendicular to X and perpendicular to Y beyond the original cylinder caps.
        perp_x_planar = result.faces("%Plane").faces("#X").size()
        perp_y_planar = result.faces("%Plane").faces("#Y").size()
        assert perp_x_planar >= 1, f"Planar faces #X: expected >=1 from cut, got {perp_x_planar}"
        assert perp_y_planar >= 1, f"Planar faces #Y: expected >=1 from cut, got {perp_y_planar}"
    
        # Center of mass should shift slightly into the negative quadrant (since material removed from +X,+Y at the top)
        com = cq.Shape.centerOfMass(solid)
        assert com.x < 0, f"COM x: expected <0 due to removal in +X, got {com.x}"
        assert com.y < 0, f"COM y: expected <0 due to removal in +Y, got {com.y}"
        assert 0 < com.z < H, f"COM z: expected between 0 and {H}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00001615/gpt_generated.stl')
