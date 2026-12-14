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
        # Parameters
        # Hexagon 1 (base)
        hex1_radius = 20.0   # circumradius
        hex1_extrude = 6.0
        hex1_rotation = 0.0  # degrees
    
        # Hexagon 2
        hex2_radius = 14.0
        hex2_extrude = 4.5
        hex2_rotation = 30.0  # rotated 30° so vertices don't align with hex1
    
        # Hexagon 3
        hex3_radius = 9.0
        hex3_extrude = 3.0
        hex3_rotation = 15.0  # rotated 15° relative to hex2 (45° from hex1)
    
        # Triangle
        tri_radius = 5.5
        tri_extrude = 1.5
        tri_rotation = 20.0  # rotated so vertices don't align with hex3
    
        # Helper: create a regular polygon (hexagon or triangle) as a wire
        def make_polygon_points(n_sides, radius, rotation_deg):
            """Generate polygon vertices as (x, y) tuples."""
            points = []
            for i in range(n_sides):
                angle = math.radians(rotation_deg + i * 360.0 / n_sides)
                x = radius * math.cos(angle)
                y = radius * math.sin(angle)
                points.append((x, y))
            return points
    
        # Build the base hexagon (hex1)
        hex1_pts = make_polygon_points(6, hex1_radius, hex1_rotation)
    
        result = (
            cq.Workplane("XY")
            .polyline(hex1_pts)
            .close()
            .extrude(hex1_extrude)
        )
    
        # Current Z top after hex1
        z1 = hex1_extrude
    
        # Build hexagon 2 on top of hex1
        hex2_pts = make_polygon_points(6, hex2_radius, hex2_rotation)
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .polyline(hex2_pts)
            .close()
            .extrude(hex2_extrude)
        )
    
        # Build hexagon 3 on top of hex2
        hex3_pts = make_polygon_points(6, hex3_radius, hex3_rotation)
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .polyline(hex3_pts)
            .close()
            .extrude(hex3_extrude)
        )
    
        # Build triangle on top of hex3
        tri_pts = make_polygon_points(3, tri_radius, tri_rotation)
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .polyline(tri_pts)
            .close()
            .extrude(tri_extrude)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00853706/gpt_generated.stl')
