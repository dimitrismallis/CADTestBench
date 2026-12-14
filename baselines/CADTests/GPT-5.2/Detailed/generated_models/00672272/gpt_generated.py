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
        # --- Parameters (given) ---
        L = 0.647727
        W = 0.051136
        H = 0.025568
    
        pad_L = L / 16.0                      # ~0.040483
        pad_H = H / 3.0                       # ~0.008523
    
        # --- Step 1: Base long rectangular prism (centered on origin) ---
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Two end pads on top face, centered on the short edges ---
        x_off = (L / 2.0) - (pad_L / 2.0)
        pads = (
            cq.Workplane("XY")
            .workplane(offset=H)  # sketch on top of base
            .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
            .rect(pad_L, W)
            .extrude(pad_H, combine=True)
        )
    
        result = base.union(pads)
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + pad_H)) < TOL, f"Overall Z height: expected {H+pad_H}, got {bb.zlen}"
    
        # Symmetry / placement
        assert abs((bb.xmin + bb.xmax) / 2.0) < 1e-8, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < 1e-8, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < 1e-8, f"BB min Z: expected 0, got {bb.zmin}"
    
        # Volume check
        expected_vol = (L * W * H) + 2.0 * (pad_L * W * pad_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face types: all planar
        n_faces_total = result.faces().size()
        n_faces_plane = result.faces("%Plane").size()
        n_faces_cyl = result.faces("%Cylinder").size()
        assert n_faces_total == n_faces_plane, f"Planar faces: expected all planar ({n_faces_total}), got {n_faces_plane}"
        assert n_faces_cyl == 0, f"Cylindrical faces: expected 0, got {n_faces_cyl}"
    
        # Horizontal planar faces
        top_faces = result.faces("+Z")
        bot_faces = result.faces("-Z")
        assert bot_faces.size() == 1, f"Bottom (-Z) faces: expected 1, got {bot_faces.size()}"
        assert top_faces.size() == 3, f"Top (+Z) faces: expected 3 (middle+2 pads), got {top_faces.size()}"
    
        top_z = sorted([f.CenterOfBoundBox().z for f in top_faces.vals()])
        assert abs(top_z[0] - H) < TOL, f"Lowest top face z: expected {H}, got {top_z[0]}"
        assert abs(top_z[1] - (H + pad_H)) < TOL, f"Pad top face z(1): expected {H+pad_H}, got {top_z[1]}"
        assert abs(top_z[2] - (H + pad_H)) < TOL, f"Pad top face z(2): expected {H+pad_H}, got {top_z[2]}"
    
        # Vertical faces count and key locations
        # Expect 6 vertical planar faces:
        # - 2 long sides at y=±W/2
        # - 2 outer ends at x=±L/2
        # - 2 step faces at x=±(L/2 - pad_L)
        side_faces = result.faces("#Z")
        assert side_faces.size() == 6, f"Vertical side faces (#Z): expected 6, got {side_faces.size()}"
    
        x_step = (L / 2.0) - pad_L
        y_side = W / 2.0
    
        centers = [f.CenterOfBoundBox() for f in side_faces.vals()]
        xs = [c.x for c in centers]
        ys = [c.y for c in centers]
    
        def _count_near(vals, target, tol=TOL):
            return sum(1 for v in vals if abs(v - target) < tol)
    
        assert _count_near(xs,  L/2.0) == 1, f"Vertical faces at x=+L/2: expected 1, got {_count_near(xs,  L/2.0)}"
        assert _count_near(xs, -L/2.0) == 1, f"Vertical faces at x=-L/2: expected 1, got {_count_near(xs, -L/2.0)}"
        assert _count_near(xs,  x_step) == 1, f"Vertical faces at x=+(L/2-pad_L): expected 1, got {_count_near(xs,  x_step)}"
        assert _count_near(xs, -x_step) == 1, f"Vertical faces at x=-(L/2-pad_L): expected 1, got {_count_near(xs, -x_step)}"
        assert _count_near(ys,  y_side) == 1, f"Vertical faces at y=+W/2: expected 1, got {_count_near(ys,  y_side)}"
        assert _count_near(ys, -y_side) == 1, f"Vertical faces at y=-W/2: expected 1, got {_count_near(ys, -y_side)}"
    
        # Center of mass symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-8, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < 1e-8, f"Center of mass Y: expected 0, got {com.y}"
        assert com.z > (H / 2.0), f"Center of mass Z: expected > {H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672272/gpt_generated.stl')
