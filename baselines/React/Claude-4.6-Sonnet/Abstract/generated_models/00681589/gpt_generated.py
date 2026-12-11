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
        # Define a 5-pointed star with slightly different angles for each point
        # Each tip has a slightly different half-angle, making each point unique
    
        num_points = 5
        outer_radius = 30.0
        inner_radius = 12.0
        extrude_height = 10.0
    
        # Base angles for the 5 outer tips (evenly spaced at 72° apart)
        # Each tip gets a slight angular offset to make it unique
        tip_offsets = [0, 4, -3, 6, -5]  # degrees offset for each tip
    
        # Inner valley angles are midway between tips (also slightly varied)
        valley_offsets = [2, -3, 5, -4, 3]  # degrees offset for each valley
    
        # Build the star polygon points
        points = []
    
        for i in range(num_points):
            # Outer tip angle
            base_angle = 90 + i * 72  # start from top, go clockwise... actually CCW
            tip_angle = math.radians(base_angle + tip_offsets[i])
    
            # Inner valley angle (between this tip and the next)
            valley_base = base_angle + 36  # midpoint between tips
            valley_angle = math.radians(valley_base + valley_offsets[i])
    
            # Outer tip point
            ox = outer_radius * math.cos(tip_angle)
            oy = outer_radius * math.sin(tip_angle)
            points.append((ox, oy))
    
            # Inner valley point
            ix = inner_radius * math.cos(valley_angle)
            iy = inner_radius * math.sin(valley_angle)
            points.append((ix, iy))
    
        # Close the polygon by returning to start (CadQuery closes automatically with close())
        # Build the wire using moveTo + lineTo
        wp = cq.Workplane("XY")
    
        # Start drawing the star
        result = wp.moveTo(points[0][0], points[0][1])
        for pt in points[1:]:
            result = result.lineTo(pt[0], pt[1])
        result = result.close()
    
        # Extrude the star
        result = result.extrude(extrude_height)
    
        # Add a slight fillet to the top edges for a nicer look
        result = result.faces(">Z").edges().fillet(0.8)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681589/gpt_generated.stl')
