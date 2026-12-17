from pathlib import Path
import sys,numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent.parent/'5.2_RNA/Capitulo_5/5.2_dimensionamiento'))
import entrenar as e
a,qa=e.read_book(D.parent.parent/'5.2_RNA/BaseDatos20162019.xlsx')
assert all(x['missing_slots']==0 and not x['invalid'] for x in qa)
np.save(D/'training.npy',a)
print(qa)
