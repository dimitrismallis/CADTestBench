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
        # Ring parameters
        outer_radius = 15.0   # outer radius of the ring
        inner_radius = 12.0   # inner radius (gives ring width of 3mm)
        ring_height = 2.0     # thickness/height of the ring
    
        # Small hole parameters
        hole_diameter = 1.5   # diameter of small holes (smaller than ring width of 3mm)
        hole_radius_pos = (outer_radius + inner_radius) / 2  # position holes at mid-width of ring = 13.5mm
    
        # Create the ring as a cylinder with a central hole
        ring = (
            cq.Workplane("XY")
            .cylinder(ring_height, outer_radius)
            .faces(">Z").workplane()
            .circle(inner_radius).cutThruAll()
        )
    
        # Add three small holes in triangular formation (120° apart)
        # Position them at the midpoint of the ring width
        angles = [90, 210, 330]  # 120° apart, starting at top
    
        hole_points = [
            (hole_radius_pos * math.cos(math.radians(a)), 
             hole_radius_pos * math.sin(math.radians(a)))
            for a in angles
        ]
    
        ring = (
            ring
            .faces(">Z").workplane()
            .pushPoints(hole_points)
            .hole(hole_diameter)
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521000/gpt_generated.stl')
