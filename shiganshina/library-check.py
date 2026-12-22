import bpy,numpy as np
from mathutils import Vector as V
from math import atan2,sin,cos
O=bpy.data.objects
s=open('north.py',encoding='utf-8-sig').read()
exec(s[s.index('def coords'):s.index('def instance')])
exec(s[s.index("me=O['Houses street']"):])

