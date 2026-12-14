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
        # --- Parameters (units as given) ---
        L = 1.5
        W = 0.017559
        H = 0.546823
    
        hole_d = 0.301003
        hole_r = hole_d / 2.0
    
        x_from_left = 0.446488
        y_from_top = 0.050167
    
        extra_spacing = 0.050167
        pitch = hole_d + extra_spacing
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Hole centers from edges (pre-rotation coordinates) ---
        x1 = -L / 2.0 + x_from_left
        y1 = +W / 2.0 - y_from_top
        pts = [(x1 + i * pitch, y1) for i in range(3)]
    
        # --- Step 3: Cut three holes ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)
        )
    
        # --- Step 4: Rotate 180° about Z ---
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        n_solids = result.solids().size()
        assert n_solids == 4, f"Solids: expected 4 due to breakout cuts splitting the plate, got {n_solids}"
    
        compound = cq.Compound.makeCompound([s for s in result.solids().vals()])
        bb = compound.BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        base_vol = L * W * H
        actual_vol = sum(s.Volume() for s in result.solids().vals())
        assert actual_vol < base_vol - 1e-9, f"Volume reduction: expected < {base_vol}, got {actual_vol}"
        assert actual_vol > 0, f"Volume: expected > 0, got {actual_vol}"
    
        # Hole center clearance checks (after rotation: (x,y)->(-x,-y))
        pts_rot = [(-x, -y) for (x, y) in pts]
        for i, (xh, yh) in enumerate(pts_rot):
            inside = compound.isInside((xh, yh, 0.0), tolerance=1e-6)
            assert not inside, (
                f"Hole {i+1} center clearance: expected point outside material after cut, got isInside={inside} "
                f"at (x,y,z)=({xh},{yh},0)"
            )
    
        # Spacing/alignment checks: sort by X to avoid sign/order flip after rotation
        pts_sorted = sorted(pts_rot, key=lambda p: p[0])
        xs = [p[0] for p in pts_sorted]
        ys = [p[1] for p in pts_sorted]
    
        for i in range(1, 3):
            dx = xs[i] - xs[i - 1]
            assert abs(dx - pitch) < TOL, f"Hole spacing dx: expected {pitch}, got {dx}"
            assert abs(ys[i] - ys[0]) < TOL, f"Hole Y alignment: expected {ys[0]}, got {ys[i]}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00984033/gpt_generated.stl')
