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
        side   = 40.0   # square side length
        radius = 8.0    # corner radius
        height = 20.0   # extrusion height
    
        # --- Step 1: Create the rounded square 2D profile using Sketch API ---
        # The Sketch API supports fillet on 2D profiles before extrusion.
        rounded_sketch = (
            cq.Sketch()
            .rect(side, side)
            .vertices()
            .fillet(radius)
        )
    
        # --- Debug: Step 1 ---
        # Inspect the sketch by iterating over internal faces and their edges.
        try:
            faces_list = list(rounded_sketch._faces.Faces())
            face_count_sketch = len(faces_list)
            print(f"[Step 1 - Rounded square sketch]")
            print(f"  Sketch internal face count: {face_count_sketch}  (expected 1)")
            print(f"  Face count {'PASS' if face_count_sketch == 1 else 'MISMATCH'}")
    
            # Count edges from all wires of all faces
            all_edges = []
            for face in faces_list:
                for wire in face.Wires():
                    all_edges.extend(list(wire.Edges()))
            edge_count_sketch = len(all_edges)
            print(f"  Sketch edge count (from face wires): {edge_count_sketch}  (expected 8)")
            print(f"  Edge count {'PASS' if edge_count_sketch == 8 else 'MISMATCH: expected 8, got ' + str(edge_count_sketch)}")
        except Exception as e:
            print(f"[Step 1 - Rounded square sketch] Inspection error: {e}")
    
        # --- Step 2: Extrude the rounded square sketch into a 3D solid ---
        result = (
            cq.Workplane("XY")
            .placeSketch(rounded_sketch)
            .extrude(height)
        )
    
        # --- Debug: Step 2 - Bounding box ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extruded solid]")
        print(f"  BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"  Expected:    x={side:.1f},   y={side:.1f},   z={height:.1f}")
        print(f"  X {'PASS' if abs(bb.xlen - side)   < 0.01 else 'MISMATCH: got ' + str(bb.xlen)}")
        print(f"  Y {'PASS' if abs(bb.ylen - side)   < 0.01 else 'MISMATCH: got ' + str(bb.ylen)}")
        print(f"  Z {'PASS' if abs(bb.zlen - height) < 0.01 else 'MISMATCH: got ' + str(bb.zlen)}")
    
        # --- Debug: Step 2 - Volume ---
        vol = result.val().Volume()
        # Cross-section area = side^2 - 4*r^2 + pi*r^2 = side^2 - (4 - pi)*r^2
        # (full square minus 4 corner squares, plus 4 quarter-circles = 1 full circle)
        expected_vol = (side**2 - (4 - math.pi) * radius**2) * height
        print(f"\n  Volume: {vol:.3f}")
        print(f"  Expected volume: {expected_vol:.3f}")
        print(f"  Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: got ' + str(vol)}")
    
        # --- Debug: Step 2 - Face counts ---
        face_count  = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n  Total face count:           {face_count}  (expected 10)")
        print(f"  Cylindrical (corner) faces: {cyl_faces}  (expected 4)")
        print(f"  Planar faces:               {plane_faces}  (expected 6)")
        print(f"  Face count  {'PASS' if face_count  == 10 else 'MISMATCH'}")
        print(f"  Cyl faces   {'PASS' if cyl_faces   ==  4 else 'MISMATCH'}")
        print(f"  Plane faces {'PASS' if plane_faces ==  6 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Edge counts ---
        edge_count  = result.edges().size()
        circ_edges  = result.edges("%Circle").size()
        line_edges  = result.edges("%Line").size()
        print(f"\n  Total edge count:  {edge_count}  (expected 24)")
        print(f"  Circular edges:    {circ_edges}  (expected 8: 4 top arcs + 4 bottom arcs)")
        print(f"  Straight edges:    {line_edges}  (expected 16: 4 top + 4 bottom straight + 8 vertical)")
        print(f"  Total edges    {'PASS' if edge_count == 24 else 'MISMATCH'}")
        print(f"  Circular edges {'PASS' if circ_edges ==  8 else 'MISMATCH'}")
        print(f"  Straight edges {'PASS' if line_edges == 16 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n  Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        print(f"  Expected:       (0.000, 0.000, {height/2:.3f})")
        print(f"  CoM {'PASS' if abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z - height/2) < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Top/bottom face Z positions ---
        top_z = result.faces(">Z").val().Center().z
        bot_z = result.faces("<Z").val().Center().z
        print(f"\n  Top face Z:    {top_z:.3f}  (expected {height:.1f})")
        print(f"  Bottom face Z: {bot_z:.3f}  (expected 0.0)")
        print(f"  Top Z    {'PASS' if abs(top_z - height) < 0.01 else 'MISMATCH'}")
        print(f"  Bottom Z {'PASS' if abs(bot_z - 0.0)   < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Point containment ---
        center_pt = (0.0, 0.0, height / 2)
        corner_pt = (side / 2, side / 2, height / 2)
        near_flat = (side / 2 - 1.0, 0.0, height / 2)
        print(f"\n  Center point inside:    {result.val().isInside(center_pt)}  (expected True)")
        print(f"  Corner point outside:   {not result.val().isInside(corner_pt)}  (expected True — rounded corner)")
        print(f"  Near-flat point inside: {result.val().isInside(near_flat)}  (expected True)")
        print(f"  Containment {'PASS' if result.val().isInside(center_pt) and not result.val().isInside(corner_pt) and result.val().isInside(near_flat) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - side)   < TOL, f"X extent: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side)   < TOL, f"Y extent: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z extent: expected {height}, got {bb.zlen}"
    
        # Volume: side^2 - (4-pi)*r^2, times height
        vol = result.val().Volume()
        expected_vol = (side**2 - (4 - math.pi) * radius**2) * height
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Face counts
        assert result.faces().size() == 10, \
            f"Total faces: expected 10, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 4, \
            f"Cylindrical faces: expected 4, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Edge counts
        assert result.edges().size() == 24, \
            f"Total edges: expected 24, got {result.edges().size()}"
        assert result.edges("%Circle").size() == 8, \
            f"Circular edges: expected 8, got {result.edges('%Circle').size()}"
        assert result.edges("%Line").size() == 16, \
            f"Straight edges: expected 16, got {result.edges('%Line').size()}"
    
        # Top and bottom faces at correct Z
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        top_z = result.faces(">Z").val().Center().z
        bot_z = result.faces("<Z").val().Center().z
        assert abs(top_z - height) < TOL, f"Top face Z: expected {height}, got {top_z}"
        assert abs(bot_z - 0.0)    < TOL, f"Bottom face Z: expected 0.0, got {bot_z}"
    
        # Center of mass symmetry
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y}"
        assert abs(com.z - height / 2) < TOL, f"CoM Z: expected {height/2}, got {com.z}"
    
        # Point containment checks
        center_pt = (0.0, 0.0, height / 2)
        corner_pt = (side / 2, side / 2, height / 2)
        near_flat = (side / 2 - 1.0, 0.0, height / 2)
        assert result.val().isInside(center_pt), \
            f"Center point {center_pt} should be inside the solid"
        assert not result.val().isInside(corner_pt), \
            f"Corner point {corner_pt} should be outside (rounded corners)"
        assert result.val().isInside(near_flat), \
            f"Near-flat-edge point {near_flat} should be inside the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521969/gpt_generated.stl')
