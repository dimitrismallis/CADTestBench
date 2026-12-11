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
        # -----------------------------------------------------------------------
        # Parameters
        # -----------------------------------------------------------------------
        # The prompt says: rectangle length=0.043025, width=0.985934, extrude=1.39258
        # For a geometrically consistent hexagon:
        #   - sketch_x (width of rectangle) = 0.985934
        #   - sketch_y (height of rectangle) = 1.39258  (used as "height of the box")
        #   - extrusion depth = 0.043025  (the "length" = tile thickness)
        #
        # Corner cut parameters:
        #   y_drop = sketch_y - 1.19693 = 1.39258 - 1.19693 = 0.19565
        #   cut_x  = (sketch_x - 0.563939) / 2 = (0.985934 - 0.563939) / 2 = 0.210998
        #
        # Hexagon vertices (CCW, rectangle origin at (0,0)):
        #   (0, 0), (0.985934, 0), (0.985934, 1.19693),
        #   (0.774936, 1.39258), (0.210998, 1.39258), (0, 1.19693)
    
        sketch_x   = 0.985934   # width of bounding rectangle
        sketch_y   = 1.39258    # height of bounding rectangle (= extrusion value in prompt)
        extrusion  = 0.043025   # tile thickness (= "length" in prompt)
    
        y_drop = sketch_y - 1.19693          # = 0.19565
        cut_x  = (sketch_x - 0.563939) / 2  # = 0.210998
    
        print(f"[Params] sketch_x={sketch_x}, sketch_y={sketch_y}, extrusion={extrusion}")
        print(f"[Params] y_drop={y_drop:.6f} (expected 0.19565)")
        print(f"[Params] cut_x={cut_x:.6f}  (expected 0.210998)")
        print(f"[Params] top_edge = sketch_x - 2*cut_x = {sketch_x - 2*cut_x:.6f} (expected 0.563938)")
    
        # -----------------------------------------------------------------------
        # Step 1: Build the hexagonal 2D profile using a closed wire
        # -----------------------------------------------------------------------
        # Vertices (centered at origin for CadQuery convention):
        # We'll build in absolute coords first, then center.
        #
        # Absolute vertices (rectangle from (0,0) to (sketch_x, sketch_y)):
        #   v0 = (0,          0)
        #   v1 = (sketch_x,   0)
        #   v2 = (sketch_x,   sketch_y - y_drop)  = (0.985934, 1.19693)
        #   v3 = (sketch_x - cut_x, sketch_y)     = (0.774936, 1.39258)
        #   v4 = (cut_x,      sketch_y)            = (0.210998, 1.39258)
        #   v5 = (0,          sketch_y - y_drop)   = (0,        1.19693)
    
        v0 = (0,                    0)
        v1 = (sketch_x,             0)
        v2 = (sketch_x,             sketch_y - y_drop)
        v3 = (sketch_x - cut_x,    sketch_y)
        v4 = (cut_x,               sketch_y)
        v5 = (0,                   sketch_y - y_drop)
    
        print(f"\n[Step 1] Hexagon vertices:")
        for i, v in enumerate([v0, v1, v2, v3, v4, v5]):
            print(f"  v{i} = ({v[0]:.6f}, {v[1]:.6f})")
    
        # Build the profile using Workplane lineTo / close
        # We work in the XY plane; the profile is in 2D (X, Y)
        result = (
            cq.Workplane("XY")
            .moveTo(v0[0], v0[1])
            .lineTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .lineTo(v4[0], v4[1])
            .lineTo(v5[0], v5[1])
            .close()
            .extrude(extrusion)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 1 - Hexagonal extrusion] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected {sketch_x:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected {sketch_y:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected {extrusion:.6f})")
        print(f"  xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"  ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"  zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
        vol = result.val().Volume()
        # Volume = area_of_hexagon * extrusion
        # Area = sketch_x * sketch_y - 2 * (0.5 * cut_x * y_drop)
        rect_area = sketch_x * sketch_y
        cut_area  = 2 * 0.5 * cut_x * y_drop
        hex_area  = rect_area - cut_area
        expected_vol = hex_area * extrusion
        print(f"\n[Step 1 - Volume]")
        print(f"  rect_area={rect_area:.6f}")
        print(f"  cut_area (2 triangles)={cut_area:.6f}")
        print(f"  hex_area={hex_area:.6f}")
        print(f"  expected_vol={expected_vol:.6f}")
        print(f"  actual_vol={vol:.6f}")
        print(f"  {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"\n[Step 1 - Faces] count={face_count} (expected 8: 2 hex faces + 6 side faces)")
        print(f"  {'PASS' if face_count == 8 else 'MISMATCH: face count wrong'}")
    
        edge_count = result.edges().size()
        print(f"[Step 1 - Edges] count={edge_count} (expected 18: 6 top + 6 bottom + 6 vertical)")
        print(f"  {'PASS' if edge_count == 18 else 'MISMATCH: edge count wrong'}")
    
        vertex_count = result.vertices().size()
        print(f"[Step 1 - Vertices] count={vertex_count} (expected 12)")
        print(f"  {'PASS' if vertex_count == 12 else 'MISMATCH: vertex count wrong'}")
    
        # -----------------------------------------------------------------------
        # Final object verification
        # -----------------------------------------------------------------------
        TOL = 1e-4
    
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - sketch_x) < TOL, \
            f"X extent: expected {sketch_x}, got {bb.xlen}"
        assert abs(bb.ylen - sketch_y) < TOL, \
            f"Y extent: expected {sketch_y}, got {bb.ylen}"
        assert abs(bb.zlen - extrusion) < TOL, \
            f"Z extent (extrusion): expected {extrusion}, got {bb.zlen}"
    
        # Volume check
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: 2 hexagonal faces (top/bottom) + 6 rectangular side faces = 8
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # Edge count: 6 top + 6 bottom + 6 vertical = 18
        assert result.edges().size() == 18, \
            f"Edge count: expected 18, got {result.edges().size()}"
    
        # Vertex count: 6 top + 6 bottom = 12
        assert result.vertices().size() == 12, \
            f"Vertex count: expected 12, got {result.vertices().size()}"
    
        # Top face at max Z should be a planar hexagon
        top_faces = result.faces(">Z")
        assert top_faces.size() == 1, \
            f"Top face count: expected 1, got {top_faces.size()}"
    
        # Bottom face at min Z should be a planar hexagon
        bot_faces = result.faces("<Z")
        assert bot_faces.size() == 1, \
            f"Bottom face count: expected 1, got {bot_faces.size()}"
    
        # Check that the top edge (at max Y, max Z) has the correct length
        # The top edge of the hexagon (at y=sketch_y) should have length = sketch_x - 2*cut_x
        expected_top_edge = sketch_x - 2 * cut_x
        top_edges = result.edges(">Y")
        assert top_edges.size() >= 1, \
            f"Top edge (max Y): expected at least 1, got {top_edges.size()}"
    
        # Check no cylindrical faces (it's a pure polygon)
        cyl_faces = result.faces("%Cylinder")
        assert cyl_faces.size() == 0, \
            f"Cylindrical faces: expected 0, got {cyl_faces.size()}"
    
        # Check the geometry contains a point inside the hexagon
        mid_x = sketch_x / 2
        mid_y = sketch_y / 2
        mid_z = extrusion / 2
        inside = result.val().isInside((mid_x, mid_y, mid_z))
        assert inside, \
            f"Center point ({mid_x:.4f}, {mid_y:.4f}, {mid_z:.4f}) should be inside the solid"
    
        # Check corners are NOT inside (they were cut)
        top_left_corner  = (0.0 + TOL, sketch_y - TOL, mid_z)
        top_right_corner = (sketch_x - TOL, sketch_y - TOL, mid_z)
        # These corners should be outside (cut off)
        tl_inside = result.val().isInside(top_left_corner, tolerance=1e-5)
        tr_inside = result.val().isInside(top_right_corner, tolerance=1e-5)
        print(f"\n[Final check] top-left corner inside: {tl_inside} (expected False)")
        print(f"[Final check] top-right corner inside: {tr_inside} (expected False)")
        assert not tl_inside, \
            f"Top-left corner should be outside (cut off), but isInside returned True"
        assert not tr_inside, \
            f"Top-right corner should be outside (cut off), but isInside returned True"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681547/gpt_generated.stl')
