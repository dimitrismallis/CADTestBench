import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 80.0      # long dimension (X)
        width  = 40.0      # short dimension
        thickness = 5.0    # marginal extrusion (thin slab)
    
        # --- Step 1: Floor slab ---
        # Lies flat in XY plane: 80 (X) x 40 (Y) x 5 (Z)
        # Positioned: x centered at 0, y from -40 to 0, z from 0 to 5
        floor_slab = (
            cq.Workplane("XY")
            .box(length, width, thickness, centered=(True, True, False))
            .translate((0, -width/2, 0))
        )
    
        # --- Debug: Step 1 ---
        bb = floor_slab.val().BoundingBox()
        print(f"[Step 1 - Floor slab] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Floor slab] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 1 - Floor slab] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 1 - Floor slab] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 1 - Floor slab] Expected: 80 x 40 x 5, y from -40 to 0, z from 0 to 5")
        vol_floor = floor_slab.val().Volume()
        expected_vol = length * width * thickness
        print(f"[Step 1 - Floor slab] Volume: {vol_floor:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Floor slab] {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - thickness) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Floor slab] y range {'PASS' if abs(bb.ymin - (-width)) < 0.01 and abs(bb.ymax - 0) < 0.01 else 'MISMATCH: y range wrong'}")
        print(f"[Step 1 - Floor slab] z range {'PASS' if abs(bb.zmin - 0) < 0.01 and abs(bb.zmax - thickness) < 0.01 else 'MISMATCH: z range wrong'}")
    
        # --- Step 2: Wall slab ---
        # Stands vertically: 80 (X) x 5 (Y) x 40 (Z)
        # Positioned: x centered at 0, y from 0 to thickness (5), z from thickness (5) to thickness+width (45)
        # The bottom edge of the wall aligns with the top back edge of the floor
        wall_slab = (
            cq.Workplane("XY")
            .box(length, thickness, width, centered=(True, True, False))
            .translate((0, thickness/2, thickness))
        )
    
        # --- Debug: Step 2 ---
        bb2 = wall_slab.val().BoundingBox()
        print(f"[Step 2 - Wall slab] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Wall slab] xmin={bb2.xmin:.2f}, xmax={bb2.xmax:.2f}")
        print(f"[Step 2 - Wall slab] ymin={bb2.ymin:.2f}, ymax={bb2.ymax:.2f}")
        print(f"[Step 2 - Wall slab] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f}")
        print(f"[Step 2 - Wall slab] Expected: 80 x 5 x 40, y from 0 to 5, z from 5 to 45")
        vol_wall = wall_slab.val().Volume()
        print(f"[Step 2 - Wall slab] Volume: {vol_wall:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Wall slab] {'PASS' if abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - thickness) < 0.01 and abs(bb2.zlen - width) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 2 - Wall slab] y range {'PASS' if abs(bb2.ymin - 0) < 0.01 and abs(bb2.ymax - thickness) < 0.01 else 'MISMATCH: y range wrong'}")
        print(f"[Step 2 - Wall slab] z range {'PASS' if abs(bb2.zmin - thickness) < 0.01 and abs(bb2.zmax - (thickness + width)) < 0.01 else 'MISMATCH: z range wrong'}")
    
        # --- Step 3: Combine the two slabs ---
        # The two slabs share only an edge (not a face), so union produces a compound of 2 solids.
        # This is correct — two perpendicular slabs meeting at their elongated edge.
        result = floor_slab.union(wall_slab)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] xmin={bb3.xmin:.2f}, xmax={bb3.xmax:.2f}")
        print(f"[Step 3 - Union] ymin={bb3.ymin:.2f}, ymax={bb3.ymax:.2f}")
        print(f"[Step 3 - Union] zmin={bb3.zmin:.2f}, zmax={bb3.zmax:.2f}")
        print(f"[Step 3 - Union] Expected overall: x=80, y=45, z=45")
        vol_union = result.val().Volume()
        expected_union_vol = 2 * expected_vol
        print(f"[Step 3 - Union] Volume: {vol_union:.2f} (expected: ~{expected_union_vol:.2f})")
        face_count = result.faces().size()
        solids_count = result.solids().size()
        print(f"[Step 3 - Union] Face count: {face_count}")
        print(f"[Step 3 - Union] Solids count: {solids_count} (expected: 2, edge-only contact cannot fuse into 1)")
        print(f"[Step 3 - Union] x range {'PASS' if abs(bb3.xlen - length) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Union] y range {'PASS' if abs(bb3.ymin - (-width)) < 0.01 and abs(bb3.ymax - thickness) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Union] z range {'PASS' if abs(bb3.zmin - 0) < 0.01 and abs(bb3.zmax - (thickness + width)) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ymin - (-width)) < TOL, \
            f"Y min: expected {-width}, got {bb_f.ymin}"
        assert abs(bb_f.ymax - thickness) < TOL, \
            f"Y max: expected {thickness}, got {bb_f.ymax}"
        assert abs(bb_f.zmin - 0) < TOL, \
            f"Z min: expected 0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - (thickness + width)) < TOL, \
            f"Z max: expected {thickness + width}, got {bb_f.zmax}"
    
        # Volume: two non-overlapping slabs sharing only an edge
        vol_f = result.val().Volume()
        assert abs(vol_f - 2 * expected_vol) / (2 * expected_vol) < 0.01, \
            f"Volume: expected ~{2*expected_vol:.1f}, got {vol_f:.1f}"
    
        # Solids: two slabs share only an edge, so they remain as 2 separate solids in a compound
        solids_count_f = result.solids().size()
        assert solids_count_f == 2, \
            f"Expected 2 solids (edge-only contact), got {solids_count_f}"
    
        # Planar faces: each box has 6 faces, two boxes = 12 planar faces total (no shared faces)
        planar_faces = result.faces("%Plane").size()
        print(f"[Final] Planar faces: {planar_faces}")
        assert planar_faces >= 10, \
            f"Expected at least 10 planar faces, got {planar_faces}"
    
        # Floor slab interior point should be inside result
        floor_interior = cq.Vector(0, -width/2, thickness/2)
        assert result.val().isInside(floor_interior), \
            f"Floor interior point {floor_interior} should be inside result"
    
        # Wall slab interior point should be inside result
        wall_interior = cq.Vector(0, thickness/2, thickness + width/2)
        assert result.val().isInside(wall_interior), \
            f"Wall interior point {wall_interior} should be inside result"
    
        # The shared elongated edge runs along X at y=0, z=5
        # Points just inside each slab near the shared edge should be inside
        near_edge_floor = cq.Vector(0, -0.1, thickness - 0.1)
        near_edge_wall  = cq.Vector(0,  0.1, thickness + 0.1)
        assert result.val().isInside(near_edge_floor), \
            f"Point near shared edge in floor {near_edge_floor} should be inside"
        assert result.val().isInside(near_edge_wall), \
            f"Point near shared edge in wall {near_edge_wall} should be inside"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Volume={vol_f:.2f}, BBox x={bb_f.xlen:.2f}, y={bb_f.ylen:.2f}, z={bb_f.zlen:.2f}")
        print(f"[Final] Floor slab: flat in XY, Wall slab: vertical, joined at elongated edge along X at y=0, z=5")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00002221/gpt_generated.stl')
