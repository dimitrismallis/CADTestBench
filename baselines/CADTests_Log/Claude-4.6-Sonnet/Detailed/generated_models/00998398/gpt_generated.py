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
        extrude_length  = 0.75
        mid_length      = 0.234841
        bottom_length   = 0.11742
        mid_height      = 0.280088   # not directly used in vertex coords but kept for reference
        top_height      = 0.204477
        bottom_height   = 0.279461
        mid_shift       = 0.004644
        bottom_shift    = 0.002349
    
        # --- Step 1: Compute pentagon vertices ---
        # Top vertex
        v_top   = (0,                                    top_height)
        # Middle left
        v_ml    = (-mid_length/2 + mid_shift,            0)
        # Bottom left
        v_bl    = (-bottom_length/2 + bottom_shift,      -bottom_height)
        # Bottom right
        v_br    = ( bottom_length/2 + bottom_shift,      -bottom_height)
        # Middle right
        v_mr    = ( mid_length/2 + mid_shift,             0)
    
        print(f"[Step 1 - Vertices]")
        print(f"  Top:          {v_top}")
        print(f"  Middle Left:  {v_ml}")
        print(f"  Bottom Left:  {v_bl}")
        print(f"  Bottom Right: {v_br}")
        print(f"  Middle Right: {v_mr}")
    
        # Compute bottom edge length (shortest edge)
        bottom_edge_len = math.dist(v_bl, v_br)
        print(f"  Bottom edge length: {bottom_edge_len:.6f} (expected ~{bottom_length:.6f})")
        print(f"  [Step 1] {'PASS' if abs(bottom_edge_len - bottom_length) < 0.001 else 'MISMATCH: bottom edge length'}")
    
        # Pentagon bounding box in 2D
        all_x = [v_top[0], v_ml[0], v_bl[0], v_br[0], v_mr[0]]
        all_y = [v_top[1], v_ml[1], v_bl[1], v_br[1], v_mr[1]]
        pent_width  = max(all_x) - min(all_x)
        pent_height = max(all_y) - min(all_y)
        print(f"  Pentagon 2D bounding box: width={pent_width:.6f}, height={pent_height:.6f}")
        print(f"  Expected height = top_height + bottom_height = {top_height + bottom_height:.6f}")
    
        # --- Step 2: Sketch the irregular pentagon ---
        # Draw: top -> middle_right -> bottom_right -> bottom_left -> middle_left -> close (back to top)
        result = (
            cq.Workplane("XY")
            .moveTo(v_top[0], v_top[1])
            .lineTo(v_mr[0],  v_mr[1])
            .lineTo(v_br[0],  v_br[1])
            .lineTo(v_bl[0],  v_bl[1])
            .lineTo(v_ml[0],  v_ml[1])
            .close()
        )
    
        # --- Debug: Step 2 ---
        wire_count = result.wires().size()
        print(f"\n[Step 2 - Pentagon Sketch]")
        print(f"  Wire count: {wire_count} (expected: 1)")
        print(f"  [Step 2] {'PASS' if wire_count == 1 else 'MISMATCH: wire count'}")
    
        # --- Step 3: Extrude the pentagon ---
        result = result.extrude(extrude_length)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"\n[Step 3 - Extruded Prism]")
        print(f"  BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"               y=[{bb.ymin:.4f}, {bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"               z=[{bb.zmin:.4f}, {bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        print(f"  Expected xlen ~ {pent_width:.4f}")
        print(f"  Expected ylen ~ {pent_height:.4f}")
        print(f"  Expected zlen = {extrude_length:.4f}")
        print(f"  Volume: {vol:.6f}")
        print(f"  Face count: {face_count} (expected: 7 for pentagonal prism)")
        print(f"  Edge count: {edge_count} (expected: 15 for pentagonal prism)")
        print(f"  Vertex count: {vertex_count} (expected: 10 for pentagonal prism)")
    
        # Approximate area of pentagon using shoelace formula
        verts_2d = [v_top, v_mr, v_br, v_bl, v_ml]
        n = len(verts_2d)
        area_2d = 0.0
        for i in range(n):
            x1, y1 = verts_2d[i]
            x2, y2 = verts_2d[(i+1) % n]
            area_2d += (x1 * y2 - x2 * y1)
        area_2d = abs(area_2d) / 2.0
        expected_vol = area_2d * extrude_length
        print(f"  Pentagon area (shoelace): {area_2d:.6f}")
        print(f"  Expected volume: {expected_vol:.6f}")
        print(f"  Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        print(f"  xlen match: {'PASS' if abs(bb.xlen - pent_width) < 0.001 else 'MISMATCH'}")
        print(f"  ylen match: {'PASS' if abs(bb.ylen - pent_height) < 0.001 else 'MISMATCH'}")
        print(f"  zlen match: {'PASS' if abs(bb.zlen - extrude_length) < 0.001 else 'MISMATCH'}")
        print(f"  Face count: {'PASS' if face_count == 7 else 'MISMATCH'}")
        print(f"  Edge count: {'PASS' if edge_count == 15 else 'MISMATCH'}")
        print(f"  Vertex count: {'PASS' if vertex_count == 10 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        TOL_VOL = 0.01  # 1% tolerance
    
        # Bounding box checks
        assert abs(bb.xlen - pent_width) < TOL, \
            f"X extent: expected {pent_width:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - pent_height) < TOL, \
            f"Y extent: expected {pent_height:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrude_length) < TOL, \
            f"Z extent (extrude): expected {extrude_length:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < TOL_VOL, \
            f"Volume: expected ~{expected_vol:.6f}, got {vol:.6f}"
    
        # Topology checks for a pentagonal prism
        assert face_count == 7, \
            f"Face count: expected 7 (2 pentagons + 5 rectangles), got {face_count}"
        assert edge_count == 15, \
            f"Edge count: expected 15, got {edge_count}"
        assert vertex_count == 10, \
            f"Vertex count: expected 10, got {vertex_count}"
    
        # Bottom edge length check (shortest edge of pentagon)
        # The bottom edge should be bottom_length long
        assert abs(bottom_edge_len - bottom_length) < TOL, \
            f"Bottom edge length: expected {bottom_length:.6f}, got {bottom_edge_len:.6f}"
    
        # Extrude is "almost two times" the pentagon height
        pent_total_height = top_height + bottom_height
        ratio = extrude_length / pent_total_height
        assert 1.0 < ratio < 2.5, \
            f"Extrude/pentagon-height ratio: expected between 1.0 and 2.5, got {ratio:.4f}"
    
        # Z range: extrusion starts at 0, ends at extrude_length
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - extrude_length) < TOL, \
            f"Z max: expected {extrude_length:.6f}, got {bb.zmax:.6f}"
    
        # Pentagon Y range: from -bottom_height to top_height
        assert abs(bb.ymin - (-bottom_height)) < TOL, \
            f"Y min: expected {-bottom_height:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - top_height) < TOL, \
            f"Y max: expected {top_height:.6f}, got {bb.ymax:.6f}"
    
        # Check that a point inside the prism is actually inside
        centroid_x = sum(all_x) / 5
        centroid_y = sum(all_y) / 5
        inside_pt = (centroid_x, centroid_y, extrude_length / 2)
        solid_shape = result.val()
        assert solid_shape.isInside(inside_pt), \
            f"Centroid point {inside_pt} should be inside the prism"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998398/gpt_generated.stl')
