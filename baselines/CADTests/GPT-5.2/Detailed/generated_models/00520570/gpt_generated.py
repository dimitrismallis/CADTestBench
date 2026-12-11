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
        # --- Parameters (convert meters to mm) ---
        base_w_m = 0.767871
        top_w_m  = 1.04978
        height_m = 0.576632
        length_m = 0.012814
    
        base_w = base_w_m * 1000.0
        top_w  = top_w_m * 1000.0
        height = height_m * 1000.0
        length = length_m * 1000.0
    
        # --- Step 1: Create 2D isosceles trapezoid profile in XY ---
        # X = width direction, Y = height direction.
        # Bottom base at y=-h/2 has width=base_w, top base at y=+h/2 has width=top_w.
        xbb = base_w / 2.0
        xbt = top_w / 2.0
        yb = -height / 2.0
        yt =  height / 2.0
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-xbb, yb)
            .lineTo( xbb, yb)
            .lineTo( xbt, yt)
            .lineTo(-xbt, yt)
            .close()
        )
    
        # --- Step 2: Extrude along +Z then translate to center about Z=0 ---
        result = profile.extrude(length).translate((0, 0, -length / 2.0))
    
        # --- Step 3: Rotation/orientation and translation adjustments ---
        # Prompt does not provide explicit rotation angles / translation vectors beyond being centered.
        result = result
    
        # --- Final object verification ---
        TOL = 1e-2  # 0.01 mm
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - top_w) < TOL, f"X length: expected {top_w:.5f} mm, got {bb.xlen:.5f} mm"
        assert abs(bb.ylen - height) < TOL, f"Y length: expected {height:.5f} mm, got {bb.ylen:.5f} mm"
        assert abs(bb.zlen - length) < TOL, f"Z length: expected {length:.5f} mm, got {bb.zlen:.5f} mm"
    
        # Centroid check:
        # For a trapezoid with parallel sides b (bottom) and a (top) separated by height h,
        # centroid distance from bottom base is: y = h*(b + 2a)/(3*(a + b))
        # Our coordinate system has bottom at y=-h/2, so expected centroid Y is:
        a = top_w
        b = base_w
        h = height
        y_from_bottom = h * (b + 2.0 * a) / (3.0 * (a + b))
        expected_cy = (-h / 2.0) + y_from_bottom
    
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected ~0, got {c.x:.6f}"
        assert abs(c.y - expected_cy) < TOL, f"Center Y: expected {expected_cy:.6f}, got {c.y:.6f}"
        assert abs(c.z) < TOL, f"Center Z: expected ~0, got {c.z:.6f}"
    
        # Volume check: area(trapezoid) * length
        area = (base_w + top_w) / 2.0 * height
        expected_vol = area * length
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, (
            f"Volume: expected {expected_vol:.3f} mm^3, got {actual_vol:.3f} mm^3 (rel err {rel_err:.2e})"
        )
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces('%Plane').size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces('%Cylinder').size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520570/gpt_generated.stl')
