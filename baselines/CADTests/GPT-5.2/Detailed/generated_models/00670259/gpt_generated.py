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
        # --- Parameters (meters) ---
        length_m = 0.06   # along X
        width_m  = 0.06   # along Y
        height_m = 0.75   # along Z (extrusion height)
        pad_m    = 0.0045 # inside padding on all sides (wall thickness)
    
        # --- Unit conversion (to mm) ---
        mm = 1000.0
        L = length_m * mm
        W = width_m  * mm
        H = height_m * mm
        t = pad_m    * mm
    
        assert 2*t < L and 2*t < W, "Padding too large relative to outer dimensions"
    
        # --- Step 1: Create outer rectangular prism ---
        outer = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # --- Step 2: Cut inner void to form pipe (through full height) ---
        inner_L = L - 2*t
        inner_W = W - 2*t
    
        result = (
            outer
            .faces(">Z").workplane()
            .rect(inner_L, inner_W)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.01  # mm tolerance
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X: expected {L} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - W) < TOL, f"Overall Y: expected {W} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - H) < TOL, f"Overall Z: expected {H} mm, got {bb.zlen} mm"
        assert abs(bb.zmin - 0.0) < TOL, f"Base at Z=0: expected zmin 0, got {bb.zmin}"
    
        # Centering: should be centered in X and Y, and at H/2 in Z (since base at Z=0)
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - H/2.0) < TOL, f"Center Z: expected {H/2.0}, got {c.z}"
    
        # Face type checks: only planar faces (rectangular pipe)
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        # Planar faces: rectangular tube has 10 planar faces:
        # 4 outer sides + 4 inner sides + top ring + bottom ring = 10
        n_plane = result.faces("%Plane").size()
        assert n_plane == 10, f"Planar faces: expected 10, got {n_plane}"
    
        # Volume check: V = (L*W - inner_L*inner_W) * H
        expected_vol = (L*W - inner_L*inner_W) * H
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Wall thickness check (indirect): compute inner area from volume/H then infer inner dimensions
        inner_area_from_vol = (L*W) - (actual_vol / H)
        assert abs(inner_area_from_vol - (inner_L*inner_W)) < 1e-6, (
            f"Inner area: expected {inner_L*inner_W}, got {inner_area_from_vol}"
        )
    
        # Sanity containment: point inside void should be outside solid, point in wall should be inside solid
        # Inside void at mid-height
        assert not solid.isInside((0, 0, H/2.0), tolerance=1e-6), "Void containment: expected center point to be outside solid"
        # Inside wall region
        assert solid.isInside((L/2.0 - t/2.0, 0, H/2.0), tolerance=1e-6), "Wall containment: expected point in wall to be inside solid"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670259/gpt_generated.stl')
