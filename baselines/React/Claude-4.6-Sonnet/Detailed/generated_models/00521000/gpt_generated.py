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
        height = 0.010714
        outer_diameter = 1.5
        outer_radius = outer_diameter / 2  # 0.75
    
        inner_diameter = outer_diameter - 0.342858  # 1.157142
        inner_radius = inner_diameter / 2  # 0.578571
    
        wall_thickness = (outer_diameter - inner_diameter) / 2  # 0.171429
    
        hole_diameter = 0.105429
        hole_radius = hole_diameter / 2
    
        # Hole center radius: outer_diameter/2 - (outer_diameter - inner_diameter)/4
        hole_center_radius = outer_diameter / 2 - (outer_diameter - inner_diameter) / 4
        # = 0.75 - 0.342858/4 = 0.75 - 0.085714 = 0.664286
    
        # Create the ring (annular cylinder)
        ring = (
            cq.Workplane("XY")
            .cylinder(height, outer_radius)
            .faces(">Z").workplane()
            .circle(inner_radius).cutThruAll()
        )
    
        # Create three holes in triangular formation (120° apart)
        # Place holes at hole_center_radius from center
        angles = [0, 120, 240]  # degrees
    
        for angle in angles:
            angle_rad = math.radians(angle)
            x = hole_center_radius * math.cos(angle_rad)
            y = hole_center_radius * math.sin(angle_rad)
            ring = (
                ring.faces(">Z").workplane()
                .moveTo(x, y)
                .circle(hole_radius)
                .cutThruAll()
            )
    
        # Rotate -90 degrees around Z-axis
        ring = ring.rotate((0, 0, 0), (0, 0, 1), -90)
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00521000/gpt_generated.stl')
