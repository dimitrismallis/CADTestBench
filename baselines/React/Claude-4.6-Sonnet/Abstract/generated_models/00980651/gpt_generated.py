import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        hex_diameter = 20       # diameter of hexagon (vertex to vertex)
        hex_height = 20         # height of hexagon extrusion
    
        # Inscribed circle radius of hexagon = hex_diameter/2 * cos(30°)
        hex_inradius = (hex_diameter / 2) * math.cos(math.radians(30))
    
        # Cylinder radius slightly smaller than inscribed circle radius
        cyl_radius = hex_inradius * 0.85  # ~85% of inscribed radius
        cyl_height = hex_height / 2       # half the hexagon height
    
        # Step 1: Create hexagonal base and extrude it
        hex_base = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)   # 6-sided polygon, diameter = vertex-to-vertex
            .extrude(hex_height)
        )
    
        # Step 2: Create cylinder on top of the hexagon
        # Move workplane to top face of hexagon, then create and extrude cylinder
        result = (
            hex_base
            .faces(">Z")
            .workplane()
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00980651/gpt_generated.stl')
