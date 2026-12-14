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
        base = 60.0       # base of right-angled triangle (along X)
        height = 130.0    # height of right-angled triangle (along Y), ~2.17x base
        thickness = 8.0   # wall thickness of the hollow rack
        depth = 15.0      # extrusion depth (Z)
    
        # Outer triangle vertices (right angle at origin)
        # V0 = (0, 0)  -> right angle corner
        # V1 = (base, 0) -> bottom-right corner
        # V2 = (0, height) -> top-left corner
        outer_pts = [(0.0, 0.0), (base, 0.0), (0.0, height)]
    
        # --- Step 1: Compute inner triangle vertices ---
        # Offset each edge inward by `thickness` to get the hollow interior boundary.
    
        def offset_line(p1, p2, d):
            """Return (a, b, c) for line ax+by=c offset inward by d from edge p1->p2."""
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            length = math.sqrt(dx*dx + dy*dy)
            # Inward normal (pointing left of direction p1->p2 for CCW polygon)
            nx = -dy / length
            ny = dx / length
            # Offset point
            ox = p1[0] + nx * d
            oy = p1[1] + ny * d
            # Line equation: nx*(x - ox) + ny*(y - oy) = 0 => nx*x + ny*y = nx*ox + ny*oy
            c = nx * ox + ny * oy
            return (nx, ny, c)
    
        def intersect_lines(l1, l2):
            """Intersect two lines given as (a, b, c) where ax+by=c."""
            a1, b1, c1 = l1
            a2, b2, c2 = l2
            det = a1 * b2 - a2 * b1
            x = (c1 * b2 - c2 * b1) / det
            y = (a1 * c2 - a2 * c1) / det
            return (x, y)
    
        # Outer triangle is CCW: (0,0) -> (60,0) -> (0,130) -> back
        # Offset each edge inward (left of CCW direction = inward)
        l0 = offset_line(outer_pts[0], outer_pts[1], thickness)  # bottom edge
        l1 = offset_line(outer_pts[1], outer_pts[2], thickness)  # hypotenuse
        l2 = offset_line(outer_pts[2], outer_pts[0], thickness)  # left edge
    
        # Inner vertices are intersections of adjacent offset lines
        inner_v0 = intersect_lines(l2, l0)  # corner at right angle (0,0)
        inner_v1 = intersect_lines(l0, l1)  # corner at (base, 0)
        inner_v2 = intersect_lines(l1, l2)  # corner at (0, height)
    
        print(f"[Step 1 - Inner vertices]")
        print(f"  Outer: {outer_pts}")
        print(f"  Inner V0 (right angle): ({inner_v0[0]:.3f}, {inner_v0[1]:.3f})")
        print(f"  Inner V1 (base corner): ({inner_v1[0]:.3f}, {inner_v1[1]:.3f})")
        print(f"  Inner V2 (height corner): ({inner_v2[0]:.3f}, {inner_v2[1]:.3f})")
        inner_base = inner_v1[0] - inner_v0[0]
        inner_height = inner_v2[1] - inner_v0[1]
        print(f"  Inner base approx: {inner_base:.3f} (expected < {base})")
        print(f"  Inner height approx: {inner_height:.3f} (expected < {height})")
        print(f"  {'PASS' if inner_base < base and inner_height < height else 'MISMATCH: inner not smaller'}")
    
        # --- Step 2: Build wires ---
        outer_wire = (
            cq.Workplane("XY")
            .moveTo(outer_pts[0][0], outer_pts[0][1])
            .lineTo(outer_pts[1][0], outer_pts[1][1])
            .lineTo(outer_pts[2][0], outer_pts[2][1])
            .close()
        )
    
        inner_wire = (
            cq.Workplane("XY")
            .moveTo(inner_v0[0], inner_v0[1])
            .lineTo(inner_v1[0], inner_v1[1])
            .lineTo(inner_v2[0], inner_v2[1])
            .close()
        )
    
        print(f"\n[Step 2 - Wires created]")
        print(f"  Outer wire edges: {outer_wire.edges().size()}")
        print(f"  Inner wire edges: {inner_wire.edges().size()}")
        print(f"  {'PASS' if outer_wire.edges().size() == 3 and inner_wire.edges().size() == 3 else 'MISMATCH: edge count'}")
    
        # --- Step 3: Extrude outer triangle ---
        outer_solid = (
            cq.Workplane("XY")
            .moveTo(outer_pts[0][0], outer_pts[0][1])
            .lineTo(outer_pts[1][0], outer_pts[1][1])
            .lineTo(outer_pts[2][0], outer_pts[2][1])
            .close()
            .extrude(depth)
        )
    
        bb = outer_solid.val().BoundingBox()
        vol_outer = outer_solid.val().Volume()
        expected_outer_vol = 0.5 * base * height * depth
        print(f"\n[Step 3 - Outer solid extruded]")
        print(f"  BBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"  Volume: {vol_outer:.2f}, Expected: {expected_outer_vol:.2f}")
        print(f"  Faces: {outer_solid.faces().size()} (expected 5 for triangular prism)")
        print(f"  {'PASS' if abs(bb.xlen - base) < 0.1 and abs(bb.ylen - height) < 0.1 and abs(bb.zlen - depth) < 0.1 else 'MISMATCH: bbox'}")
        print(f"  {'PASS' if abs(vol_outer - expected_outer_vol) < 1.0 else 'MISMATCH: volume'}")
    
        # --- Step 4: Extrude inner triangle ---
        inner_solid = (
            cq.Workplane("XY")
            .moveTo(inner_v0[0], inner_v0[1])
            .lineTo(inner_v1[0], inner_v1[1])
            .lineTo(inner_v2[0], inner_v2[1])
            .close()
            .extrude(depth)
        )
    
        bb_inner = inner_solid.val().BoundingBox()
        vol_inner = inner_solid.val().Volume()
        inner_area = 0.5 * abs(
            inner_v0[0]*(inner_v1[1]-inner_v2[1]) +
            inner_v1[0]*(inner_v2[1]-inner_v0[1]) +
            inner_v2[0]*(inner_v0[1]-inner_v1[1])
        )
        expected_inner_vol = inner_area * depth
        print(f"\n[Step 4 - Inner solid extruded]")
        print(f"  BBox: x={bb_inner.xlen:.2f}, y={bb_inner.ylen:.2f}, z={bb_inner.zlen:.2f}")
        print(f"  Volume: {vol_inner:.2f}, Expected: {expected_inner_vol:.2f}")
        print(f"  Faces: {inner_solid.faces().size()} (expected 5 for triangular prism)")
        print(f"  {'PASS' if abs(vol_inner - expected_inner_vol) < 1.0 else 'MISMATCH: volume'}")
    
        # --- Step 5: Subtract inner from outer to create hollow rack ---
        result = outer_solid.cut(inner_solid)
    
        bb_result = result.val().BoundingBox()
        vol_result = result.val().Volume()
        expected_hollow_vol = expected_outer_vol - expected_inner_vol
        face_count = result.faces().size()
        planar_count = result.faces('%Plane').size()
    
        print(f"\n[Step 5 - Hollow triangle rack]")
        print(f"  BBox: x={bb_result.xlen:.2f}, y={bb_result.ylen:.2f}, z={bb_result.zlen:.2f}")
        print(f"  Volume: {vol_result:.2f}, Expected ~{expected_hollow_vol:.2f}")
        print(f"  Faces: {face_count}")
        print(f"  Planar faces: {planar_count}")
        # Face count explanation for hollow triangular prism:
        # - 2 annular (ring-shaped) faces: top and bottom (each is outer triangle minus inner triangle hole)
        # - 3 outer rectangular side faces
        # - 3 inner rectangular side faces
        # Total = 8 faces (NOT 10, because top/bottom are single annular faces, not two separate triangles each)
        print(f"  Expected 8 faces (2 annular + 3 outer sides + 3 inner sides)")
        print(f"  {'PASS' if face_count == 8 else f'MISMATCH: expected 8, got {face_count}'}")
        print(f"  {'PASS' if abs(bb_result.xlen - base) < 0.1 and abs(bb_result.ylen - height) < 0.1 else 'MISMATCH: bbox'}")
        print(f"  {'PASS' if abs(vol_result - expected_hollow_vol) / expected_hollow_vol < 0.05 else 'MISMATCH: volume'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base) < TOL, f"X extent: expected {base}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - height) < TOL, f"Y extent: expected {height}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - depth) < TOL, f"Z extent: expected {depth}, got {bb.zlen:.3f}"
    
        # Volume check: hollow = outer - inner
        outer_area = 0.5 * base * height
        inner_area_final = 0.5 * abs(
            inner_v0[0]*(inner_v1[1]-inner_v2[1]) +
            inner_v1[0]*(inner_v2[1]-inner_v0[1]) +
            inner_v2[0]*(inner_v0[1]-inner_v1[1])
        )
        expected_vol = (outer_area - inner_area_final) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.05, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: hollow triangular prism has 8 faces:
        # 2 annular faces (top + bottom, each is a triangular ring)
        # 3 outer rectangular side faces
        # 3 inner rectangular side faces
        assert face_count == 8, f"Face count: expected 8, got {face_count}"
    
        # All faces should be planar
        assert planar_count == 8, f"Planar faces: expected 8, got {planar_count}"
    
        # Height/base ratio check: height should be > 2x base
        assert height > 2 * base, f"Height {height} should be > 2x base {base}"
    
        # Hollow verification: point inside wall material vs hollow interior
        # Point inside the wall near right-angle corner
        wall_point = cq.Vector(thickness / 2, thickness / 2, depth / 2)
        # Point inside the hollow interior (well inside inner triangle)
        cx = (inner_v0[0] + inner_v1[0] + inner_v2[0]) / 3.0
        cy = (inner_v0[1] + inner_v1[1] + inner_v2[1]) / 3.0
        interior_point = cq.Vector(cx, cy, depth / 2)
    
        shape = result.val()
        assert shape.isInside(wall_point), \
            f"Wall point {wall_point} should be inside the solid"
        assert not shape.isInside(interior_point), \
            f"Interior hollow point ({cx:.2f},{cy:.2f},{depth/2:.2f}) should NOT be inside the solid"
    
        # Verify the shape has exactly one solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        print(f"\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"  Right-angled triangle rack: base={base}mm, height={height}mm, depth={depth}mm")
        print(f"  Wall thickness: {thickness}mm")
        print(f"  Height/base ratio: {height/base:.2f}x (>2x confirmed)")
        print(f"  Volume: {actual_vol:.2f} mm³")
        print(f"  Faces: {face_count} (2 annular + 3 outer sides + 3 inner sides)")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00980412/gpt_generated.stl')
