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
        d_bulb = 0.15
        r_bulb = d_bulb / 2.0
        h_bulb = 0.0375
    
        stem_len = 0.691425
        stem_w = 0.093715
        stem_h = 0.02625  # slightly less than bulb height
    
        # --- Step 1: Bulb (small cylinder) ---
        bulb = cq.Workplane("XY").circle(r_bulb).extrude(h_bulb)
    
        # --- Step 2: Stem (rectangular prism) ---
        # Tangent start at Y = +r_bulb, extend in +Y by stem_len, centered in X.
        stem_center_y = r_bulb + stem_len / 2.0
        stem = (
            cq.Workplane("XY")
            .center(0, stem_center_y)
            .rect(stem_w, stem_len)  # (X width, Y length)
            .extrude(stem_h)
        )
    
        result = bulb.union(stem)
    
        # --- Step 3: Rotate entire assembly for proper orientation ---
        # Rotation -90° about X: (x,y,z) -> (x, z, -y)
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # --- Final object verification ---
        TOL = 5e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected bounds using the rotation mapping.
        # Pre-rotation bounds:
        #   X in [-d_bulb/2, +d_bulb/2] since bulb dominates width
        #   Y in [-r_bulb, r_bulb + stem_len]
        #   Z in [0, h_bulb]
        # After rotation (x,y,z)->(x,z,-y):
        #   X' in same as X
        #   Y' in [0, h_bulb]
        #   Z' in [-(r_bulb + stem_len), +r_bulb]
        exp_xlen = max(d_bulb, stem_w)
        exp_ylen = h_bulb
        exp_zlen = stem_len + 2 * r_bulb
    
        exp_ymin, exp_ymax = 0.0, h_bulb
        exp_zmin, exp_zmax = -(r_bulb + stem_len), r_bulb
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"BB xlen: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"BB ylen: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"BB zlen: expected {exp_zlen}, got {bb.zlen}"
    
        assert abs(bb.ymin - exp_ymin) < TOL, f"BB ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"BB ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - exp_zmin) < TOL, f"BB zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"BB zmax: expected {exp_zmax}, got {bb.zmax}"
    
        # Volume = bulb cylinder + stem prism (tangent contact => ~0 overlap volume)
        vol_bulb = math.pi * (r_bulb ** 2) * h_bulb
        vol_stem = stem_len * stem_w * stem_h
        exp_vol = vol_bulb + vol_stem
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-3, f"Volume: expected {exp_vol}, got {actual_vol}"
    
        # One cylindrical face (bulb outer wall)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (bulb outer wall), got {cyl_faces}"
    
        # Planar faces: ensure a reasonable minimum (bulb caps + stem prism faces)
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces >= 8, f"Planar faces: expected at least 8, got {plane_faces}"
    
        # Symmetry about X=0
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox x: expected ~0, got {cbb.x}"
    
        # Containment checks in rotated orientation:
        # Bulb center after rotation: original (0,0,h_bulb/2) -> (0, h_bulb/2, -0) => (0,h/2,0)
        assert solid.isInside((0, h_bulb / 2, 0.0), tolerance=1e-6), "Containment: expected point inside bulb"
        # Point beyond stem far end in -Z direction should be outside
        assert not solid.isInside((0, h_bulb / 2, exp_zmin - 0.01), tolerance=1e-6), (
            "Containment: expected point outside beyond stem"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520699/gpt_generated.stl')
