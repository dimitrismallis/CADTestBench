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
        # --- Step 1: Define an irregular pentagon with shortest bottom horizontal edge ---
        # Points are in CCW order. Bottom edge is p0->p1: horizontal and intentionally shortest.
        pts = [
            (-10.0, 0.0),   # p0
            (-2.0, 0.0),    # p1  bottom edge length = 8.0 (shortest)
            (12.0, 6.0),    # p2
            (7.0, 22.0),    # p3  top-ish
            (-14.0, 14.0),  # p4
        ]
    
        # Compute 2D height of pentagon (extent in Y)
        ys = [p[1] for p in pts]
        pent_h = max(ys) - min(ys)  # expected: 22.0 - 0.0 = 22.0
    
        # Extrude by an amount almost two times the height of the pentagon
        # "almost" -> choose 1.9x
        extrude_h = 1.9 * pent_h  # expected 41.8
    
        # --- Step 2: Sketch the irregular pentagon on XY plane ---
        wp = cq.Workplane("XY").moveTo(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            wp = wp.lineTo(x, y)
        wp = wp.close()
    
        # --- Step 3: Extrude into a pentagonal prism ---
        result = wp.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box Z should be exactly the extrusion height (starts at z=0, extrudes +Z)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Z length: expected {extrude_h}, got {bb.zlen}"
    
        # Y extent should match the original pentagon height (prism does not change XY extents)
        assert abs(bb.ylen - pent_h) < TOL, f"Y length: expected {pent_h}, got {bb.ylen}"
    
        # Top and bottom faces should be planar and parallel to XY; exactly 2 such faces
        assert result.faces("|Z").size() == 2, f"Planar faces parallel to XY (|Z): expected 2, got {result.faces('|Z').size()}"
    
        # A simple extruded pentagon should have exactly 7 faces: 5 side faces + top + bottom
        assert result.faces().size() == 7, f"Total face count: expected 7, got {result.faces().size()}"
    
        # It should have exactly 5 vertical edges (one per vertex)
        assert result.edges("|Z").size() == 5, f"Vertical edge count (|Z): expected 5, got {result.edges('|Z').size()}"
    
        # Volume should be (area of base face) * extrusion height.
        # Take the bottom face area using <Z selector (unique bottom face for this prism).
        bottom_face = result.faces("<Z").val()
        base_area = bottom_face.Area()
        expected_vol = base_area * extrude_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected ~{expected_vol:.6f} (base_area {base_area:.6f} * extrude {extrude_h:.6f}), "
            f"got {actual_vol:.6f}"
        )
    
        # Confirm bottom edge (p0->p1) is shortest among all pentagon edges (2D check).
        def dist(a, b):
            return math.hypot(a[0] - b[0], a[1] - b[1])
    
        edges_2d = [dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        bottom_len = edges_2d[0]
        min_len = min(edges_2d)
        assert abs(bottom_len - min_len) < 1e-9, (
            f"Bottom edge shortest check: expected bottom_len==min_len. "
            f"bottom_len={bottom_len:.6f}, min_len={min_len:.6f}, all={['%.6f'%e for e in edges_2d]}"
        )
    
        # Basic centering sanity: Z center should be at extrude_h/2 (since starts at z=0)
        c = solid.Center()
        assert abs(c.z - extrude_h / 2.0) < TOL, f"Center Z: expected {extrude_h/2.0}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998398/gpt_generated.stl')
