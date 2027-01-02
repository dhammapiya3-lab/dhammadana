import json,re,glob,subprocess
def P(s):
    S=set()
    for t in s.replace(',',' ').split(): a,*b=t.split('-'); S|=set(range(int(a),int(b[0] if b else a)+1))
    return S
EX=P('''7 19 20 22-25 31 33 34 36 38 41 43 49 59 63 85 87-92 94-100 102 112 113 123 126 143 146 151-154 156-159 164 174 182-196 198 216 217 228
250 255 257 258 266 267 270-273 281 284 290 292 293 302 307 312-314 316 320-323 330 340 341 343 346-348 351 354 355 358-361 365-370 378 383 386 387 392-394 396-398 423 427 428 432 435 439 442 444 445 447 448 451 455 456 462 463 472 477 478
480-482 484 485 487 495 496 498 499 501-506 509 510 515-517 524 525 529 536 540-542 552 556 557 560 609 617-619 621-627 629 631 639 653 657-663 665-667 674-680 682 683 687 690 691 693-696 700 701 709-711
731 735 736 739 740 742 743 745-749 751-754 762-764 771 774-787 789 790 799 802 803 805 808''')
DG=dict(zip([39,40,42,50,51,218,221,225,226,227,231,232,233,259,264,265,372,373,375,376,377,457,458,459,460,535,537,576,577,578,579,580,581,582,583,596,597,598,599,600,720,721,722,756,757],'1 2 3 2 3 1 3 4 5 6 10 9 8 2 8 1 6 1 4 2 3 3 4 1 2 7 1 4 2 3 5 6 7 8 1 4 2 3 1 8 1 2 3 1 3'.split()))
I=json.load(open('/tmp/w/x3i.json')); ok=[]; 
def ko(k): return ' '.join(b['ko'] for b in json.load(open(glob.glob(f'base/{k[:2]}-*.json')[0]))[int(k[3:])-1]['boxes'])
for j,(k,_) in enumerate(I):
    if j in EX: continue
    if j in DG and not re.search(r'(?<!\d)'+DG[j]+r'(?!\d)',ko(k)): print('숫자 없음',j,k,DG[j]); continue
    if j in(567,568,569) and '→' not in ko(k): print('화살표 없음',k); continue
    if j in(649,650,651,652,654,655,656,724,725,726) and '•' not in ko(k): print('점 없음',k); continue
    ok.append(j)
print(len(ok)); subprocess.run(['python3','addfl.py',' '.join(map(str,ok))],stdout=subprocess.DEVNULL); print(sorted({I[j][0] for j in ok}).__len__())
json.dump(sorted({I[j][0] for j in ok}),open('/tmp/w/redo.json','w'))
