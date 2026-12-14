"""Remove D5 viewport light-marker icons from the screenshots (no geometry changes).
Coordinates are hand-picked marker centres on a 960x720 preview (x1.5 = full res)."""
import cv2, numpy as np, sys, os
src = sys.argv[1] if len(sys.argv) > 1 else 'src'
M = {
 3: [(145,200),(147,233),(194,183),(286,208),(429,196),(474,196),(449,232),(539,198),(584,196),(608,207),
     (642,200),(625,229),(752,225),(764,202),(784,202),(785,292),(851,224),(859,204),(905,222),(911,206),
     (941,222),(946,206),(869,379)],
 4: [(550,63),(858,125),(61,296)],
 5: [(152,257),(200,297),(282,377),(537,268),(580,308),(645,338),(889,277),(866,316),(929,317),(632,198),(645,198)],
 6: [(403,201),(375,293),(208,306),(166,330),(241,331),(176,356),(233,348),(357,354),(381,363),(400,355),
     (441,353),(508,293),(499,343),(502,366),(610,415),(607,463),(816,430)],
 7: [(303,240),(491,242),(303,326),(625,487),(768,44),(857,507),(488,392)],
 8: [(290,282)],
}
RECTS = {}
# vertical interpolation for the stacked marker cluster at the street's vanishing point
VFILL = {6: [(812, 486, 908, 594)]}
for i in range(2, 9):
    VFILL.setdefault(i, [])
    im = cv2.imread(f'{src}/view{i}.jpg'); mask = np.zeros(im.shape[:2], np.uint8)
    for x, y in M.get(i, []):
        X, Y = int(x*1.5), int(y*1.5)
        VFILL.setdefault(i, []).append((X-19, Y-19, X+19, Y+19))
    for x0, y0, x1, y1 in RECTS.get(i, []):
        cv2.rectangle(mask, (int(x0*1.5), int(y0*1.5)), (int(x1*1.5), int(y1*1.5)), 255, -1)
    out = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA) if mask.any() else im
    for x0, y0, x1, y1 in VFILL.get(i, []):
        top = out[y0-2:y0, x0:x1].mean(0); bot = out[y1:y1+2, x0:x1].mean(0)
        t = np.linspace(0, 1, y1-y0)[:, None, None]
        out[y0:y1, x0:x1] = (top[None]*(1-t) + bot[None]*t).astype(np.uint8)
    cv2.imwrite(f'{src}/clean{i}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 95])
