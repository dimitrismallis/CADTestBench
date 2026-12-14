import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Irregular pentagon vertices (in order, CCW when viewed from +Z)
        # Bottom edge (V0->V1) must be the shortest edge
        vertices = [
            (-2, 0),   # V0: bottom-left
            ( 2, 0),   # V1: bottom-right
            ( 4, 5),   # V2: right
            ( 1, 8),   # V3: top
            (-3, 6),   # V4: left
        ]
    
        # Compute edge lengths for verification
        n = len(vertices)
        edge_lengths = []
        for i in range(n):
            x1, y1 = vertices[i]
            x2, y2 = vertices[(i + 1) % n]
            length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            edge_lengths.append(length)
    
        print(f"[Params] Pentagon vertices: {vertices}")
        print(f"[Params] Edge lengths: {[f'{l:.3f}' for l in edge_lengths]}")
        print(f"[Params] Bottom edge (V0->V1) length: {edge_lengths[0]:.3f}")
        print(f"[Params] Min edge length: {min(edge_lengths):.3f}")
        print(f"[Params] Bottom edge is shortest: {edge_lengths[0] == min(edge_lengths)}")
    
        # Pentagon height (Y extent)
        ys = [v[1] for v in vertices]
        pent_height = max(ys) - min(ys)
        extrude_depth = pent_height * 1.85  # "almost two times" the height
        print(f"[Params] Pentagon height (Y extent): {pent_height:.3f}")
        print(f"[Params] Extrusion depth (1.85 × height): {extrude_depth:.3f}")
    
        # Compute pentagon area using shoelace formula (manual, step by step)
        area_sum = 0.0
        for i in range(n):
            x1, y1 = vertices[i]
            x2, y2 = vertices[(i + 1) % n]
            cross = x1 * y2 - x2 * y1
            area_sum += cross
            print(f"  Shoelace i={i}: ({x1},{y1})->({x2},{y2}): cross={cross:.2f}, running sum={area_sum:.2f}")
        pent_area = abs(area_sum) / 2.0
        print(f"[Params] Pentagon area (shoelace): {pent_area:.3f}")
        expected_vol = pent_area * extrude_depth
        print(f"[Params] Expected volume: {expected_vol:.3f}")
    
        # --- Step 1: Build the pentagon using Sketch API ---
        # Use Sketch for reliable polygon creation
        sketch = (
            cq.Sketch()
            .polygon(vertices, mode="a")
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch created with polygon")
    
        # --- Step 2: Extrude the pentagon profile ---
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vert_count = result.vertices().size()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.3f}, {bb.xmax:.3f}] xlen={bb.xlen:.3f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.3f}, {bb.ymax:.3f}] ylen={bb.ylen:.3f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.3f}, {bb.zmax:.3f}] zlen={bb.zlen:.3f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.3f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] Volume ratio (actual/expected): {vol/expected_vol:.4f}")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 7 for pentagonal prism)")
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected: 15)")
        print(f"[Step 2 - Extrude] Vertex count: {vert_count} (expected: 10)")
        print(f"[Step 2 - Extrude] Extrusion depth check: zlen={bb.zlen:.3f}, expected={extrude_depth:.3f}")
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 7 else f'MISMATCH: expected 7, got {face_count}'}")
        print(f"[Step 2 - Extrude] Edge count {'PASS' if edge_count == 15 else f'MISMATCH: expected 15, got {edge_count}'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol)/expected_vol < 0.01 else f'MISMATCH: expected {expected_vol:.2f}, got {vol:.2f}'}")
    
        # --- Step 3: Check face types ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 3 - Face Types] Planar faces: {planar_faces} (expected: 7)")
        print(f"[Step 3 - Face Types] {'PASS' if planar_faces == 7 else f'MISMATCH: expected 7, got {planar_faces}'}")
    
        # --- Step 4: Check top and bottom faces ---
        top_face_count = result.faces(">Z").size()
        bot_face_count = result.faces("<Z").size()
        print(f"[Step 4 - Cap Faces] Top face count: {top_face_count} (expected: 1)")
        print(f"[Step 4 - Cap Faces] Bottom face count: {bot_face_count} (expected: 1)")
        print(f"[Step 4 - Cap Faces] {'PASS' if top_face_count == 1 and bot_face_count == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xmin - (-3)) < TOL, f"xmin: expected -3, got {bb.xmin}"
        assert abs(bb.xmax - 4) < TOL, f"xmax: expected 4, got {bb.xmax}"
        assert abs(bb.xlen - 7) < TOL, f"xlen: expected 7, got {bb.xlen}"
        assert abs(bb.ymin - 0) < TOL, f"ymin: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - 8) < TOL, f"ymax: expected 8, got {bb.ymax}"
        assert abs(bb.ylen - 8) < TOL, f"ylen: expected 8, got {bb.ylen}"
        assert abs(bb.zmin - 0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zlen - extrude_depth) < TOL, f"zlen: expected {extrude_depth}, got {bb.zlen}"
    
        # Face count: pentagonal prism = 5 side faces + 2 cap faces = 7
        assert result.faces().size() == 7, f"Face count: expected 7, got {result.faces().size()}"
    
        # Edge count: pentagonal prism = 5 bottom + 5 top + 5 vertical = 15
        assert result.edges().size() == 15, f"Edge count: expected 15, got {result.edges().size()}"
    
        # Vertex count: pentagonal prism = 5 bottom + 5 top = 10
        assert result.vertices().size() == 10, f"Vertex count: expected 10, got {result.vertices().size()}"
    
        # Volume check
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Bottom edge is shortest
        assert edge_lengths[0] == min(edge_lengths), \
            f"Bottom edge ({edge_lengths[0]:.3f}) is not the shortest (min={min(edge_lengths):.3f})"
    
        # Extrusion is "almost 2x" the pentagon height (between 1.5x and 2.0x)
        ratio = extrude_depth / pent_height
        assert 1.5 <= ratio < 2.0, \
            f"Extrusion ratio: expected between 1.5 and 2.0, got {ratio:.3f}"
    
        # All faces are planar (no curved faces in a prism)
        assert result.faces("%Plane").size() == 7, \
            f"All faces should be planar: expected 7, got {result.faces('%Plane').size()}"
    
        # Extrusion direction: solid extends in +Z
        assert bb.zmin >= -TOL, f"Solid should start at z=0, got zmin={bb.zmin}"
        assert bb.zmax > 0, f"Solid should extend in +Z, got zmax={bb.zmax}"
    
        # Top and bottom faces exist
        assert result.faces(">Z").size() == 1, f"Top face: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face: expected 1, got {result.faces('<Z').size()}"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998398/gpt_generated.stl')
