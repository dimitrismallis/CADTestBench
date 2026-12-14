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
        # --- Step 1: Define the pentagon-like profile ---
        # Base pentagon vertices (flat bottom):
        # Bottom-left: (-3, 0)
        # Bottom-right: (3, 0)
        # Right: (4.5, 3)
        # Top-right: (2, 5.5)  <- top-right corner
        # Apex: (0, 6.5)       <- top apex
        # Top-left: (-2, 5.5)  <- top-left corner
        # Left: (-4.5, 3)
        #
        # The "top-two edges" are:
        #   - Left top edge: from Left(-4.5, 3) to Apex(0, 6.5)  -- this is the upper-left edge
        #   - Right top edge: from Apex(0, 6.5) to Right(4.5, 3) -- this is the upper-right edge
        #
        # Actually, let's think of a cleaner pentagon:
        # Standard pentagon with flat bottom, 5 vertices:
        #   V0 (bottom-left), V1 (bottom-right), V2 (right), V3 (apex/top), V4 (left)
        # The "top-two edges" are V2->V3 (upper-right) and V3->V4 (upper-left)
        # Each gets split by an intermediate vertex with a slight kink (~175 degrees)
    
        # Pentagon parameters
        cx, cy = 0.0, 0.0
        R = 5.0  # circumradius
    
        # Standard pentagon vertices (flat bottom = one edge at bottom)
        # Rotate so flat bottom is at bottom: offset angle by -90 + 36 = -54 degrees
        # Pentagon with flat bottom: vertices at angles -90+72*k + 36 for k=0..4
        # Actually: flat bottom means bottom edge is horizontal
        # Vertices of regular pentagon with flat bottom (one edge horizontal at bottom):
        # angle offset = 90 + 36 = 126 degrees for first vertex? Let me compute directly.
    
        # For flat-bottom pentagon: bottom edge is horizontal
        # Place vertices at angles: 270-36=234, 270+36=306, 18, 90, 162 degrees
        # (going counterclockwise from bottom-left)
        angles_deg = [234, 306, 18, 90, 162]  # CCW from bottom-left
    
        penta_verts = []
        for a in angles_deg:
            rad = math.radians(a)
            x = cx + R * math.cos(rad)
            y = cy + R * math.sin(rad)
            penta_verts.append((x, y))
    
        print(f"[Step 1 - Pentagon vertices]")
        for i, v in enumerate(penta_verts):
            print(f"  V{i}: ({v[0]:.3f}, {v[1]:.3f})")
    
        # V0: bottom-left (~234°)
        # V1: bottom-right (~306°)
        # V2: right (~18°)
        # V3: top/apex (~90°) 
        # V4: left (~162°)
    
        # The top-two edges are:
        #   Edge V2->V3 (upper-right edge)
        #   Edge V3->V4 (upper-left edge) -- wait, V4 is left, V3 is apex
        # Actually going CCW: V0->V1->V2->V3->V4->V0
        # Top edges: V2->V3 (right-to-apex) and V3->V4 (apex-to-left)
    
        # --- Step 2: Add intermediate vertices on the two top edges ---
        # For each top edge, place a midpoint slightly offset to create ~175° angle
    
        def add_kink_vertex(p1, p2, kink_angle_deg=175.0):
            """
            Add an intermediate vertex on edge p1->p2 such that the angle at the
            intermediate vertex (between p1->mid and mid->p2) is kink_angle_deg.
            The kink is perpendicular to the edge direction (outward).
            """
            # Midpoint of the edge
            mx = (p1[0] + p2[0]) / 2.0
            my = (p1[1] + p2[1]) / 2.0
    
            # Edge length
            edge_len = math.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
    
            # Half-angle at the kink vertex
            # If angle at mid = kink_angle_deg, then the two sub-edges make angle kink_angle_deg
            # The deviation from straight line:
            # tan(deviation/2) = offset / (edge_len/2)
            # deviation = 180 - kink_angle_deg
            deviation_deg = 180.0 - kink_angle_deg
            deviation_rad = math.radians(deviation_deg)
    
            # Offset distance from midpoint (perpendicular to edge)
            offset = (edge_len / 2.0) * math.tan(deviation_rad / 2.0)
    
            # Perpendicular direction (rotate edge direction 90° CCW = outward for CCW polygon)
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            length = math.sqrt(dx**2 + dy**2)
            # Perpendicular (outward = left of direction for CCW polygon)
            perp_x = -dy / length
            perp_y = dx / length
    
            # Kink vertex
            kx = mx + offset * perp_x
            ky = my + offset * perp_y
    
            return (kx, ky)
    
        # Top edges: V2->V3 and V3->V4
        V0, V1, V2, V3, V4 = penta_verts
    
        kink_angle = 175.0  # degrees, obtuse and very close to 180
    
        # Kink on V2->V3 (upper-right edge)
        K_right = add_kink_vertex(V2, V3, kink_angle)
    
        # Kink on V3->V4 (upper-left edge)  
        K_left = add_kink_vertex(V3, V4, kink_angle)
    
        print(f"\n[Step 2 - Kink vertices]")
        print(f"  K_right (on V2->V3): ({K_right[0]:.4f}, {K_right[1]:.4f})")
        print(f"  K_left  (on V3->V4): ({K_left[0]:.4f}, {K_left[1]:.4f})")
    
        # Verify the angles at kink vertices
        def angle_at_vertex(p_prev, p_mid, p_next):
            """Compute angle at p_mid in degrees."""
            v1 = (p_prev[0]-p_mid[0], p_prev[1]-p_mid[1])
            v2 = (p_next[0]-p_mid[0], p_next[1]-p_mid[1])
            dot = v1[0]*v2[0] + v1[1]*v2[1]
            mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
            mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
            cos_a = max(-1.0, min(1.0, dot / (mag1 * mag2)))
            return math.degrees(math.acos(cos_a))
    
        angle_right = angle_at_vertex(V2, K_right, V3)
        angle_left  = angle_at_vertex(V3, K_left, V4)
        print(f"  Angle at K_right: {angle_right:.2f}° (expected ~{kink_angle}°)")
        print(f"  Angle at K_left:  {angle_left:.2f}° (expected ~{kink_angle}°)")
        print(f"  {'PASS' if abs(angle_right - kink_angle) < 0.1 and abs(angle_left - kink_angle) < 0.1 else 'MISMATCH: angles wrong'}")
    
        # --- Step 3: Build the full polygon with 7 vertices ---
        # Order (CCW): V0, V1, V2, K_right, V3, K_left, V4
        polygon_pts = [V0, V1, V2, K_right, V3, K_left, V4]
    
        print(f"\n[Step 3 - Full polygon (7 vertices)]")
        for i, v in enumerate(polygon_pts):
            print(f"  P{i}: ({v[0]:.4f}, {v[1]:.4f})")
    
        # --- Step 4: Create the 2D profile using CadQuery ---
        # Build the closed wire from the polygon points
        pts = polygon_pts + [polygon_pts[0]]  # close the loop
    
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .close()
        )
    
        # --- Debug: Step 4 ---
        wire = profile.val()
        print(f"\n[Step 4 - 2D Profile wire]")
        print(f"  Wire type: {type(wire)}")
        bb = wire.BoundingBox()
        print(f"  BoundingBox: x=[{bb.xmin:.3f}, {bb.xmax:.3f}], y=[{bb.ymin:.3f}, {bb.ymax:.3f}]")
        print(f"  Expected x range: ~[-5, 5], y range: ~[-{R*math.sin(math.radians(54)):.2f}, {R:.2f}]")
    
        # --- Step 5: Extrude the profile ---
        extrude_depth = 3.0
        result = profile.extrude(extrude_depth)
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 5 - Extruded solid]")
        print(f"  BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"  Expected z: {extrude_depth}")
        print(f"  Volume: {result.val().Volume():.4f}")
    
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
        print(f"  Faces: {face_count}")
        print(f"  Edges: {edge_count}")
        print(f"  Vertices: {vertex_count}")
    
        # A 7-sided prism should have:
        # - 2 end caps (top + bottom) = 2 faces
        # - 7 side faces = 7 faces
        # Total = 9 faces
        # Edges: 7 (bottom) + 7 (top) + 7 (vertical) = 21 edges
        # Vertices: 7 (bottom) + 7 (top) = 14 vertices
        print(f"  Expected faces: 9 (2 caps + 7 sides)")
        print(f"  Expected edges: 21")
        print(f"  Expected vertices: 14")
        print(f"  Faces {'PASS' if face_count == 9 else 'MISMATCH'}")
        print(f"  Edges {'PASS' if edge_count == 21 else 'MISMATCH'}")
        print(f"  Vertices {'PASS' if vertex_count == 14 else 'MISMATCH'}")
    
        # --- Debug: Verify kink angles in 3D solid ---
        # Check that the top face has 7 edges
        top_face_edges = result.faces(">Z").edges().size()
        bottom_face_edges = result.faces("<Z").edges().size()
        print(f"\n[Step 5 - Face edge counts]")
        print(f"  Top face edges: {top_face_edges} (expected 7)")
        print(f"  Bottom face edges: {bottom_face_edges} (expected 7)")
        print(f"  {'PASS' if top_face_edges == 7 and bottom_face_edges == 7 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - extrude_depth) < TOL, f"Z height: expected {extrude_depth}, got {bb.zlen}"
    
        # The pentagon circumradius is 5, so x and y extents should be ~2*R = 10
        assert bb.xlen <= 2 * R + TOL, f"X extent too large: {bb.xlen} > {2*R}"
        assert bb.ylen <= 2 * R + TOL, f"Y extent too large: {bb.ylen} > {2*R}"
    
        # Face count: 9 (2 caps + 7 sides for 7-gon prism)
        assert result.faces().size() == 9, f"Face count: expected 9, got {result.faces().size()}"
    
        # Edge count: 21 (7 bottom + 7 top + 7 vertical)
        assert result.edges().size() == 21, f"Edge count: expected 21, got {result.edges().size()}"
    
        # Vertex count: 14 (7 bottom + 7 top)
        assert result.vertices().size() == 14, f"Vertex count: expected 14, got {result.vertices().size()}"
    
        # Top and bottom faces each have 7 edges
        assert result.faces(">Z").edges().size() == 7, \
            f"Top face edges: expected 7, got {result.faces('>Z').edges().size()}"
        assert result.faces("<Z").edges().size() == 7, \
            f"Bottom face edges: expected 7, got {result.faces('<Z').edges().size()}"
    
        # Volume should be positive
        vol = result.val().Volume()
        assert vol > 0, f"Volume should be positive, got {vol}"
    
        # Kink angles: verify the angles at K_right and K_left are ~175°
        assert abs(angle_right - kink_angle) < 0.5, \
            f"K_right angle: expected ~{kink_angle}°, got {angle_right:.2f}°"
        assert abs(angle_left - kink_angle) < 0.5, \
            f"K_left angle: expected ~{kink_angle}°, got {angle_left:.2f}°"
    
        # The solid should contain its centroid
        centroid = cq.Shape.centerOfMass(result.val())
        print(f"\n[Final] Center of mass: ({centroid.x:.3f}, {centroid.y:.3f}, {centroid.z:.3f})")
        assert result.val().isInside((centroid.x, centroid.y, centroid.z)), \
            "Center of mass should be inside the solid"
    
        print("\n[Final] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00039777/gpt_generated.stl')
