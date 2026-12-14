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
        cyl_diameter = 100.0
        cyl_radius = cyl_diameter / 2
        cyl_height = 20.0
    
        # Center hole: 1/8th the cylinder diameter
        center_hole_diameter = cyl_diameter / 8  # 12.5mm
    
        # Three smaller holes: half the center hole diameter
        small_hole_diameter = center_hole_diameter / 2  # 6.25mm
    
        # Radius at which the three small holes are placed (triangular formation)
        # Place them between the center hole edge and the cylinder edge
        small_hole_orbit_radius = cyl_radius / 2  # 25mm from center
    
        # Create the base cylinder
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Add center hole (through all)
        result = result.faces(">Z").workplane().hole(center_hole_diameter)
    
        # Add three small holes in triangular formation (120° apart)
        # Use pushPoints to place them at 120° intervals
        small_hole_points = []
        for i in range(3):
            angle_deg = i * 120.0
            angle_rad = math.radians(angle_deg)
            x = small_hole_orbit_radius * math.cos(angle_rad)
            y = small_hole_orbit_radius * math.sin(angle_rad)
            small_hole_points.append((x, y))
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(small_hole_points)
            .hole(small_hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997300/gpt_generated.stl')
