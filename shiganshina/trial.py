import os
exec(compile(open('refine.py',encoding='utf-8').read(),'refine.py','exec'))
from look import look
cameras();look();render()
