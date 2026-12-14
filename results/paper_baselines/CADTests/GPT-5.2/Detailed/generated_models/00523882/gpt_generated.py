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
        b1 = 1.11043
        t1 = 0.55953
        h1 = 0.625913
        w1 = 1.0011
    
        b2 = 1.27908
        t2 = 0.619642
        h2 = 0.75
        w2 = 0.201835
    
        attach_angle_deg = 12.0
    
        def right_trap_prism(base_len: float, top_len: float, height: float, width: float) -> cq.Workplane:
            return (
                cq.Workplane("XY")
                .polyline([
                    (-base_len / 2.0, 0.0),
                    ( base_len / 2.0, 0.0),
                    ( top_len / 2.0, height),
                    (-base_len / 2.0, height),
                ])
                .close()
                .extrude(width)
                .translate((0.0, 0.0, -width / 2.0))
            )
    
        # --- Step 1: First trapezoidal prism ---
        trap1 = right_trap_prism(b1, t1, h1, w1)
    
        # --- Step 2: Second trapezoidal prism ---
        trap2 = right_trap_prism(b2, t2, h2, w2)
    
        # --- Step 3: Rotate + translate prism 2 to attach to prism 1 side ---
        trap2r = trap2.rotate((0, 0, 0), (0, 0, 1), attach_angle_deg)
    
        # Target mating plane: right side of trap1 is x = +b1/2 (vertical planar face)
        x_target = b1 / 2.0
    
        # Use actual face geometry (not bbox) to align:
        # Pick trap2r face at minimum X; its plane should be the "side" face.
        f2_minx = trap2r.faces("<X").val()
        x_face2 = f2_minx.CenterOfBoundBox().x
    
        dx = x_target - x_face2
    
        # Align bottoms in Y using bbox (rotation changes bbox but bottom is still at some y)
        bb1 = trap1.val().BoundingBox()
        bb2r = trap2r.val().BoundingBox()
        dy = bb1.ymin - bb2r.ymin
    
        trap2_pos = trap2r.translate((dx, dy, 0.0))
    
        # --- Step 4: Union ---
        result = trap1.union(trap2_pos)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expect fusion into one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Bounding box expectations computed from the positioned components
        bb1p = trap1.val().BoundingBox()
        bb2p = trap2_pos.val().BoundingBox()
    
        expected_xmin = min(bb1p.xmin, bb2p.xmin)
        expected_xmax = max(bb1p.xmax, bb2p.xmax)
        expected_ymin = min(bb1p.ymin, bb2p.ymin)
        expected_ymax = max(bb1p.ymax, bb2p.ymax)
        expected_zmin = min(bb1p.zmin, bb2p.zmin)
        expected_zmax = max(bb1p.zmax, bb2p.zmax)
    
        assert abs(bb.xmin - expected_xmin) < TOL, f"BB xmin: expected {expected_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"BB xmax: expected {expected_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - expected_ymin) < TOL, f"BB ymin: expected {expected_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < TOL, f"BB ymax: expected {expected_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"BB zmin: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"BB zmax: expected {expected_zmax}, got {bb.zmax}"
    
        # Z symmetry about 0
        assert abs((bb.zmin + bb.zmax)) < TOL, f"Z symmetry: expected zmin≈-zmax, got zmin={bb.zmin}, zmax={bb.zmax}"
    
        # Volume should be sum (mating at a face, no overlap)
        area1 = (b1 + t1) / 2.0 * h1
        area2 = (b2 + t2) / 2.0 * h2
        expected_vol = area1 * w1 + area2 * w2
        got_vol = solid.Volume()
        assert abs(got_vol - expected_vol) < 5e-4, f"Volume: expected {expected_vol}, got {got_vol}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Planar face count: 10 if exactly one face pair merges
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10, got {plane_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00523882/gpt_generated.stl')
